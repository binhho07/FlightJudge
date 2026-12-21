import sys
sys.setrecursionlimit(10000)
a, x, m = map(int, sys.stdin.read().split())
def f(n):
    if n == 0:
        return 0, 1 % m
    if n % 2:
        s, p = f(n - 1)
        return (s + p) % m, p * a % m
    s, p = f(n // 2)
    return (s + s * p) % m, p * p % m
print(f(x)[0] % m)
