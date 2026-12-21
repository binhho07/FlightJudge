import sys
n = int(sys.stdin.read())
P = 998244353
f = 1
for i in range(1, 2 * n + 1):
    f = f * i % P
fn = 1
for i in range(1, n + 1):
    fn = fn * i % P
fn1 = fn * (n + 1) % P
cat = f * pow(fn, P - 2, P) % P * pow(fn1, P - 2, P) % P
print(cat * pow(2, n, P) % P * fn % P)
