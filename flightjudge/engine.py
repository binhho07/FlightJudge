"""Compile and run trusted personal C++17 code against local tests.

Mirrors judge.py (g++ -O2 -std=gnu++17 -DONLINE_JUDGE, per-test wall-clock limit,
token comparison or the task's checker.py) and adds what a practice UI needs:
compile once per submission, output caps, peak memory, stderr capture, progress
callbacks, cancellation and bounded failure previews.

This is not a sandbox. Programs run with your user permissions.
"""
import hashlib
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Callable, List, Optional

from . import ROOT
from .problems import Problem, Test

CACHE_DIR = ROOT / ".cache"
BASE_FLAGS = ["-O2", "-std=gnu++17", "-DONLINE_JUDGE"]
LINK_FLAGS = ["-Wl,-stack_size,0x20000000"] if sys.platform == "darwin" else []
OUTPUT_CAP = 64 * 1024 * 1024          # bytes per run (stdout); stderr capped at 1 MiB
STDERR_CAP = 1024 * 1024
PREVIEW_BYTES = 4096                   # bounded failure previews
COMPILE_TIMEOUT = 60
MAX_SOURCE_BYTES = 512 * 1024
CHECKER_TIMEOUT = 120


# --------------------------------------------------------------------------- compiler

def find_compiler() -> str:
    """Same preference as judge.py (CXX, then g++-20 … g++-11, then g++), but also
    looks in the usual Homebrew folders when they are missing from PATH."""
    env = os.getenv("CXX")
    if env:
        return env
    extra = [p for p in ("/opt/homebrew/bin", "/usr/local/bin") if os.path.isdir(p)]
    path = os.pathsep.join([os.environ.get("PATH", "")] + extra)
    for v in range(20, 10, -1):
        found = shutil.which(f"g++-{v}", path=path)
        if found:
            return found
    return shutil.which("g++", path=path) or "g++"


def compiler_info() -> dict:
    cxx = find_compiler()
    try:
        out = subprocess.run([cxx, "--version"], capture_output=True, text=True, timeout=20).stdout
        version = out.splitlines()[0] if out else "unknown"
    except Exception as e:  # pragma: no cover - reported to the user
        version = f"unavailable ({e})"
    gnu = "clang" not in version.lower() and "apple" not in version.lower()
    return {"cxx": cxx, "version": version, "gnu": gnu, "flags": BASE_FLAGS + LINK_FLAGS}


_pch_lock = threading.Lock()
_pch_dir: Optional[Path] = None
_pch_failed = False


def _pch_include_dir(cxx: str) -> Optional[Path]:
    """Build (once) a precompiled bits/stdc++.h for the exact flags we compile with.
    GCC silently falls back to the real header if the PCH is unusable, so this only
    ever speeds things up. Returns the -I folder or None."""
    global _pch_dir, _pch_failed
    if os.getenv("FLIGHTJUDGE_NO_PCH") or _pch_failed:
        return None
    if _pch_dir is not None:
        return _pch_dir
    with _pch_lock:
        if _pch_dir is not None or _pch_failed:
            return _pch_dir
        try:
            probe = subprocess.run([cxx, "-std=gnu++17", "-x", "c++", "-E", "-H", "-"],
                                   input="#include <bits/stdc++.h>\n", capture_output=True,
                                   text=True, timeout=60)
            header = next((ln.split(None, 1)[1].strip() for ln in probe.stderr.splitlines()
                           if ln.startswith(". ") and ln.rstrip().endswith("bits/stdc++.h")), None)
            if not header or probe.returncode:
                raise RuntimeError("bits/stdc++.h not found")
            ver = subprocess.run([cxx, "--version"], capture_output=True, text=True).stdout
            key = hashlib.sha256((cxx + ver + " ".join(BASE_FLAGS) + header).encode()).hexdigest()[:16]
            d = CACHE_DIR / f"pch-{key}"
            gch = d / "bits" / "stdc++.h.gch"
            if not gch.exists():
                (d / "bits").mkdir(parents=True, exist_ok=True)
                shutil.copyfile(header, d / "bits" / "stdc++.h")
                tmp = gch.with_suffix(".tmp")
                r = subprocess.run([cxx, *BASE_FLAGS, "-x", "c++-header", str(d / "bits" / "stdc++.h"),
                                    "-o", str(tmp)], capture_output=True, timeout=300)
                if r.returncode:
                    raise RuntimeError("PCH build failed")
                tmp.rename(gch)
            _pch_dir = d
        except Exception:
            _pch_failed = True
            return None
    return _pch_dir


