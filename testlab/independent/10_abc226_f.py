import sys
from math import gcd
n, k = map(int, sys.stdin.read().split())
P = 998244353
fact = [1] * (n + 1)
for i in range(1, n + 1):
    fact[i] = fact[i - 1] * i % P
invn = [0] + [pow(i, P - 2, P) for i in range(1, n + 1)]
total = 0
# enumerate partitions as non-increasing part lists
def rec(rem, maxp, l, coef):
    global total
    if rem == 0:
        total = (total + coef * pow(l, k, P)) % P
        return
    for p in range(min(rem, maxp), 0, -1):
        # choose multiplicity m of part p (all at once) to keep the count formula simple
        mx = rem // p
        c = coef
        for m in range(1, mx + 1):
            c = c * invn[p] % P * invn[m] % P  # divide by p^m m!
            rec(rem - m * p, p - 1, l * p // gcd(l, p), c)
rec(n, n, 1, fact[n])
print(total)
