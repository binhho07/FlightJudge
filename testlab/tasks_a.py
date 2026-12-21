"""Generators and validators, tasks 01-07. Seeds are fixed for reproducibility."""
from common import Case, Reader, lines, is_prime, prev_prime, primes_upto, split_total

TASKS = {}


def task(slug):
    def deco(fn):
        TASKS[slug] = fn
        return fn
    return deco


# --------------------------------------------------------------------------- 01 abc293_e
def v01(text):
    r = Reader(text)
    a, x, m = r.row(3)
    assert 1 <= a <= 10**9 and 1 <= x <= 10**12 and 1 <= m <= 10**9
    r.end()


@task("01_abc293_e")
def t01():
    C = []
    tiny = [(1, 1, 1), (1, 7, 5), (2, 1, 9), (5, 5, 5), (6, 300, 6), (2, 40, 1024), (999, 13, 1000),
            (10**9, 1500, 10**9), (3, 999, 7), (4, 2000, 12), (10**9 - 1, 1999, 10**9)]
    for i, (a, x, m) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, a=a, x=x, m=m: lines([a, x, m])))
    C.append(Case("tinyrand", "tiny", 120, lambda r: lines([r.randint(1, 10**9), r.randint(1, 1500), r.randint(1, 10**9)])))
    edge = [
        (10**9, 10**12, 1), (1, 10**12, 10**9), (1, 999999999999, 999999937), (10**9, 10**12, 10**9),
        (10**9 - 1, 10**12, 10**9), (10**9 - 1, 10**12 - 1, 10**9), (500000001, 10**12, 500000000),
        (1 + 2**20, 10**12, 2**29), (3, 10**12, 2**29 * 1), (999999937, 10**12, 999999937 - 1),
        (2, 10**12, 999999937), (7, 1, 10**9), (2, 10**12, 2), (6, 10**12, 10**9 - 2),
        (998244353, 10**12, 998244352),
    ]
    for i, (a, x, m) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, a=a, x=x, m=m: lines([a, x, m])))
    for i in range(6):
        C.append(Case(f"stress{i}", "stress", 300 + i,
                      lambda r: lines([r.randint(1, 10**9), r.randint(10**11, 10**12), r.randint(10**8, 10**9)])))
    return v01, C


# --------------------------------------------------------------------------- 02 abc206_e
def v02(text):
    r = Reader(text)
    l, rr = r.row(2)
    assert 1 <= l <= rr <= 10**6
    r.end()


@task("02_abc206_e")
def t02():
    C = []
    tiny = [(1, 1), (1, 2), (2, 2), (1, 30), (6, 6), (2, 200), (97, 300), (150, 151), (1, 250), (100, 350)]
    for i, (l, r_) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, l=l, r_=r_: lines([l, r_])))
    edge = [(1, 10**6), (2, 10**6), (10**6, 10**6), (999999, 10**6), (500000, 10**6), (500001, 10**6),
            (333334, 10**6), (1, 999983), (2, 3), (250000, 750000), (1, 2)]
    for i, (l, r_) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, l=l, r_=r_: lines([l, r_])))

    def rnd(r):
        a, b = sorted((r.randint(1, 10**6), r.randint(1, 10**6)))
        return lines([a, b])
    for i in range(5):
        C.append(Case(f"stress{i}", "stress", 300 + i, rnd))
    return v02, C


# --------------------------------------------------------------------------- 03 CF1909D
def v03(text):
    r = Reader(text)
    t = r.one(1, 10**4)
    total = 0
    for _ in range(t):
        n, k = r.row(2)
        assert 1 <= n and 1 <= k <= 10**12
        total += n
        assert total <= 200000
        r.ints(n, 1, 10**12)
    r.end()


def g03(cases):
    out = [len(cases)]
    for k, a in cases:
        out += [[len(a), k], a]
    return lines(*out)


