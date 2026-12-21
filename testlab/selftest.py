#!/usr/bin/env python3
"""End-to-end self-test for FlightJudge. Uses a throwaway history database.

  python3 testlab/selftest.py            everything
  python3 testlab/selftest.py --quick    skip the full reference run

Checks:
  * engine verdicts: AC, WA, CE, RE (exit code and signal), TLE, OLE, MLE, deep recursion;
  * every reference solution is AC on supplied + generated tests, run sequentially,
    and its slowest test stays below the time limit;
  * wrong submissions are rejected (perturbed answers on every token task);
  * checker tasks: valid alternative answers are accepted, invalid ones rejected;
  * failure previews are bounded; the server refuses foreign hosts/origins and
    state-changing requests without the custom header, and binds to loopback only.
"""
import json
import os
import random
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
os.environ["FLIGHTJUDGE_DATA"] = tempfile.mkdtemp(prefix="fj-selftest-")
sys.path.insert(0, str(ROOT))
from flightjudge import engine, store  # noqa: E402
from flightjudge import problems as P  # noqa: E402

FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


HEADER = "#include <bits/stdc++.h>\nusing namespace std;\n"


def verdicts():
    print("Engine verdicts (problem 01, 2000 ms)")
    p = P.get(1)
    progs = {
        "CE": "int main( { return 0; }",
        "RE": HEADER + "int main(){ return 3; }",
        "RE_signal": HEADER + "int main(){ volatile int *p = nullptr; *p = 1; }",
        "TLE": HEADER + "int main(){ volatile unsigned long long x=0; while(true) x++; }",
        "OLE": HEADER + "int main(){ string s(1<<20,'7'); while(true) fwrite(s.data(),1,s.size(),stdout); }",
        "WA": HEADER + "int main(){ cout << 42 << endl; }",
    }
    for want, src in progs.items():
        j = engine.judge(p, src, mode="samples")
        check(j.verdict == want.split("_")[0], f"{want:<9} -> {j.verdict} {j.tests[0].detail if j.tests else ''}")
    # MLE: 256 MB task, touch ~400 MB
    p3 = P.get(3)
    j = engine.judge(p3, HEADER + "int main(){ size_t n=400u<<20; char*b=(char*)malloc(n); for(size_t i=0;i<n;i+=4096)b[i]=1;"
                     " int t; cin>>t; while(t--){int n; long long k; cin>>n>>k; for(int i=0;i<n;i++){long long x;cin>>x;} cout<<0<<'\\n';} cerr<<(int)b[4096]; }",
                     mode="samples")
    check(j.verdict == "MLE", f"MLE       -> {j.verdict} (peak {j.tests[0].mem_kb // 1024} MB)")
    check(j.tests[0].mem_kb > 256 * 1024, "peak memory is measured")
    deep = HEADER + ("int f(int n){ volatile char pad[64]; pad[0]=n; return n? f(n-1)+(pad[0]&0) : 0; }"
                     "int main(){ long long a,x,m; cin>>a>>x>>m; cerr<<f(2000000); cout<<\"5\\n\"; }")
    j = engine.judge(p, deep, mode="samples")
    check(j.tests[0].verdict != "RE", f"2e6-deep recursion does not overflow the stack ({j.tests[0].verdict})")


def references(quick: bool):
    print("Reference solutions on the full test set (sequential)")
    for p in P.all_problems():
        if quick and p.index > 3:
            break
        src = (p.path / "solutions" / "reference.cpp").read_text()
        t0 = time.time()
        j = engine.judge(p, src, mode="full", workers=1)
        worst = max(t.wall_ms for t in j.tests)
        check(j.verdict == "AC" and worst < p.time_ms,
              f"{p.slug:<14} {j.verdict} {j.passed}/{len(j.tests)} worst {worst} ms / {p.time_ms} ms ({time.time() - t0:.1f}s)")