def warm_up() -> None:
    """Build the precompiled header in the background so the first submit is fast."""
    threading.Thread(target=lambda: _pch_include_dir(find_compiler()), daemon=True).start()


@dataclass
class CompileResult:
    ok: bool
    exe: Optional[Path]
    log: str
    seconds: float


def compile_source(source: str, workdir: Path) -> CompileResult:
    cxx = find_compiler()
    src = workdir / "main.cpp"
    src.write_text(source)
    exe = workdir / "solution"
    cmd = [cxx, *BASE_FLAGS]
    pch = _pch_include_dir(cxx)
    if pch:
        cmd += ["-I", str(pch)]
    cmd += [str(src), "-o", str(exe), *LINK_FLAGS]
    t0 = time.monotonic()
    try:
        r = subprocess.run(cmd, cwd=workdir, capture_output=True, timeout=COMPILE_TIMEOUT)
        log = (r.stdout + r.stderr).decode(errors="replace")
        ok = r.returncode == 0 and exe.exists()
    except subprocess.TimeoutExpired:
        log, ok = f"Compilation exceeded {COMPILE_TIMEOUT}s.", False
    except FileNotFoundError:
        log, ok = f"Compiler not found: {cxx}. Install GNU g++ (e.g. Homebrew gcc) or set CXX.", False
    log = log.replace(str(workdir) + "/", "")
    if len(log) > 20000:
        log = log[:20000] + "\n… (compiler output truncated)"
    return CompileResult(ok, exe if ok else None, log, time.monotonic() - t0)


# --------------------------------------------------------------------------- running

@dataclass
class RunResult:
    status: str            # OK, TLE, RE, OLE
    wall_ms: int
    cpu_ms: int
    mem_kb: int
    exit_code: Optional[int] = None
    signal: Optional[str] = None


