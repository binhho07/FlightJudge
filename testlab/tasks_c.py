"""Generators and validators, tasks 15-21. Seeds are fixed for reproducibility."""
from common import Case, Reader, lines, is_prime, prev_prime, primes_upto, split_total

TASKS = {}


def task(slug):
    def deco(fn):
        TASKS[slug] = fn
        return fn
    return deco


# --------------------------------------------------------------------------- 15 CF487C (checker)
def v15(text):
    r = Reader(text)
    r.one(1, 100000)
    r.end()


@task("15_CF487C")
def t15():
    C = []
    for n in range(1, 10):
        C.append(Case(f"tiny_n{n}", "tiny", 100 + n, lambda r, n=n: lines(n)))
    for i, n in enumerate([100000, 99991, 99989, 65537, 97969, 99990, 49999 * 2, 961, 4, 10007, 11, 99961], 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n: lines(n)))
    P = [p for p in primes_upto(100000) if p > 50000]
    for i in range(3):
        C.append(Case(f"stress_prime{i}", "stress", 300 + i, lambda r: lines(r.choice(P))))
    C.append(Case("stress_composite", "stress", 310, lambda r: lines(r.choice([x for x in range(90000, 100000) if not is_prime(x)]))))
    return v15, C


# --------------------------------------------------------------------------- 16 CF1658D2 (checker)
def v16(text):
    r = Reader(text)
    t = r.one(1, 100000)
    total = 0
    for _ in range(t):
        l, rr = r.row(2)
        assert 0 <= l <= rr < 2**17
        total += rr - l + 1
        assert total <= 2**17
        a = r.ints(rr - l + 1, 0, 2**17 - 1)
        assert len(set(a)) == len(a), "values must be distinct"
        # The statement promises a valid x. Small cases are checked here directly; for
        # all cases the build also requires checker.py to accept both the reference
        # and the independent answers, which certifies that some x exists.
        if len(a) <= 64:
            assert _exists(a, l, rr), "no valid x"
    r.end()


def _exists(a, l, r):
    target = set(range(l, r + 1))
    return any(all((v ^ x) in target for v in a) for x in {a[0] ^ y for y in range(l, r + 1)})


def g16(cases):
    out = [len(cases)]
    for l, r_, x, rng in cases:
        a = [v ^ x for v in range(l, r_ + 1)]
        rng.shuffle(a)
        out += [[l, r_], a]
    return lines(*out)


@task("16_CF1658D2")
def t16():
    C = []

    def tiny(r):
        cs = []
        for _ in range(r.randint(1, 4)):
            l = r.randint(0, 12)
            rr = r.randint(l, l + r.randint(0, 6))
            x = r.randint(0, 31) if r.random() < .7 else r.randint(0, 2**17 - 1) & ~31
            cs.append((l, rr, x, r))
        return g16(cs)
    for i in range(10):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_zero", "tiny", 120, lambda r: g16([(0, 0, 0, r), (0, 0, 5, r), (3, 3, 3, r)])))
    M = 2**17 - 1
    C.append(Case("edge_full_x0", "edge", 200, lambda r: g16([(0, M, 0, r)])))
    C.append(Case("edge_full_xrand", "edge", 201, lambda r: g16([(0, M, r.randint(0, M), r)])))
    C.append(Case("edge_1_to_max", "edge", 202, lambda r: g16([(1, M, r.randint(0, M), r)])))
    C.append(Case("edge_0_to_maxm1", "edge", 203, lambda r: g16([(0, M - 1, r.randint(0, M), r)])))
    C.append(Case("edge_cross_2_16", "edge", 204, lambda r: g16([(2**16 - 5000, 2**16 + 7000, r.randint(0, M), r)])))
    C.append(Case("edge_singletons", "edge", 205,
                  lambda r: g16([(v, v, r.randint(0, M), r) for v in (r.randint(0, M) for _ in range(100000))])))
    C.append(Case("edge_pairs", "edge", 206,
                  lambda r: g16([(l, l + 1, r.randint(0, M), r) for l in (r.randint(0, M - 1) for _ in range(65536))])))

    def odd_ranges(r):
        cs, left = [], 2**17
        while left > 8:
            ln = min(left, r.choice([3, 5, 7, 9, 15, 17, 33, 1023, 1025]))
            l = r.randint(0, 2**17 - ln)
            cs.append((l, l + ln - 1, r.randint(0, M), r))
            left -= ln
        return g16(cs)
    C.append(Case("edge_odd_lengths", "edge", 207, odd_ranges))
    C.append(Case("edge_aligned_pow2", "edge", 208,
                  lambda r: g16([(1024 * i, 1024 * i + 1023, r.randint(0, M), r) for i in range(128)])))

    def rnd(r, parts):
        sizes = split_total(r, 2**17, parts)
        cs = []
        for s in sizes:
            l = r.randint(0, 2**17 - s)
            cs.append((l, l + s - 1, r.randint(0, M), r))
        return g16(cs)
    C.append(Case("stress_one_big", "stress", 300, lambda r: rnd(r, 1)))
    C.append(Case("stress_few", "stress", 301, lambda r: rnd(r, 10)))
    C.append(Case("stress_many", "stress", 302, lambda r: rnd(r, 5000)))
    return v16, C