def perturb(tokens, rng):
    """A wrong output: change one token (numbers +1, words swapped)."""
    toks = list(tokens)
    i = rng.randrange(len(toks))
    t = toks[i]
    try:
        toks[i] = str(int(t) + 1).encode()
    except ValueError:
        toks[i] = b"NO" if t != b"NO" else b"YES"
    return b"\n".join(toks) + b"\n"


def independent_valid(p, inp: str, out: str) -> bool:
    """Validity of an answer for the two checker tasks, written separately from checker.py."""
    data = list(map(int, inp.split()))
    toks = out.split()
    if p.meta["original_index"] == 15:
        n = data[0]
        possible = n in (1, 4) or (n > 1 and all(n % d for d in range(2, int(n ** .5) + 1)))
        if not possible:
            return toks == ["NO"]
        if len(toks) != n + 1 or toks[0] != "YES":
            return False
        try:
            a = [int(x) for x in toks[1:]]
        except ValueError:
            return False
        if sorted(a) != list(range(1, n + 1)):
            return False
        pref, v = set(), 1
        for x in a:
            v = v * x % n
            pref.add(v)
        return len(pref) == n
    t, pos = data[0], 1
    if len(toks) != t:
        return False
    for i in range(t):
        l, r = data[pos], data[pos + 1]
        a = data[pos + 2: pos + 3 + r - l]
        pos += 3 + r - l
        try:
            x = int(toks[i])
        except ValueError:
            return False
        if x < 0 or sorted(v ^ x for v in a) != list(range(l, r + 1)):
            return False
    return True


def wrong_answers():
    print("Wrong outputs are rejected (token tasks: perturbed answers; checker tasks: invalid answers)")
    rng = random.Random(7)
    for p in P.all_problems():
        tests = p.tests("full")
        sample = rng.sample(tests, min(25, len(tests)))
        rejected = 0
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            for t in sample:
                toks = t.ans.read_bytes().split()
                if not toks:
                    continue
                bad = perturb(toks, rng)
                out.write_bytes(bad)
                verdict = engine.check_output(p, t, out)
                truly_valid = p.checker is not None and independent_valid(p, t.inp.read_text(), bad.decode())
                # Checker tasks may have several valid answers: the checker must agree with an
                # independent validity check. Token tasks: the perturbed output is always wrong.
                rejected += (verdict == truly_valid) if p.checker else (not verdict)
                # Also: the exact reference answer must be accepted.
                out.write_bytes(t.ans.read_bytes())
                assert engine.check_output(p, t, out), f"{p.slug}/{t.name}: reference answer rejected"
        what = "checker agreed with an independent validity check on" if p.checker else "rejected"
        check(rejected == len(sample), f"{p.slug:<14} {what} {rejected}/{len(sample)} perturbed outputs; accepted all references")


