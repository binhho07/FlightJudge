"""Generators and validators, tasks 08-14. Seeds are fixed for reproducibility."""
from common import Case, Reader, lines, is_prime, prev_prime, next_prime, iroot

TASKS = {}


def task(slug):
    def deco(fn):
        TASKS[slug] = fn
        return fn
    return deco


# --------------------------------------------------------------------------- 08 abc384_f
def v08(text):
    r = Reader(text)
    n = r.one(1, 200000)
    r.ints(n, 1, 10**7)
    r.end()


@task("08_abc384_f")
def t08():
    C = []

    def tiny(r):
        n = r.randint(1, 60)
        hi = r.choice([8, 64, 10**7])
        return lines(n, [r.randint(1, hi) for _ in range(n)])
    for i in range(8):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_one", "tiny", 110, lambda r: lines(1, [10**7])))
    C.append(Case("tiny_pow2", "tiny", 111, lambda r: lines(24, [2**i for i in range(24)])))
    N, M = 200000, 10**7
    C.append(Case("edge_allmax", "edge", 200, lambda r: lines(N, [M] * N)))
    C.append(Case("edge_all1", "edge", 201, lambda r: lines(N, [1] * N)))
    C.append(Case("edge_pow2", "edge", 202, lambda r: lines(N, [2 ** r.randint(0, 23) for _ in range(N)])))
    # Pairs summing to large powers of two.
    C.append(Case("edge_complements", "edge", 203,
                  lambda r: lines(N, [(2**23 + d) if r.random() < .5 else (2**23 - d)
                                      for d in (r.randint(0, 1600000) for _ in range(N))])))
    C.append(Case("edge_odd", "edge", 204, lambda r: lines(N, [2 * r.randint(0, M // 2 - 1) + 1 for _ in range(N)])))
    C.append(Case("edge_highpow_mult", "edge", 205,
                  lambda r: lines(N, [(2 ** r.randint(10, 20)) * r.randint(1, 9) for _ in range(N)])))
    C.append(Case("edge_n2", "edge", 206, lambda r: lines(2, [M, M - 1])))
    C.append(Case("stress_random", "stress", 300, lambda r: lines(N, [r.randint(1, M) for _ in range(N)])))
    C.append(Case("stress_small_vals", "stress", 301, lambda r: lines(N, [r.randint(1, 1000) for _ in range(N)])))
    C.append(Case("stress_mixed", "stress", 302,
                  lambda r: lines(N, [r.randint(1, M) if r.random() < .5 else r.randint(1, 50) * 2 ** r.randint(0, 17)
                                      for _ in range(N)])))
    return v08, C


# --------------------------------------------------------------------------- 09 abc297_f
def v09(text):
    r = Reader(text)
    h, w, k = r.row(3)
    assert 1 <= h <= 1000 and 1 <= w <= 1000 and 1 <= k <= h * w
    r.end()


@task("09_abc297_f")
def t09():
    C = []
    tiny = [(1, 1, 1), (1, 5, 2), (5, 1, 3), (2, 3, 2), (3, 3, 4), (4, 4, 8), (4, 4, 1), (4, 4, 16), (2, 8, 5),
            (3, 5, 7), (1, 16, 8)]
    for i, (h, w, k) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, h=h, w=w, k=k: lines([h, w, k])))
    edge = [(1000, 1000, 1), (1000, 1000, 2), (1000, 1000, 10**6), (1000, 1000, 10**6 - 1), (1, 1000, 500),
            (1000, 1, 999), (1, 1000, 1000), (1000, 999, 3), (2, 1000, 1999), (1000, 1000, 500000), (1, 1, 1)]
    for i, (h, w, k) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, h=h, w=w, k=k: lines([h, w, k])))

    def rnd(r):
        h, w = r.randint(500, 1000), r.randint(500, 1000)
        return lines([h, w, r.randint(1, h * w)])
    for i in range(5):
        C.append(Case(f"stress{i}", "stress", 300 + i, rnd))
    return v09, C


# --------------------------------------------------------------------------- 10 abc226_f
def v10(text):
    r = Reader(text)
    n, k = r.row(2)
    assert 2 <= n <= 50 and 1 <= k <= 10000
    r.end()


@task("10_abc226_f")
def t10():
    C = []
    tiny = [(2, 1), (3, 1), (4, 2), (5, 10000), (6, 3), (7, 7), (7, 1), (6, 9999), (5, 1)]
    for i, (n, k) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, n=n, k=k: lines([n, k])))
    edge = [(50, 1), (50, 2), (49, 10000), (2, 10000), (50, 9999), (10, 1), (37, 4321), (48, 1), (23, 10000)]
    for i, (n, k) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n, k=k: lines([n, k])))
    for i in range(4):
        C.append(Case(f"stress{i}", "stress", 300 + i, lambda r: lines([r.randint(30, 50), r.randint(1, 10000)])))
    return v10, C


