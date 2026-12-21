"""Independent slow oracles for tiny inputs only. Python 3.9+."""
import math as m,itertools as it,sys
from collections import Counter
P=998244353
def oracle(i,s):
    itn=iter(map(int,s.split()))
    def get():return next(itn)
    def arr(n):return [get() for _ in range(n)]
    def case():
        n=get()
        if i==1:
            a=arr(n)
            return sum(min(set(range(n+1))-set(b))>sorted(b)[(len(b)-1)//2] for l in range(n) for r in range(l+1,n+1) for b in [a[l:r]])
        if i==2:
            r=get();a=arr(r-n+1)
            return next(x for x in range(131072) if sorted(v^x for v in a)==list(range(n,r+1)))
        if i==3:
            r=get()
            return sum(1<m.gcd(x,y)<min(x,y) for x in range(n,r+1) for y in range(n,r+1))
        if i==4:
            k=get();ans=0
            for p in it.permutations(range(n)):
                q=p;t=1
                while q!=tuple(range(n)):
                    q=tuple(p[j] for j in q);t+=1
                ans+=pow(t,k,P)
            return ans%P
        if i==5:
            d=Counter({(0,0,0):1})
            for _ in range(n):
                e=Counter()
                for p,v in d.items():
                    for j in range(3):
                        for z in (-1,1):
                            q=list(p);q[j]+=z;e[tuple(q)]+=v
                d=e
            return d[tuple(arr(3))]%P
        if i==6:
            w,k=arr(2);total=0
            for a in it.combinations(it.product(range(n),range(w)),k):
                total+=m.prod(max(z)-min(z)+1 for z in zip(*a))
            return total*pow(m.comb(n*w,k),-1,P)%P
        if i==7:
            x,mod=arr(2)
            return sum(pow(n,j,mod) for j in range(x))%mod
        if i==8:
            scores=Counter()
            for a in it.permutations(range(1,2*n+1)):
                best=0
                for left in it.combinations(range(2*n),n):
                    right=sorted(set(range(2*n))-set(left))
                    best=max(best,sum(a[x]*a[y] for x,y in zip(left,right)))
                scores[best]+=1
            return scores[max(scores)]
        if i==9:
            a=arr(2*n);res=set()
            for b in it.permutations(a):
                if all(x>=2 and all(x%d for d in range(2,x)) for x in b[:n]) and len(set(b[:n]))==n:
                    res.add(tuple(sorted(zip(b[:n],b[n:]))))
            return len(res)%P
        if i==10:
            k=get();a=arr(n)
            if len(set(a))==1:return 0
            # Enumerate target values and feasible split trees for each source.
            from functools import lru_cache
            best=10**9
            for target in range(1,max(a+[k])+1):
                @lru_cache(None)
                def cost(x):
                    if x==target:return 0
                    if not (x>target>k or x<target<k):return 10**9
                    return min([10**9]+[1+cost(y)+cost(x+k-y) for y in range(1,x+k)
                            if abs(y-k)<abs(x-k) and abs(x+k-y-k)<abs(x-k)])
                best=min(best,sum(map(cost,a)))
            return best if best<10**9 else -1
        if i==11:
            a=arr(n)
            return sum(m.gcd(*b)==1 for j in range(1,n+1) for b in it.combinations(a,j))%1000000007
        if i==12:return sum(m.lcm(n-x-y,m.gcd(x,y)) for x in range(1,n) for y in range(1,n-x))%1000000007
        if i==13:
            w=get();return len({x**y for x in range(1,n+1) for y in range(1,w+1)})
        if i==14:
            p,k=arr(2);return sum((x+y)*(x*x+y*y)%p==k for x,y in it.combinations(arr(n),2))
        if i==15:
            for a in it.permutations(range(1,n+1)):
                if len({m.prod(a[:j])%n for j in range(1,n+1)})==n:return 'YES\n'+'\n'.join(map(str,a))
            return 'NO'
        if i==16:
            a=arr(n);return sum(z//(z&-z) for x,y in it.combinations_with_replacement(a,2) for z in [x+y])
        if i==17:
            k=get();return sum(m.prod(map(int,str(x)))<=k for x in range(1,n+1))
        if i==18:
            ans=0
            for b in range(2,n+1):
                x=n
                while x and x%b<2:x//=b
                ans+=x==0
            return ans
        if i==19:
            x=m.comb(n,get());return sum(1+(j*j!=x) for j in range(1,m.isqrt(x)+1) if x%j==0)%P
        if i==20:
            r=0
            for j in range(1,n+1):
                r=(r*10+2)%n
                if not r:return j
            return -1
        if i==21:
            v=1;out=[]
            for x in arr(n):
                v=m.lcm(v,int('1'*x));out.append(str(v%P))
            return '\n'.join(out)
    t=get() if i in (1,2,10,18,20) else 1
    return '\n'.join(str(case()) for _ in range(t))
if __name__=='__main__':print(oracle(int(sys.argv[1]),sys.stdin.read()))