def checker_alternatives():
    print("Checker tasks accept valid alternatives and reject invalid answers")
    # 15: alternative permutations for primes; invalid mutations.
    p = P.get(15)

    def ok(n, text):
        with tempfile.TemporaryDirectory() as d:
            fi, fo = Path(d) / "in", Path(d) / "out"
            fi.write_text(f"{n}\n")
            fo.write_text(text)
            return subprocess.run([sys.executable, str(p.checker), str(fi), str(fo)]).returncode == 0

    def construct(n, gen):  # valid answer using an arbitrary first element generator
        # prefix products must hit every residue: start with 1, end with n, middle by modular steps
        seq = [1]
        for i in range(2, n):
            seq.append(i * pow(i - 1, n - 2, n) % n)
        seq.append(n)
        return seq
    for n in (5, 7, 11, 13, 9973):
        base = construct(n, None)
        # a second valid answer: prefix residues in the order 1, 1/2, 1/3, ... (mod n)
        alt = [1] + [(i - 1) * pow(i, n - 2, n) % n for i in range(2, n)] + [n]
        check(sorted(alt) == list(range(1, n + 1)) and alt != base and ok(n, "YES\n" + "\n".join(map(str, alt)) + "\n"),
              f"CF487C n={n}: a different valid permutation is accepted")
        bad = base[:]
        bad[1], bad[2] = bad[2], bad[1]
        check(not ok(n, "YES\n" + "\n".join(map(str, bad)) + "\n"), f"CF487C n={n}: swapped entries rejected")
        check(not ok(n, "NO\n"), f"CF487C n={n}: NO rejected")
        check(not ok(n, "YES\n" + "\n".join(map(str, base)) + "\n1\n"), f"CF487C n={n}: extra token rejected")
        check(not ok(n, "YES\n" + "\n".join(map(str, base[:-1])) + "\n"), f"CF487C n={n}: missing token rejected")
    check(ok(6, "NO\n") and not ok(6, "YES\n1\n2\n3\n4\n5\n6\n"), "CF487C n=6: only NO accepted")
    check(ok(4, "YES\n1\n3\n2\n4\n") and not ok(4, "NO\n"), "CF487C n=4: special case")

    # 16: when several x are valid, every one is accepted; others rejected.
    p = P.get(16)
    rng = random.Random(3)
    cases, expect = [], []
    for _ in range(40):
        k = rng.randint(0, 6)
        l = rng.randint(0, 2**17 // 2**k - 1) * 2**k
        r = l + 2**k - 1                         # aligned block: many valid x
        x = rng.randint(0, 2**17 - 1)
        a = [v ^ x for v in range(l, r + 1)]
        rng.shuffle(a)
        valid = sorted(y for y in range(2**17) if all(l <= (v ^ y) <= r for v in a)) if k <= 3 else None
        cases.append((l, r, a, x, valid))
    inp = f"{len(cases)}\n" + "".join(f"{l} {r}\n{' '.join(map(str, a))}\n" for l, r, a, _, _ in cases)

    def ok16(xs):
        with tempfile.TemporaryDirectory() as d:
            fi, fo = Path(d) / "in", Path(d) / "out"
            fi.write_text(inp)
            fo.write_text("\n".join(map(str, xs)) + "\n")
            return subprocess.run([sys.executable, str(p.checker), str(fi), str(fo)]).returncode == 0
    alt = [(c[4][-1] if c[4] else c[3]) for c in cases]
    first = [(c[4][0] if c[4] else c[3]) for c in cases]
    check(ok16(alt) and ok16(first), "CF1658D2: smallest and largest valid x both accepted")
    multi = sum(1 for c in cases if c[4] and len(c[4]) > 1)
    check(multi > 5, f"CF1658D2: {multi} cases really have several valid answers")
    wrong = [c[3] ^ (2**17) for c in cases]
    check(not ok16(wrong), "CF1658D2: x outside [0, 2^17) rejected")
    bad = list(first)
    i = next(i for i, c in enumerate(cases) if c[4] is not None)
    bad[i] = next(y for y in range(2**17) if y not in set(cases[i][4]))
    check(not ok16(bad), "CF1658D2: an invalid x in one case rejected")
    check(not ok16(first[:-1]), "CF1658D2: missing answer rejected")
    check(not ok16(first + [0]), "CF1658D2: extra answer rejected")


def previews_and_store():
    print("Bounded reveal and history")
    from flightjudge.server import reveal
    p = P.get(21)
    j = engine.judge(p, HEADER + "int main(){ for(int i=0;i<300000;i++) cout << 123456789 << '\\n'; }", mode="full",
                     workers=4, stop_on_failure=True)
    sid = store.save(p.slug, "full", "x.cpp", "src", j.to_dict())
    r = reveal(sid)
    check(j.verdict == "WA", f"WA detected ({j.failed_test})")
    check(len(r["input"]["text"].encode()) <= engine.PREVIEW_BYTES and len(r["output"]["text"].encode()) <= engine.PREVIEW_BYTES
          and len(r["expected"]["text"].encode()) <= engine.PREVIEW_BYTES, "reveal previews are capped at 4 KiB per field")
    check(r["diff"] is not None and r["diff"]["token"] >= 1, "first differing token reported")
    check(store.get(sid)["revealed"] == 1, "reveal is recorded on the submission")
    ok_src = (P.get(1).path / "solutions" / "reference.cpp").read_text()
    jj = engine.judge(P.get(1), ok_src, mode="original")
    sid2 = store.save(P.get(1).slug, "original", "a.cpp", ok_src, jj.to_dict())
    try:
        reveal(sid2)
        check(False, "reveal refused for an accepted submission")
    except ValueError:
        check(True, "reveal refused for an accepted submission")
    st = store.status_by_problem()
    check(st[P.get(1).slug]["solved"] and not st[p.slug]["solved"], "accepted status tracked per problem")


def server_security():
    print("Server: loopback only, host/origin checks, custom header for POST")
    port = 18765 + random.randint(0, 500)
    proc = subprocess.Popen([sys.executable, str(ROOT / "fj.py"), "serve", "--port", str(port)], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=os.environ.copy())
    try:
        base = f"http://127.0.0.1:{port}"
        for _ in range(100):
            try:
                urllib.request.urlopen(base + "/api/status", timeout=1)
                break
            except Exception:
                time.sleep(0.1)

        def req(path, method="GET", headers=None, body=None):
            rq = urllib.request.Request(base + path, method=method, headers=headers or {}, data=body)
            try:
                with urllib.request.urlopen(rq, timeout=10) as r:
                    return r.status, r.read(), dict(r.headers)
            except urllib.error.HTTPError as e:
                return e.code, e.read(), dict(e.headers)
        s, body, h = req("/")
        check(s == 200 and "default-src 'none'" in h.get("Content-Security-Policy", ""), "index served with strict CSP")
        s, _, _ = req("/api/problems", headers={"Host": f"evil.example:{port}"})
        check(s == 403, "foreign Host header rejected (DNS rebinding)")
        s, _, _ = req("/api/problems", headers={"Origin": "http://evil.example"})
        check(s == 403, "cross-origin GET rejected")
        payload = json.dumps({"problem": 1, "source": "int main(){}"}).encode()
        s, _, _ = req("/api/submit", "POST", {"Content-Type": "application/json"}, payload)
        check(s == 403, "POST without X-FlightJudge header rejected")
        s, _, _ = req("/api/submit", "POST", {"Content-Type": "text/plain", "X-FlightJudge": "1"}, payload)
        check(s == 403, "POST with a non-JSON content type rejected")
        s, _, _ = req("/api/submit", "POST", {"Content-Type": "application/json", "X-FlightJudge": "1",
                                              "Origin": "http://evil.example"}, payload)
        check(s == 403, "POST from a foreign Origin rejected")
        s, _, _ = req("/../judge.py")
        check(s == 404, "no path traversal to project files")
        s, body, _ = req("/api/problems/15")
        txt = body.decode()
        check(s == 200 and "reference" not in json.loads(txt).get("statement", "").lower() and "solutions/" not in txt,
              "problem API exposes statement and samples only")
        src = (P.get(1).path / "solutions" / "reference.cpp").read_text()
        s, body, _ = req("/api/submit", "POST", {"Content-Type": "application/json", "X-FlightJudge": "1"},
                         json.dumps({"problem": 1, "source": src, "mode": "original"}).encode())
        jid = json.loads(body)["job"]
        for _ in range(300):
            s, body, _ = req(f"/api/jobs/{jid}")
            job = json.loads(body)
            if job["state"] in ("done", "error"):
                break
            time.sleep(0.1)
        check(job["result"]["verdict"] == "AC" and job["submission_id"], "UI submit endpoint judges and saves")
        check("failure" not in job["result"], "job results carry no hidden-test previews")
        out = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN"], capture_output=True, text=True).stdout
        check("127.0.0.1:" + str(port) in out and "*:" + str(port) not in out, "listening on 127.0.0.1 only")
    finally:
        proc.terminate()
        proc.wait(5)


def main():
    quick = "--quick" in sys.argv
    t0 = time.time()
    verdicts()
    checker_alternatives()
    wrong_answers()
    previews_and_store()
    server_security()
    references(quick)
    print(f"\n{'ALL PASSED' if not FAILS else str(len(FAILS)) + ' FAILED'} in {time.time() - t0:.0f}s")
    for f in FAILS:
        print("  -", f)
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