# --------------------------------------------------------------------------- 11 CF1646E
def v11(text):
    r = Reader(text)
    n, m = r.row(2)
    assert 1 <= n <= 10**6 and 1 <= m <= 10**6
    r.end()


@task("11_CF1646E")
def t11():
    C = []
    tiny = [(1, 1), (1, 30), (30, 1), (2, 30), (16, 16), (30, 30), (27, 5), (40, 12), (8, 40), (36, 20), (32, 33)]
    for i, (n, m) in enumerate(tiny, 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, n=n, m=m: lines([n, m])))
    M = 10**6
    edge = [(1, M), (M, 1), (M, M), (2, M), (M, 2), (M, 19), (M, 20), (M, 21), (4, M), (999999, M), (524288, M),
            (524287, M), (1000, M), (M, 1000), (3, 3)]
    for i, (n, m) in enumerate(edge, 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n, m=m: lines([n, m])))
    for i in range(5):
        C.append(Case(f"stress{i}", "stress", 300 + i, lambda r: lines([r.randint(1, M), r.randint(1, M)])))
    return v11, C


# --------------------------------------------------------------------------- 12 CF1717E
def v12(text):
    r = Reader(text)
    r.one(3, 100000)
    r.end()


@task("12_CF1717E")
def t12():
    C = []
    for i, n in enumerate([3, 4, 6, 12, 97, 360, 720, 1024, 1259, 1500], 1):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, lambda r, n=n: lines(n)))
    for i, n in enumerate([100000, 99991, 83160, 65536, 99999, 98280, 99989, 77777, 50000, 2 * 49999], 1):
        C.append(Case(f"edge{i}", "edge", 200 + i, lambda r, n=n: lines(n)))
    for i in range(4):
        C.append(Case(f"stress{i}", "stress", 300 + i, lambda r: lines(r.randint(50000, 100000))))
    return v12, C


# --------------------------------------------------------------------------- 13 abc293_f
def v13(text):
    r = Reader(text)
    t = r.one(1, 1000)
    for _ in range(t):
        r.one(2, 10**18)
    r.end()


def from_digits(digs, b):
    v = 0
    for d in digs:
        v = v * b + d
    return v


@task("13_abc293_f")
def t13():
    C = []

    def tiny(r):
        t = r.randint(10, 40)
        return lines(t, *[r.randint(2, 4000) for _ in range(t)])
    for i in range(6):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_first", "tiny", 110, lambda r: lines(199, *range(2, 201))))

    def crafted(r):
        # Numbers whose base-b digits are all 0/1 for some large b, plus near misses.
        vals = []
        E = 10**18
        while len(vals) < 1000:
            L = r.randint(2, 6)
            hi = iroot(E, L - 1)
            b = r.randint(2, max(2, hi))
            digs = [1] + [r.randint(0, 1) for _ in range(L - 1)]
            v = from_digits(digs, b)
            if v > E:
                continue
            d = r.choice([0, 0, 0, 1, -1, 2])
            if 2 <= v + d <= E:
                vals.append(v + d)
        return lines(len(vals), *vals[:1000])
    C.append(Case("edge_crafted1", "edge", 200, crafted))
    C.append(Case("edge_crafted2", "edge", 201, crafted))

    def powers(r):
        E = 10**18
        vals = [E, E - 1, 2, 3, 4, 5, 6, 10**9 * 10**9, 999999999**2, 999999999**2 - 1, 999999999**2 + 1,
                (10**6) ** 3, 999999**3, 999999**3 + 1, 999999**3 - 1, 999999**2 + 999999, 10**9 + 1, 10**9 * (10**9 - 1),
                2**59, 2**59 + 1, 2**59 - 1, 3**37, 3**37 + 1, 1000001**2, 1000001**3, 1000001**2 + 1]
        for k in (2, 3, 4, 5, 6):
            b = iroot(E, k)
            for bb in (b, b - 1):
                for d in (-1, 0, 1):
                    v = bb ** k + d
                    if 2 <= v <= E:
                        vals.append(v)
                s = sum(bb ** j for j in range(k + 1))
                if s <= E:
                    vals += [s, s - 1]
        while len(vals) < 1000:
            b = r.randint(2, 10**9)
            v = b * b + r.choice([0, 1, b, b + 1])
            if v <= E:
                vals.append(v)
        vals = [v for v in vals if 2 <= v <= E][:1000]
        return lines(len(vals), *vals)
    C.append(Case("edge_powers", "edge", 202, powers))

    def rnd(r):
        return lines(1000, *[r.randint(2, 10**18) for _ in range(1000)])
    C.append(Case("stress_random", "stress", 300, rnd))

    def small_bases(r):
        vals = []
        while len(vals) < 1000:
            b = r.randint(2, 1000)
            L = 1
            while b ** L <= 10**18 // b:
                L += 1
            digs = [1] + [r.randint(0, 1) for _ in range(r.randint(1, L))]
            v = from_digits(digs, b)
            if 2 <= v <= 10**18:
                vals.append(v)
        return lines(1000, *vals)
    C.append(Case("stress_smallbases", "stress", 301, small_bases))
    C.append(Case("stress_binary", "stress", 302, lambda r: lines(1000, *[r.randint(2**58, 10**18) | 1 for _ in range(1000)])))
    return v13, C


