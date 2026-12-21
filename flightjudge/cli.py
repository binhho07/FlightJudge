"""Command line interface. judge.py keeps working unchanged; this adds history,
generated tests, the web UI and bounded reveals.

    python3 fj.py list
    python3 fj.py submit 3 ~/main.cpp [--original] [--reveal] [--workers 4] [--stop]
    python3 fj.py history [PROBLEM]
    python3 fj.py show SUBMISSION_ID [--reveal]
    python3 fj.py serve [--port 8765] [--open]
"""
import argparse
import sys
import time
from pathlib import Path

from . import engine, store
from . import problems as P

COLORS = {"AC": "\033[32m", "WA": "\033[31m", "TLE": "\033[33m", "RE": "\033[35m", "CE": "\033[36m",
          "OLE": "\033[33m", "MLE": "\033[33m"}


def color(v: str) -> str:
    if not sys.stdout.isatty():
        return v
    return COLORS.get(v, "") + v + "\033[0m"


def cmd_list(_):
    status = store.status_by_problem()
    solved = 0
    for p in P.all_problems():
        s = status.get(p.slug, {})
        mark = "✔" if s.get("solved") else ("·" if s.get("attempts") else " ")
        solved += bool(s.get("solved"))
        n_gen = len(p.generated_tests())
        print(f"{mark} {p.index:2d}  {p.slug:<14} {p.title:<36} {p.time_ms:>5} ms  "
              f"{len(p.official_tests()):>3}+{n_gen:<3} tests  {s.get('attempts', 0)} tries")
    print(f"\nSolved {solved}/{len(P.all_problems())}")


def print_reveal(sub_id: int):
    from .server import reveal
    try:
        r = reveal(sub_id)
    except (ValueError, KeyError) as e:
        print(e)
        return
    print(f"\n--- Failed test {r['test']} ({r['group']}) — previews limited to {r['limit_bytes']} bytes")
    if r["diff"]:
        d = r["diff"]
        print(f"First difference at token #{d['token']} (expected line {d['expected_line']}, "
              f"your line {d['got_line']}): expected {d['expected']!r}, got {d['got']!r}")
    for label, key in (("Input", "input"), ("Reference" if r["checker"] == "tokens" else
                                            "Reference (one valid answer)", "expected"),
                       ("Your output", "output"), ("Your stderr", "stderr")):
        v = r.get(key)
        if not v or (key == "stderr" and not v["text"]):
            continue
        more = f" … ({v['bytes']} bytes total)" if v["truncated"] else ""
        print(f"\n[{label}]{more}\n{v['text'].rstrip()}")


def cmd_submit(a):
    p = P.get(a.problem)
    src = Path(a.source).expanduser()
    source = src.read_text()
    mode = "original" if a.original else "full"
    total = len(p.tests(mode))
    print(f"{p.index:02d} · {p.title} — {total} tests ({mode}), {p.time_ms} ms limit")
    t0 = time.time()

    def progress(phase, res, done, tot):
        if phase == "compiling":
            print("Compiling…", end="", flush=True)
        elif res is not None:
            if done == 1:
                print(" done.")
            if res.verdict != "AC" or a.verbose:
                print(f"  {res.name:<22} {color(res.verdict):<5} {res.wall_ms:>5} ms {res.mem_kb // 1024:>5} MB {res.detail}")
            elif sys.stdout.isatty():
                print(f"\r  {done}/{tot} tests done", end="", flush=True)

    j = engine.judge(p, source, mode=mode, workers=a.workers, stop_on_failure=a.stop, progress=progress)
    if sys.stdout.isatty():
        print()
    d = j.to_dict()
    sid = store.save(p.slug, mode, src.name, source, d, via="cli")
    if j.verdict == "CE":
        print("\n" + j.compile_log)
    worst = max((t.wall_ms for t in j.tests), default=0)
    print(f"\n{color(j.verdict)} {engine.VERDICT_NAMES.get(j.verdict, '')} — {j.passed}/{len(j.tests)} passed, "
          f"max {worst} ms, {time.time() - t0:.1f}s total. Saved as submission #{sid}.")
    if j.failed_test:
        print(f"First failure: {j.failed_test}" + ("" if a.reveal else "  (add --reveal to see it)"))
    if a.reveal and j.failed_test:
        print_reveal(sid)
    return 0 if j.verdict == "AC" else 1


def cmd_history(a):
    slug = P.get(a.problem).slug if a.problem else None
    for s in store.list_submissions(slug, a.limit):
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(s["created"]))
        print(f"#{s['id']:<5} {when}  {s['problem']:<14} {color(s['verdict']):<5} {s['passed']:>3}/{s['total']:<3} "
              f"{s['max_ms']:>5} ms  {s['mode']:<8} {s['filename'] or ''}")


def cmd_show(a):
    s = store.get(a.id)
    if not s:
        print("no such submission")
        return 1
    print(f"#{s['id']} {s['problem']} {color(s['verdict'])} {s['passed']}/{s['total']} ({s['mode']})")
    for t in s["tests"]:
        if t["verdict"] != "AC":
            print(f"  {t['name']:<22} {t['verdict']:<5} {t['wall_ms']} ms {t['detail']}")
    if s["compile_log"] and s["verdict"] == "CE":
        print(s["compile_log"])
    if a.reveal:
        print_reveal(a.id)
    return 0


def cmd_serve(a):
    from .server import serve
    serve(a.port, a.workers, a.open, a.verbose)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fj.py", description="FlightJudge offline judge")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list", help="list problems and status").set_defaults(fn=cmd_list)
    s = sub.add_parser("submit", help="judge a .cpp file and save it to history")
    s.add_argument("problem")
    s.add_argument("source")
    s.add_argument("--original", action="store_true", help="only the supplied tests (like judge.py)")
    s.add_argument("--reveal", action="store_true", help="show bounded previews of the first failed test")
    s.add_argument("--workers", type=int, default=1, help="parallel test runs (1 = most faithful timing)")
    s.add_argument("--stop", action="store_true", help="stop at the first failure")
    s.add_argument("-v", "--verbose", action="store_true")
    s.set_defaults(fn=cmd_submit)
    h = sub.add_parser("history", help="list past submissions")
    h.add_argument("problem", nargs="?")
    h.add_argument("--limit", type=int, default=30)
    h.set_defaults(fn=cmd_history)
    sh = sub.add_parser("show", help="show one submission")
    sh.add_argument("id", type=int)
    sh.add_argument("--reveal", action="store_true")
    sh.set_defaults(fn=cmd_show)
    sv = sub.add_parser("serve", help="start the local web UI")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--workers", type=int, default=0, help="parallel test runs per submission (default: auto)")
    sv.add_argument("--open", action="store_true", help="open the browser")
    sv.add_argument("-v", "--verbose", action="store_true")
    sv.set_defaults(fn=cmd_serve)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None):
        ap.print_help()
        return 0
    return a.fn(a) or 0


if __name__ == "__main__":
    sys.exit(main())
