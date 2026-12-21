import sys
n = int(sys.stdin.read())
def prime(x):
    if x < 2: return False
    i = 2
    while i * i <= x:
        if x % i == 0: return False
        i += 1
    return True
if n == 1:
    print("YES\n1")
elif n == 4:
    print("YES\n1\n3\n2\n4")
elif not prime(n):
    print("NO")
else:
    out = ["YES", "1"]
    for i in range(2, n):
        out.append(str(i * pow(i - 1, n - 2, n) % n))
    out.append(str(n))
    print("\n".join(out))
