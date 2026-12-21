#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ull;typedef long long ll;
ull mulmod(ull a,ull b,ull m){return (unsigned __int128)a*b%m;}
int main(){int T;scanf("%d",&T);while(T--){ll K;scanf("%lld",&K);ll M=(K%2==0)?9*(K/2):9*K;
 if(M%2==0||M%5==0){puts("-1");continue;}
 // baby-step giant-step: smallest n>=1 with 10^n == 1 (mod M); n = i*s - j
 ll s=(ll)sqrtl((long double)M)+1;unordered_map<ull,ll>baby;baby.reserve(2*s);ull cur=1%M;
 for(ll j=0;j<s;j++){baby[cur]=j;cur=mulmod(cur,10,M);} // keeps the largest j per value; cur = 10^s
 ull gi=cur;ll best=-1;
 for(ll i=1;i<=s+1;i++){auto it=baby.find(gi);if(it!=baby.end()){best=i*s-it->second;break;}gi=mulmod(gi,cur,M);}
 printf("%lld\n",best);}}