@task("03_CF1909D")
def t03():
    C = []

    def tiny(r):
        cs = []
        for _ in range(r.randint(5, 25)):
            k = r.randint(1, 9)
            n = r.randint(1, 3)
            mode = r.random()
            if mode < 0.35:
                a = [r.randint(k, k + 8) for _ in range(n)]
            elif mode < 0.7:
                a = [r.randint(1, k) for _ in range(n)]
            else:
                a = [r.randint(1, 12) for _ in range(n)]
            cs.append((k, a))
        return g03(cs)
    for i in range(10):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))

    T = 10**12
    fixed = [
        (T, [T]), (T, [T, T]), (1, [T]), (1, [T, T - 1]), (T - 1, [T, T]), (T - 1, [T, 1]),
        (5, [5, 5, 6]), (5, [5, 5, 5]), (5, [4, 6]), (2, [1, 1, 1]), (T, [1, 2]), (T, [1, 1]),
        (1, [1, 1, 2]), (3, [1, 2]), (T // 2, [T, 1]), (999999999989, [T, 999999999990]),
        (1, [T, 2]), (7, [7 + 6 * 999999999, 7 + 6 * 123456789, 13]),
    ]
    C.append(Case("edge_fixed", "edge", 200, lambda r: g03(fixed)))

    def many_small(r, big=False):
        cs, left = [], 200000
        while left > 0 and len(cs) < 10**4:
            n = min(left, 20)
            left -= n
            k = r.randint(1, 9 * 10**11 if big else 30)
            kind = r.randrange(4)
            if kind == 0:
                g = r.randint(1, 10**6)
                a = [k + g * r.randint(1, 10**5) if big else k + r.randint(1, 30) for _ in range(n)]
            elif kind == 1:
                a = [r.randint(1, k) for _ in range(n)]
            elif kind == 2:
                v = r.randint(1, T if big else 40)
                a = [v] * n
            else:
                a = [r.randint(1, T if big else 60) for _ in range(n)]
            cs.append((k, a))
        return g03(cs)
    C.append(Case("edge_many_small", "edge", 201, lambda r: many_small(r)))
    C.append(Case("edge_many_big", "edge", 202, lambda r: many_small(r, True)))

    def one_big(r, above=True, g=None):
        n = 200000
        k = r.randint(1, 10**11)
        if above:
            gg = g or r.randint(1, 10**6)
            a = [k + gg * r.randint(1, (T - k) // gg) for _ in range(n)]
        else:
            a = [r.randint(1, k - 1) if k > 1 else 1 for _ in range(n)]
        return g03([(k, a)])
    C.append(Case("stress_above", "stress", 300, lambda r: one_big(r)))
    C.append(Case("stress_below", "stress", 301, lambda r: one_big(r, False)))
    C.append(Case("stress_gcd1", "stress", 302, lambda r: one_big(r, True, 1)))
    C.append(Case("stress_biggcd", "stress", 303, lambda r: one_big(r, True, 99991 * 7)))

    def mixed_fail(r):
        n = 200000
        k = r.randint(10**6, 10**11)
        a = [k + r.randint(1, 10**9) for _ in range(n - 1)] + [k - 1]
        r.shuffle(a)
        return g03([(k, a)])
    C.append(Case("stress_onebad", "stress", 304, mixed_fail))
    return v03, C


# --------------------------------------------------------------------------- 04 CF1794D
def v04(text):
    r = Reader(text)
    n = r.one(1, 2022)
    r.ints(2 * n, 1, 10**6)
    r.end()


PR = primes_upto(10**6)


@task("04_CF1794D")
def t04():
    C = []

    def tiny(r):
        n = r.randint(1, 4)
        pool = [1, 1, 2, 2, 3, 3, 4, 5, 7, 2, 1, 6, 9, 11]
        return lines(n, [r.choice(pool) for _ in range(2 * n)])
    for i in range(10):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_fixed1", "tiny", 120, lambda r: lines(4, [2, 2, 2, 2, 3, 3, 3, 3])))
    C.append(Case("tiny_fixed2", "tiny", 121, lambda r: lines(4, [1, 1, 1, 1, 2, 3, 5, 7])))
    C.append(Case("tiny_fixed3", "tiny", 122, lambda r: lines(1, [1, 1])))
    C.append(Case("tiny_fixed4", "tiny", 123, lambda r: lines(1, [2, 1])))

    def structured(r, n, distinct_primes, exps_pool, noise=0.0):
        ps = r.sample(PR[: max(distinct_primes * 3, 50)], distinct_primes) if distinct_primes <= 5000 else r.sample(PR, distinct_primes)
        arr = []
        for i in range(n):
            arr.append(ps[i % len(ps)])
            arr.append(r.choice(exps_pool))
        for i in range(len(arr)):
            if r.random() < noise:
                arr[i] = r.randint(1, 10**6)
        r.shuffle(arr)
        return lines(n, arr)

    C.append(Case("edge_allone", "edge", 200, lambda r: lines(2022, [1] * 4044)))
    C.append(Case("edge_two", "edge", 201, lambda r: lines(2022, [2] * 4044)))
    C.append(Case("edge_bigprime", "edge", 202, lambda r: lines(2022, [999983] * 2022 + [1] * 2022)))
    C.append(Case("edge_distinct_exp1", "edge", 203, lambda r: structured(r, 2022, 2022, [1])))
    C.append(Case("edge_smallexps", "edge", 204, lambda r: structured(r, 2022, 2022, [1, 2, 3, 2, 3, 5])))
    C.append(Case("edge_fewprimes", "edge", 205, lambda r: structured(r, 2022, 2021, [1, 2])))
    C.append(Case("edge_n1_prime_prime", "edge", 206, lambda r: lines(1, [3, 3])))
    C.append(Case("edge_n1_big", "edge", 207, lambda r: lines(1, [10**6, 999983])))
    C.append(Case("edge_dup_primes", "edge", 208, lambda r: lines(2022, [2, 3, 5] * 1348)))
    C.append(Case("edge_noise", "edge", 209, lambda r: structured(r, 2022, 2022, [1, 2, 4], noise=0.01)))
    C.append(Case("stress_exp_primes", "stress", 300, lambda r: structured(r, 2022, 2022, [2, 3, 5, 7, 11, 13, 1, 1])))
    C.append(Case("stress_mixed", "stress", 301, lambda r: structured(r, 2022, 2022, list(range(1, 30)))))
    C.append(Case("stress_large_primes", "stress", 302,
                  lambda r: lines(2022, r.sample(PR[-5000:], 2022) + [r.choice([1, 1, 2, 3]) for _ in range(2022)])))
    C.append(Case("stress_random", "stress", 303, lambda r: lines(2022, [r.randint(1, 10**6) for _ in range(4044)])))
    return v04, C


# --------------------------------------------------------------------------- 05 abc208_e
def v05(text):
    r = Reader(text)
    n, k = r.row(2)
    assert 1 <= n <= 10**18 and 1 <= k <= 10**9
    r.end()


@task("05_abc208_e")
def t05():
    C = []
    tiny = [(1, 1), (9, 1), (10, 1), (10, 9), (100, 1), (1000, 5), (99999, 100), (100000, 20), (54321, 7),
            (70000, 999), (12345, 1000000000), (99999, 1)]
    for i, (n, k) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, n=n, k=k: lines([n, k])))
    E = 10**18
    edge = [(E, 1), (E, 2), (E, 10**9), (E - 1, 10**9), (E - 1, 1), (E, 387420489), (E, 387420488),
            (999999999999999999, 999999937), (100000000000000000, 1), (123456789012345678, 5040),
            (E, 362880), (987654321987654321, 2**29), (10, 10**9), (E, 536870912), (111111111111111111, 1)]
    for i, (n, k) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n, k=k: lines([n, k])))
    for i in range(6):
        C.append(Case(f"stress{i}", "stress", 300 + i,
                      lambda r: lines([r.randint(10**15, 10**18), r.choice([r.randint(1, 10**9), r.randint(1, 1000)])])))
    return v05, C