def run_program(exe: Path, stdin_path: Path, stdout_path: Path, stderr_path: Path,
                time_limit_s: float, cwd: Path, output_cap: int = OUTPUT_CAP,
                cancel: Optional[threading.Event] = None) -> RunResult:
    """Run exe with a wall-clock limit. A /bin/sh wrapper sets the file-size limit
    (output cap) and the stack limit, then execs the program so that wait4 reports
    the program's own rusage."""
    blocks = max(1, output_cap // 512)
    wrapper = f"ulimit -c 0; ulimit -f {blocks}; ulimit -s hard 2>/dev/null; exec {shlex.quote(str(exe))}"
    with open(stdin_path, "rb") as fin, open(stdout_path, "wb") as fout, open(stderr_path, "wb") as ferr:
        t0 = time.monotonic()
        proc = subprocess.Popen(["/bin/sh", "-c", wrapper], stdin=fin, stdout=fout, stderr=ferr,
                                cwd=cwd, start_new_session=True)
        killed = {"tle": False}

        def kill(reason="tle"):
            killed[reason] = True
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

        timer = threading.Timer(time_limit_s + 0.05, kill)
        timer.daemon = True
        timer.start()
        watcher = None
        if cancel is not None:
            def watch():
                while proc.returncode is None and not cancel.wait(0.1):
                    pass
                if cancel.is_set():
                    kill("cancel")
            watcher = threading.Thread(target=watch, daemon=True)
            watcher.start()
        _, status, ru = os.wait4(proc.pid, 0)
        wall = time.monotonic() - t0
        timer.cancel()
        proc.returncode = status  # prevent Popen from waiting again
    # Clean up any grandchildren left in the process group.
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    cpu_ms = int((ru.ru_utime + ru.ru_stime) * 1000)
    mem_kb = int(ru.ru_maxrss / 1024) if sys.platform == "darwin" else int(ru.ru_maxrss)
    wall_ms = int(wall * 1000)
    if os.WIFSIGNALED(status):
        sig = os.WTERMSIG(status)
        name = signal.Signals(sig).name if sig in signal.Signals._value2member_map_ else str(sig)
        if killed.get("cancel"):
            return RunResult("CANCELLED", wall_ms, cpu_ms, mem_kb, None, name)
        if killed["tle"] or wall > time_limit_s:
            return RunResult("TLE", wall_ms, cpu_ms, mem_kb, None, name)
        if sig == signal.SIGXFSZ:
            return RunResult("OLE", wall_ms, cpu_ms, mem_kb, None, name)
        return RunResult("RE", wall_ms, cpu_ms, mem_kb, None, name)
    code = os.WEXITSTATUS(status)
    if wall > time_limit_s:
        return RunResult("TLE", wall_ms, cpu_ms, mem_kb, code)
    if code != 0:
        return RunResult("RE", wall_ms, cpu_ms, mem_kb, code)
    return RunResult("OK", wall_ms, cpu_ms, mem_kb, 0)


# --------------------------------------------------------------------------- checking

def first_token_difference(expected: bytes, got: bytes) -> Optional[dict]:
    """Locate the first differing whitespace-delimited token (1-based) and its line."""
    e, g = expected.split(), got.split()
    n = min(len(e), len(g))
    idx = next((i for i in range(n) if e[i] != g[i]), None)
    if idx is None:
        if len(e) == len(g):
            return None
        idx = n

    def line_of(data: bytes, tok_index: int) -> Optional[int]:
        count = 0
        for ln, line in enumerate(data.split(b"\n"), 1):
            count += len(line.split())
            if count > tok_index:
                return ln
        return None

    def clip(tok: Optional[bytes]) -> Optional[str]:
        if tok is None:
            return None
        s = tok.decode(errors="replace")
        return s if len(s) <= 80 else s[:80] + "…"

    return {
        "token": idx + 1,
        "expected_tokens": len(e),
        "got_tokens": len(g),
        "expected": clip(e[idx] if idx < len(e) else None),
        "got": clip(g[idx] if idx < len(g) else None),
        "expected_line": line_of(expected, idx) if idx < len(e) else None,
        "got_line": line_of(got, idx) if idx < len(g) else None,
    }


def check_output(problem: Problem, test: Test, out_path: Path) -> bool:
    if problem.checker is None:
        return test.ans.read_bytes().split() == out_path.read_bytes().split()
    try:
        r = subprocess.run([sys.executable, str(problem.checker), str(test.inp), str(out_path)],
                           capture_output=True, timeout=CHECKER_TIMEOUT)
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        return False


def read_preview(path: Path, limit: int = PREVIEW_BYTES) -> dict:
    size = path.stat().st_size if path.exists() else 0
    with open(path, "rb") if path.exists() else open(os.devnull, "rb") as f:
        data = f.read(limit)
    text = data.decode("utf-8", errors="replace")
    return {"text": text, "bytes": size, "truncated": size > limit}


# --------------------------------------------------------------------------- judging

VERDICT_NAMES = {
    "AC": "Accepted", "WA": "Wrong Answer", "TLE": "Time Limit Exceeded", "RE": "Runtime Error",
    "OLE": "Output Limit Exceeded", "MLE": "Memory Limit Exceeded", "CE": "Compilation Error",
    "SKIP": "Skipped", "CANCELLED": "Cancelled", "IE": "Internal Error",
}


@dataclass
class TestResult:
    name: str
    group: str
    origin: str
    verdict: str
    wall_ms: int = 0
    cpu_ms: int = 0
    mem_kb: int = 0
    detail: str = ""


@dataclass
class Judgement:
    verdict: str
    tests: List[TestResult] = field(default_factory=list)
    compile_log: str = ""
    compile_seconds: float = 0.0
    failed_test: Optional[str] = None
    failure: Optional[dict] = None     # bounded preview of the user's output on the first failure

    @property
    def passed(self) -> int:
        return sum(t.verdict == "AC" for t in self.tests)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["passed"] = self.passed
        d["total"] = len(self.tests)
        return d


def judge(problem: Problem, source: str, mode: str = "full", workers: int = 1,
          stop_on_failure: bool = False, time_scale: float = 1.0,
          progress: Optional[Callable[[str, Optional[TestResult], int, int], None]] = None,
          cancel: Optional[threading.Event] = None) -> Judgement:
    """Compile once, then run every test. The verdict is that of the first failing
    test in file order, or AC if all pass."""
    cancel = cancel or threading.Event()
    tests = problem.tests(mode)
    total = len(tests)
    notify = progress or (lambda *a: None)
    if len(source.encode()) > MAX_SOURCE_BYTES:
        return Judgement("CE", compile_log=f"Source exceeds {MAX_SOURCE_BYTES // 1024} KiB.")
    with tempfile.TemporaryDirectory(prefix="flightjudge-") as tmp:
        work = Path(tmp)
        notify("compiling", None, 0, total)
        comp = compile_source(source, work)
        if not comp.ok:
            return Judgement("CE", compile_log=comp.log, compile_seconds=comp.seconds)
        limit = problem.time_ms / 1000.0 * time_scale
        if tests:
            # macOS verifies a freshly linked binary on its first exec (~100-200 ms).
            # Pay that once, untimed, so it is not charged to the first test.
            warm = work / "warm"
            warm.mkdir()
            run_program(comp.exe, tests[0].inp, warm / "out", warm / "err", min(limit, 1.0), warm,
                        cancel=cancel)
            shutil.rmtree(warm, ignore_errors=True)
        results: List[Optional[TestResult]] = [None] * total
        failure_box: dict = {}
        lock = threading.Lock()
        done = [0]
        stop = threading.Event()

        def run_one(i: int) -> None:
            t = tests[i]
            if cancel.is_set() or stop.is_set():
                res = TestResult(t.name, t.group, t.origin, "CANCELLED" if cancel.is_set() else "SKIP")
            else:
                rundir = work / f"run{i}"
                rundir.mkdir()
                out, err = rundir / "out", rundir / "err"
                rr = run_program(comp.exe, t.inp, out, err, limit, rundir, cancel=cancel)
                verdict, detail = rr.status, ""
                if rr.status == "OK":
                    # Memory is measured after the run (macOS does not enforce address-space
                    # limits), and like on a judge it takes precedence over the answer check.
                    if rr.mem_kb > problem.memory_mb * 1024:
                        verdict, detail = "MLE", f"peak {rr.mem_kb // 1024} MB > {problem.memory_mb} MB"
                    else:
                        verdict = "AC" if check_output(problem, t, out) else "WA"
                elif rr.status == "RE":
                    detail = f"signal {rr.signal}" if rr.signal else f"exit code {rr.exit_code}"
                elif rr.status == "TLE":
                    detail = f"> {int(limit * 1000)} ms"
                elif rr.status == "OLE":
                    detail = f"> {OUTPUT_CAP // (1024 * 1024)} MiB of output"
                res = TestResult(t.name, t.group, t.origin, verdict, rr.wall_ms, rr.cpu_ms, rr.mem_kb, detail)
                if verdict not in ("AC", "CANCELLED"):
                    snap = {
                        "output": read_preview(out),
                        "stderr": read_preview(err, 2048),
                        "diff": first_token_difference(t.ans.read_bytes(), out.read_bytes())
                        if verdict == "WA" and problem.checker is None else None,
                    }
                    with lock:
                        failure_box[i] = snap
                    if stop_on_failure:
                        stop.set()
                shutil.rmtree(rundir, ignore_errors=True)
            with lock:
                results[i] = res
                done[0] += 1
                notify("running", res, done[0], total)

        if workers <= 1:
            for i in range(total):
                run_one(i)
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(run_one, range(total)))

    final = [r for r in results if r is not None]
    j = Judgement("AC", final, comp.log, comp.seconds)
    if cancel.is_set():
        j.verdict = "CANCELLED"
    for i, r in enumerate(final):
        if r.verdict not in ("AC", "SKIP", "CANCELLED"):
            j.verdict = r.verdict
            j.failed_test = r.name
            j.failure = failure_box.get(i)
            break
    return j


def run_custom(source: str, stdin_text: str, time_limit_s: float) -> dict:
    """Compile and run on custom input. Output previews are bounded."""
    with tempfile.TemporaryDirectory(prefix="flightjudge-") as tmp:
        work = Path(tmp)
        comp = compile_source(source, work)
        if not comp.ok:
            return {"verdict": "CE", "compile_log": comp.log}
        (work / "in").write_text(stdin_text)
        run_program(comp.exe, Path(os.devnull), work / "warm", work / "warm_err", 0.5, work)
        rr = run_program(comp.exe, work / "in", work / "out", work / "err", time_limit_s, work)
        return {
            "verdict": rr.status if rr.status != "OK" else "OK",
            "compile_log": comp.log,
            "wall_ms": rr.wall_ms, "cpu_ms": rr.cpu_ms, "mem_kb": rr.mem_kb,
            "exit_code": rr.exit_code, "signal": rr.signal,
            "stdout": read_preview(work / "out", 64 * 1024),
            "stderr": read_preview(work / "err", 16 * 1024),
        }
