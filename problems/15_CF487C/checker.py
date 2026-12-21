import sys
from pathlib import Path
def check(inp,out):
    data=iter(map(int,inp.split()))
    tokens=iter(out.split())
    if 15==2:
        for _ in range(next(data)):
            l,r=next(data),next(data)
            x=int(next(tokens))
            if not 0<=x<131072 or any(not l<= (next(data)^x) <=r for _ in range(r-l+1)):
                return False
    else:
        n=next(data)
        possible=n==4 or all(n%d for d in range(2,int(n**0.5)+1))
        if next(tokens)!=('YES' if possible else 'NO'):
            return False
        if possible:
            a=[int(next(tokens)) for _ in range(n)]
            if sorted(a)!=list(range(1,n+1)): return False
            seen=set()
            v=1
            for x in a:
                v=v*x%n
                seen.add(v)
            if len(seen)!=n: return False
    return next(tokens,None) is None
if __name__=='__main__':
    try:
        ok=check(Path(sys.argv[1]).read_text(),Path(sys.argv[2]).read_text())
    except (ValueError,StopIteration,RuntimeError):
        ok=False
    sys.exit(0 if ok else 1)