# --------------------------------------------------------------------------- 06 CF1744F
def v06(text):
    r = Reader(text)
    t = r.one(1, 10**4)
    total = 0
    for _ in range(t):
        n = r.one(1, 200000)
        total += n
        assert total <= 200000
        a = r.ints(n, 0, n - 1)
        assert sorted(a) == list(range(n)), "not a permutation"
    r.end()


def g06(perms):
    out = [len(perms)]
    for p in perms:
        out += [len(p), p]
    return lines(*out)


def zigzag(n):
    """Small values alternate between the two ends."""
    a = [0] * n
    lo, hi = 0, n - 1
    for v in range(n):
        if v % 2 == 0:
            a[lo] = v
            lo += 1
        else:
            a[hi] = v
            hi -= 1
    return a


@task("06_CF1744F")
def t06():
    C = []

    def tiny(r):
        ps = []
        for _ in range(r.randint(5, 15)):
            n = r.randint(1, 12)
            p = list(range(n))
            r.shuffle(p)
            ps.append(p)
        return g06(ps)
    for i in range(8):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_shapes", "tiny", 110, lambda r: g06([list(range(n)) for n in range(1, 13)] +
                                                            [list(range(n))[::-1] for n in range(1, 13)] +
                                                            [zigzag(n) for n in range(1, 13)])))

    def many(r, n):
        ps = []
        for _ in range(200000 // n):
            p = list(range(n))
            r.shuffle(p)
            ps.append(p)
        return g06(ps)
    C.append(Case("edge_many20", "edge", 200, lambda r: many(r, 20)))
    C.append(Case("edge_n1x10000", "edge", 201, lambda r: g06([[0]] * 10000)))
    C.append(Case("edge_identity", "edge", 202, lambda r: g06([list(range(200000))])))
    C.append(Case("edge_reverse", "edge", 203, lambda r: g06([list(range(200000))[::-1]])))
    C.append(Case("edge_zigzag", "edge", 204, lambda r: g06([zigzag(200000)])))
    C.append(Case("edge_zigzag_rev", "edge", 205, lambda r: g06([zigzag(200000)[::-1]])))

    def zero_mid(r):
        n = 200000
        rest = list(range(1, n))
        r.shuffle(rest)
        return g06([rest[: n // 2] + [0] + rest[n // 2:]])
    C.append(Case("edge_zero_mid", "edge", 206, zero_mid))
    C.append(Case("stress_random", "stress", 300, lambda r: many(r, 200000)))
    C.append(Case("stress_mid", "stress", 301, lambda r: many(r, 1000)))

    def near_sorted(r):
        n = 200000
        p = list(range(n))
        for _ in range(300):
            i, j = r.randrange(n), r.randrange(n)
            p[i], p[j] = p[j], p[i]
        return g06([p])
    C.append(Case("stress_nearsorted", "stress", 302, near_sorted))
    return v06, C


# --------------------------------------------------------------------------- 07 CF803F
def v07(text):
    r = Reader(text)
    n = r.one(1, 100000)
    r.ints(n, 1, 100000)
    r.end()


@task("07_CF803F")
def t07():
    C = []

    def tiny(r):
        n = r.randint(1, 14)
        pool = r.choice([[1, 2, 3, 4, 6], [2, 4, 6, 8, 9, 12, 15], list(range(1, 31)), [6, 10, 15, 30, 7]])
        return lines(n, [r.choice(pool) for _ in range(n)])
    for i in range(10):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_one", "tiny", 120, lambda r: lines(1, [1])))
    C.append(Case("tiny_two", "tiny", 121, lambda r: lines(1, [2])))
    N = 100000
    C.append(Case("edge_all1", "edge", 200, lambda r: lines(N, [1] * N)))
    C.append(Case("edge_allmax", "edge", 201, lambda r: lines(N, [N] * N)))
    C.append(Case("edge_all_even", "edge", 202, lambda r: lines(N, [2 * r.randint(1, N // 2) for _ in range(N)])))
    C.append(Case("edge_distinct", "edge", 203, lambda r: lines(N, r.sample(range(1, N + 1), N))))
    C.append(Case("edge_divisorrich", "edge", 204,
                  lambda r: lines(N, [r.choice([83160, 98280, 95760, 90720, 85680, 75600, 65520, 55440, 50400, 45360])
                                      for _ in range(N)])))
    C.append(Case("edge_one_odd_out", "edge", 205, lambda r: lines(N, [6] * (N - 1) + [35])))
    P7 = primes_upto(N)
    C.append(Case("edge_primes", "edge", 206, lambda r: lines(N, [r.choice(P7) for _ in range(N)])))
    C.append(Case("edge_three_pairwise", "edge", 207, lambda r: lines(N, [r.choice([6, 10, 15]) for _ in range(N)])))
    C.append(Case("stress_random", "stress", 300, lambda r: lines(N, [r.randint(1, N) for _ in range(N)])))
    C.append(Case("stress_multiples", "stress", 301,
                  lambda r: lines(N, [r.choice([2, 3, 5, 7]) * r.randint(1, N // 7) for _ in range(N)])))
    return v07, C