# --------------------------------------------------------------------------- 17 abc227_g
def v17(text):
    r = Reader(text)
    n, k = r.row(2)
    assert 1 <= n <= 10**12 and 0 <= k <= min(n, 10**6)
    r.end()


@task("17_abc227_g")
def t17():
    C = []
    tiny = [(1, 0), (1, 1), (2, 1), (10, 5), (30, 15), (36, 18), (40, 20), (100, 3), (1000, 2), (10**5, 1),
            (12, 0), (25, 25), (97, 2)]
    for i, (n, k) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, n=n, k=k: lines([n, k])))
    T = 10**12
    edge = [(T, 0), (T, 1), (T, 10**6), (999999999989, 10**6), (10**6, 10**6), (10**6, 500000), (2 * 10**6, 10**6),
            (T - 1, 10**6), (T, 999999), (999966000289, 10**6), (999966000289 + 500000, 10**6), (T, 2),
            (10**6 + 1, 10**6), (963761198400, 10**6), (T, 500000)]
    for i, (n, k) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n, k=k: lines([n, k])))

    def rnd(r):
        n = r.randint(10**6, T)
        return lines([n, r.randint(0, 10**6)])
    for i in range(5):
        C.append(Case(f"stress{i}", "stress", 300 + i, rnd))
    return v17, C


# --------------------------------------------------------------------------- 18 arc145_c
def v18(text):
    r = Reader(text)
    r.one(1, 200000)
    r.end()


@task("18_arc145_c")
def t18():
    C = []
    for n in (1, 2, 3):
        C.append(Case(f"tiny_n{n}", "tiny", 100 + n, lambda r, n=n: lines(n)))
    for i, n in enumerate([4, 5, 200000, 199999, 100000, 131072, 99991, 7, 1000, 65535], 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n: lines(n)))
    for i in range(3):
        C.append(Case(f"stress{i}", "stress", 300 + i, lambda r: lines(r.randint(100000, 200000))))
    return v18, C


# --------------------------------------------------------------------------- 19 abc240_g
def v19(text):
    r = Reader(text)
    n, x, y, z = r.row(4)
    assert 1 <= n <= 10**7 and all(-10**7 <= v <= 10**7 for v in (x, y, z))
    r.end()


