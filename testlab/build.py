#!/usr/bin/env python3
"""Build the generated tests in ../generated from fixed seeds.

For every case:
  1. generate the input from its seed and check it with the task's validator;
  2. answer it with problems/*/solutions/reference.cpp;
  3. answer it with the independent implementation in independent/;
  4. for tiny cases, also answer it with oracle.py (original_index from meta.json);
  5. token tasks: all answers must match token for token;
     checker tasks: checker.py must accept every answer (never compared directly).
Agreeing cases are written as generated/<task>/tests/NN_gen_<tier>_MM.{in,ans}
with provenance in generated/<task>/provenance.json. Disagreements are not used as
tests: they go to generated/_review/ and the build exits non-zero.

  python3 testlab/build.py                 build everything
  python3 testlab/build.py --only 3,16     some tasks
  python3 testlab/build.py --verify        regenerate inputs and compare hashes only
  python3 testlab/build.py --originals     run validators on the supplied tests
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

from flightjudge import engine  # noqa: E402
from flightjudge import problems as P  # noqa: E402
import tasks_a, tasks_b, tasks_c  # noqa: E402

TASKS = {**tasks_a.TASKS, **tasks_b.TASKS, **tasks_c.TASKS}
GEN = ROOT / "generated"
CACHE = ROOT / ".cache" / "testlab"
TIER_PREFIX = {"tiny": "04_gen_tiny", "edge": "05_gen_edge", "stress": "06_gen_stress"}
ORACLE_TIMEOUT = 600
RUN_TIMEOUT = 120


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compile_cpp(src: Path, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_mtime > src.stat().st_mtime:
        return out
    cmd = [engine.find_compiler(), *engine.BASE_FLAGS, str(src), "-o", str(out), *engine.LINK_FLAGS]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"compile failed for {src}:\n{r.stderr[:3000]}")
    return out


def runner(path: Path):
    if path.suffix == ".py":
        return [sys.executable, str(path)]
    return [str(path)]


def run(cmd, data: bytes, timeout: float):
    t0 = time.monotonic()
    r = subprocess.run(cmd, input=data, capture_output=True, timeout=timeout)
    ms = int((time.monotonic() - t0) * 1000)
    if r.returncode:
        raise RuntimeError(f"{cmd[-1]} exited with {r.returncode}: {r.stderr[:500]!r}")
    return r.stdout, ms


def checker_ok(checker: Path, inp: bytes, out: bytes) -> bool:
    with tempfile.TemporaryDirectory() as d:
        fi, fo = Path(d) / "in", Path(d) / "out"
        fi.write_bytes(inp)
        fo.write_bytes(out)
        return subprocess.run([sys.executable, str(checker), str(fi), str(fo)], capture_output=True,
                              timeout=300).returncode == 0


def build_task(slug: str, verify: bool = False) -> dict:
    prob = P.get(slug)
    validate, cases = TASKS[slug]()
    oracle_index = prob.meta["original_index"]
    checker = prob.checker
    log = {"task": slug, "tests": [], "problems": [], "verify_mismatch": []}
    old = {}
    prov_path = GEN / slug / "provenance.json"
    if prov_path.exists():
        old = {t["case"]: t for t in json.loads(prov_path.read_text())["tests"]}
    if not verify:
        ref = compile_cpp(prob.path / "solutions" / "reference.cpp", CACHE / slug / "reference")
        ind_src = next((HERE / "independent" / f"{slug}{ext}" for ext in (".cpp", ".py")
                        if (HERE / "independent" / f"{slug}{ext}").exists()), None)
        if ind_src is None:
            raise RuntimeError(f"no independent implementation for {slug}")
        ind = compile_cpp(ind_src, CACHE / slug / "independent") if ind_src.suffix == ".cpp" else ind_src
        stage = GEN / f".stage-{slug}"
        shutil.rmtree(stage, ignore_errors=True)
        (stage / "tests").mkdir(parents=True)
        # Untimed warm-up: macOS verifies freshly linked binaries on first exec.
        warm = cases[0].make().encode()
        for prog in (ref, ind):
            try:
                run(runner(prog), warm, RUN_TIMEOUT)
            except Exception:
                pass
    counters = {"tiny": 0, "edge": 0, "stress": 0}
    names = set()
    for case in cases:
        assert case.name not in names, f"duplicate case name {case.name}"
        names.add(case.name)
        text = case.make()
        try:
            validate(text)
        except AssertionError as e:
            log["problems"].append({"case": case.name, "issue": f"validator rejected generated input: {e}"})
            continue
        inp = text.encode()
        if verify:
            o = old.get(case.name)
            if not o or o["sha256_in"] != sha(inp):
                log["verify_mismatch"].append(case.name)
            continue
        counters[case.tier] += 1
        test_name = f"{TIER_PREFIX[case.tier]}_{counters[case.tier]:02d}"
        entry = {"test": test_name, "case": case.name, "tier": case.tier, "seed": case.seed,
                 "generator": f"testlab/{'tasks_a' if slug in tasks_a.TASKS else 'tasks_b' if slug in tasks_b.TASKS else 'tasks_c'}.py",
                 "sha256_in": sha(inp), "bytes_in": len(inp)}
        try:
            ref_out, ref_ms = run(runner(ref), inp, RUN_TIMEOUT)
            ind_out, ind_ms = run(runner(ind), inp, RUN_TIMEOUT)
            outs = {"reference": ref_out, "independent": ind_out}
            if case.oracle:
                orc_out, _ = run([sys.executable, str(ROOT / "oracle.py"), str(oracle_index)], inp, ORACLE_TIMEOUT)
                outs["oracle"] = orc_out
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            log["problems"].append({"case": case.name, "issue": f"run failed: {e}"})
            _save_review(slug, case.name, inp, {})
            continue
        if checker is None:
            base = ref_out.split()
            agree = all(o.split() == base for o in outs.values())
            method = "tokens"
        else:
            verdicts = {k: checker_ok(checker, inp, o) for k, o in outs.items()}
            agree = all(verdicts.values())
            method = "checker.py accepted " + ", ".join(sorted(verdicts))
        if not agree:
            log["problems"].append({"case": case.name, "issue": "DISCREPANCY between " + ", ".join(outs)})
            _save_review(slug, case.name, inp, outs)
            counters[case.tier] -= 1
            continue
        entry.update({"verified_by": sorted(outs), "comparison": method, "sha256_ans": sha(ref_out),
                      "reference_ms": ref_ms, "independent_ms": ind_ms,
                      "reference_over_half_tl": ref_ms > prob.time_ms / 2})
        (stage / "tests" / f"{test_name}.in").write_bytes(inp)
        (stage / "tests" / f"{test_name}.ans").write_bytes(ref_out)
        log["tests"].append(entry)
    if verify:
        return log
    prov = {
        "task": slug, "title": prob.title, "original_index": oracle_index,
        "checker": "checker.py" if checker else "tokens",
        "note": "Generated data, separate from the supplied files. Expected answers come from the C++ "
                "reference and were accepted only when the independent implementation (and, for tiny "
                "tiers, oracle.py) agreed.",
        "tests": log["tests"], "rejected": log["problems"],
    }
    (stage / "provenance.json").write_text(json.dumps(prov, indent=1) + "\n")
    final = GEN / slug
    shutil.rmtree(final, ignore_errors=True)
    stage.rename(final)
    return log


def _save_review(slug, case, inp, outs):
    d = GEN / "_review" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{case}.in").write_bytes(inp)
    for k, v in outs.items():
        (d / f"{case}.{k}.out").write_bytes(v)


def check_originals(slugs) -> int:
    bad = 0
    for slug in slugs:
        validate, _ = TASKS[slug]()
        for t in P.get(slug).official_tests():
            try:
                validate(t.inp.read_text())
            except AssertionError as e:
                bad += 1
                print(f"  {slug}/{t.name}: {e}")
    print("validators accept all supplied inputs" if not bad else f"{bad} supplied inputs rejected")
    return bad


def write_summary():
    rows, total = [], 0
    for d in sorted(GEN.iterdir()):
        pf = d / "provenance.json"
        if not d.is_dir() or not pf.exists():
            continue
        prov = json.loads(pf.read_text())
        tiers = {}
        for t in prov["tests"]:
            tiers[t["tier"]] = tiers.get(t["tier"], 0) + 1
        slow = sum(t["reference_over_half_tl"] for t in prov["tests"])
        total += len(prov["tests"])
        rows.append(f"| {d.name} | {tiers.get('tiny', 0)} | {tiers.get('edge', 0)} | {tiers.get('stress', 0)} | "
                    f"{prov['checker']} | {len(prov['rejected'])} | {slow} |")
    text = ["# Generated tests", "",
            "Built by `python3 testlab/build.py` from fixed seeds. Supplied files in problems/ are unchanged;",
            "this folder holds only new data, with per-test provenance in each `provenance.json`.", "",
            "- `04_gen_tiny_*`: tiny inputs, answers agreed by oracle.py, the C++ reference and an independent implementation.",
            "- `05_gen_edge_*`: boundary and adversarial inputs, reference + independent implementation agree.",
            "- `06_gen_stress_*`: maximum-size inputs, reference + independent implementation agree.",
            "- On checker tasks every answer was accepted by checker.py instead of being compared.", "",
            "| Task | tiny | edge | stress | comparison | rejected | ref > TL/2 (build machine, parallel load) |",
            "|---|---|---|---|---|---|---|", *rows, "", f"Total: {total} generated tests.", ""]
    (GEN / "README.md").write_text("\n".join(text))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated task numbers or folder names")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--originals", action="store_true")
    a = ap.parse_args()
    slugs = sorted(TASKS)
    if a.only:
        slugs = [P.get(s.strip()).slug for s in a.only.split(",")]
    if a.originals:
        sys.exit(1 if check_originals(slugs) else 0)
    GEN.mkdir(exist_ok=True)
    failed = False
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        futs = {pool.submit(build_task, s, a.verify): s for s in slugs}
        for f in as_completed(futs):
            s = futs[f]
            try:
                log = f.result()
            except Exception as e:
                failed = True
                print(f"{s}: ERROR {e}")
                continue
            if a.verify:
                ok = not log["verify_mismatch"] and not log["problems"]
                failed |= not ok
                print(f"{s}: {'reproducible' if ok else 'MISMATCH ' + str(log['verify_mismatch'] + log['problems'])}")
                continue
            tiers = {}
            for t in log["tests"]:
                tiers[t["tier"]] = tiers.get(t["tier"], 0) + 1
            print(f"{s}: {len(log['tests'])} tests {tiers}" + (f"  PROBLEMS: {log['problems']}" if log["problems"] else ""))
            failed |= bool(log["problems"])
    if not a.verify:
        write_summary()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