# --------------------------------------------------------------------------- 14 CF1188B
def v14(text):
    r = Reader(text)
    n, p, k = r.row(3)
    assert 2 <= n <= 300000 and 2 <= p <= 10**9 and is_prime(p) and 0 <= k < p
    a = r.ints(n, 0, p - 1)
    assert len(set(a)) == n, "values must be distinct"
    r.end()


@task("14_CF1188B")
def t14():
    C = []

    def tiny(r):
        p = r.choice([2, 3, 5, 7, 11, 13, 101, 997, 1009, 999999937])
        n = r.randint(2, min(p, 120))
        a = r.sample(range(p), n) if p < 10**6 else list({r.randrange(p) for _ in range(n)})
        while len(a) < 2:
            a.append(r.randrange(p))
            a = list(set(a))
        return lines([len(a), p, r.randrange(p)], a)
    for i in range(10):
        C.append(Case(f"tiny{i}", "tiny", 100 + i, tiny))
    C.append(Case("tiny_p2", "tiny", 120, lambda r: lines([2, 2, 0], [0, 1])))
    C.append(Case("tiny_p2b", "tiny", 121, lambda r: lines([2, 2, 1], [1, 0])))

    def full_residues(r, p, k=None):
        a = list(range(p))
        r.shuffle(a)
        return lines([p, p, r.randrange(p) if k is None else k], a)
    big_p = prev_prime(300000)
    C.append(Case("edge_all_residues", "edge", 200, lambda r: full_residues(r, big_p)))
    C.append(Case("edge_all_residues_k0", "edge", 201, lambda r: full_residues(r, big_p, 0)))
    C.append(Case("edge_small_p_full", "edge", 202, lambda r: full_residues(r, 1009)))

    def big(r, p, n=300000, k=None):
        a = set()
        while len(a) < n:
            a.add(r.randrange(p))
        a = list(a)
        r.shuffle(a)
        return lines([n, p, r.randrange(p) if k is None else k], a)
    C.append(Case("edge_maxp_k0", "edge", 203, lambda r: big(r, 999999937, k=0)))
    C.append(Case("edge_p_just_above_n", "edge", 204, lambda r: big(r, next_prime(300001), n=300000)))
    C.append(Case("edge_n2_big", "edge", 205, lambda r: lines([2, 999999937, 999999936], [0, 999999936])))

    def collide(r):
        # Many values sharing one key: for p = 3 mod 4, use pairs (x, p - x).
        p = 999999883 if 999999883 % 4 == 3 and is_prime(999999883) else prev_prime(10**9)
        xs = set()
        while len(xs) < 150000:
            xs.add(r.randrange(1, p // 2))
        a = []
        for x in xs:
            a += [x, p - x]
        r.shuffle(a)
        return lines([len(a), p, 0], a)
    C.append(Case("edge_negation_pairs", "edge", 206, collide))
    C.append(Case("stress_maxp", "stress", 300, lambda r: big(r, 999999937)))
    C.append(Case("stress_midp", "stress", 301, lambda r: big(r, next_prime(10**6))))
    C.append(Case("stress_random_p", "stress", 302, lambda r: big(r, prev_prime(r.randint(400000, 10**9)))))
    return v14, C
