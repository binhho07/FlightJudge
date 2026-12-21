"""Shared helpers for generators and validators. SPOILER-FREE but see README."""
import math
import random
from typing import Callable, List, Optional


class Case:
    """One generated test. `gen(rng)` returns the input text. Tier:
    tiny   - small enough for oracle.py; checked by oracle + reference + independent
    edge   - boundary/adversarial; reference + independent (+ oracle if `oracle=True`)
    stress - near/max constraints; reference + independent
    """

    def __init__(self, name: str, tier: str, seed: int, gen: Callable[[random.Random], str], oracle: Optional[bool] = None):
        assert tier in ("tiny", "edge", "stress")
        self.name, self.tier, self.seed, self.gen = name, tier, seed, gen
        self.oracle = tier == "tiny" if oracle is None else oracle

    def make(self) -> str:
        return self.gen(random.Random(self.seed))


def lines(*rows) -> str:
    out = []
    for r in rows:
        if isinstance(r, (list, tuple)):
            out.append(" ".join(map(str, r)))
        else:
            out.append(str(r))
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------- validation

class Reader:
    """Strict token reader for validators: integers only, exact token count, and
    tidy whitespace (no tabs, no trailing spaces, single final newline)."""

    def __init__(self, text: str):
        assert text.endswith("\n") and not text.endswith("\n\n"), "must end with exactly one newline"
        assert "\t" not in text and "\r" not in text, "tabs/CR not allowed"
        for i, ln in enumerate(text.split("\n")[:-1], 1):
            assert ln == ln.strip(), f"line {i}: leading/trailing spaces"
            assert "  " not in ln, f"line {i}: double space"
            assert ln, f"line {i}: empty line"
        self.lines = [ln.split() for ln in text.split("\n")[:-1]]
        self.line = 0

    def row(self, count: Optional[int] = None) -> List[int]:
        assert self.line < len(self.lines), "unexpected end of input"
        toks = self.lines[self.line]
        self.line += 1
        if count is not None:
            assert len(toks) == count, f"line {self.line}: expected {count} tokens, got {len(toks)}"
        vals = []
        for t in toks:
            assert t == "0" or (t.lstrip("-") == t.lstrip("-").lstrip("0") and t not in ("-", "-0")), f"bad integer {t!r}"
            vals.append(int(t))
        return vals

    def ints(self, count: int, lo: int, hi: int) -> List[int]:
        v = self.row(count)
        for x in v:
            assert lo <= x <= hi, f"line {self.line}: {x} not in [{lo},{hi}]"
        return v

    def one(self, lo: int, hi: int) -> int:
        return self.ints(1, lo, hi)[0]

    def end(self):
        assert self.line == len(self.lines), "extra lines at end of input"


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def primes_upto(n: int) -> List[int]:
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if sieve[i]]


def prev_prime(n: int) -> int:
    while not is_prime(n):
        n -= 1
    return n


def next_prime(n: int) -> int:
    while not is_prime(n):
        n += 1
    return n


def iroot(n: int, k: int) -> int:
    """floor(n ** (1/k)) exactly."""
    if n < 2:
        return n
    x = int(round(n ** (1.0 / k)))
    while x ** k > n:
        x -= 1
    while (x + 1) ** k <= n:
        x += 1
    return x


def split_total(rng: random.Random, total: int, parts: int, minimum: int = 1) -> List[int]:
    """Random composition of `total` into `parts` integers >= minimum."""
    assert parts * minimum <= total
    free = total - parts * minimum
    cuts = sorted(rng.randint(0, free) for _ in range(parts - 1))
    sizes, prev = [], 0
    for c in cuts + [free]:
        sizes.append(c - prev + minimum)
        prev = c
    return sizes


gcd = math.gcd