@task("19_abc240_g")
def t19():
    C = []

    def tiny(r):
        n = r.randint(1, 12)
        return lines([n] + [r.randint(-4, 4) for _ in range(3)])
    for i in range(8):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_fixed1", "tiny", 110, lambda r: lines([12, 0, 0, 0])))
    C.append(Case("tiny_fixed2", "tiny", 111, lambda r: lines([12, 12, 0, 0])))
    C.append(Case("tiny_fixed3", "tiny", 112, lambda r: lines([11, -3, 4, -4])))
    M = 10**7
    edge = [(1, 0, 0, 0), (1, 1, 0, 0), (1, -1, 0, 0), (M, 0, 0, 0), (M, M, 0, 0), (M, 0, -M, 0), (M, 0, 0, M - 1),
            (M, M // 3, -(M // 3), M - 2 * (M // 3)), (M - 1, 0, 0, 0), (M - 1, 1, 1, 1), (M, -M, -M, -M), (5, M, M, M),
            (M, 2, 0, 0), (M, 4999999, -2500000, 2500001), (9999999, -3333333, 3333333, 3333333), (2, 0, 0, 0)]
    for i, (n, x, y, z) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n, x=x, y=y, z=z: lines([n, x, y, z])))

    def rnd(r):
        n = r.randint(M // 2, M)
        while True:
            x, y, z = (r.randint(-n // 3, n // 3) for _ in range(3))
            if (abs(x) + abs(y) + abs(z) - n) % 2 == 0:
                return lines([n, x, y, z])
    for i in range(5):
        C.append(Case(f"stress{i}", "stress", 300 + i, rnd))
    return v19, C


# --------------------------------------------------------------------------- 20 abc222_g
def v20(text):
    r = Reader(text)
    t = r.one(1, 200)
    for _ in range(t):
        r.one(1, 10**8)
    r.end()


@task("20_abc222_g")
def t20():
    C = []

    def tiny(r):
        t = r.randint(20, 60)
        return lines(t, *[r.randint(1, 3000) for _ in range(t)])
    for i in range(5):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_first", "tiny", 110, lambda r: lines(200, *range(1, 201))))
    big_primes = []
    v = 10**8
    while len(big_primes) < 200:
        v = prev_prime(v - 1)
        big_primes.append(v)
    C.append(Case("edge_big_primes", "edge", 200, lambda r: lines(200, *big_primes)))
    special = [1, 2, 4, 5, 8, 10, 16, 20, 25, 40, 10**8, 99999999, 99999989, 2 * 49999991, 9973**2, 3**16, 7**9,
               2 * 3**16, 9 * 11111111, 11111111, 7, 11, 13, 17, 19, 23, 999983, 1999966, 1000003 * 9, 2 * 9973**2,
               99999959 * 1, 2**26, 5**11, 6, 9, 81, 3 * 33333331, 2 * 33333331, 4 * 7, 22]
    special = [s for s in special if 1 <= s <= 10**8]
    C.append(Case("edge_special", "edge", 201, lambda r: lines(len(special), *special)))

    def doubles(r):
        vals = [2 * prev_prime(r.randint(10**7, 5 * 10**7)) for _ in range(200)]
        return lines(200, *vals)
    C.append(Case("edge_twice_primes", "edge", 202, doubles))
    C.append(Case("edge_multiples_bad", "edge", 203, lambda r: lines(200, *[r.choice([4, 5]) * r.randint(1, 2 * 10**7) for _ in range(200)])))
    C.append(Case("stress_random", "stress", 300, lambda r: lines(200, *[r.randint(1, 10**8) for _ in range(200)])))
    C.append(Case("stress_large", "stress", 301, lambda r: lines(200, *[r.randint(9 * 10**7, 10**8) for _ in range(200)])))
    return v20, C


# --------------------------------------------------------------------------- 21 arc202_c
def v21(text):
    r = Reader(text)
    n = r.one(1, 200000)
    r.ints(n, 1, 200000)
    r.end()


@task("21_arc202_c")
def t21():
    C = []

    def tiny(r):
        n = r.randint(1, 10)
        return lines(n, [r.randint(1, 40) for _ in range(n)])
    for i in range(10):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_divchain", "tiny", 120, lambda r: lines(6, [1, 2, 4, 8, 16, 32])))
    C.append(Case("tiny_repeat", "tiny", 121, lambda r: lines(5, [6, 6, 3, 2, 6])))
    N = 200000
    C.append(Case("edge_n1_one", "edge", 200, lambda r: lines(1, [1])))
    C.append(Case("edge_all1", "edge", 201, lambda r: lines(N, [1] * N)))
    C.append(Case("edge_allmax", "edge", 202, lambda r: lines(N, [N] * N)))
    C.append(Case("edge_increasing", "edge", 203, lambda r: lines(N, list(range(1, N + 1)))))
    C.append(Case("edge_decreasing", "edge", 204, lambda r: lines(N, list(range(N, 0, -1)))))
    C.append(Case("edge_divrich", "edge", 205,
                  lambda r: lines(N, [r.choice([166320, 196560, 110880, 180180, 191520, 151200, 120120, 138600])
                                      for _ in range(N)])))
    P = [p for p in primes_upto(N)]
    C.append(Case("edge_primes", "edge", 206, lambda r: lines(N, [r.choice(P[-3000:]) for _ in range(N)])))
    C.append(Case("edge_pow2", "edge", 207, lambda r: lines(18, [2**i for i in range(17, -1, -1)])))
    C.append(Case("stress_random", "stress", 300, lambda r: lines(N, [r.randint(1, N) for _ in range(N)])))
    C.append(Case("stress_perm", "stress", 301, lambda r: lines(N, r.sample(range(1, N + 1), N))))
    C.append(Case("stress_smooth", "stress", 302,
                  lambda r: lines(N, [min(N, r.choice([2, 3, 4, 6, 12]) * r.randint(1, N // 12)) for _ in range(N)])))
    return v21, C
