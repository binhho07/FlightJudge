#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ull;typedef __int128 L;
int main(){int T;scanf("%d",&T);const ull B=1000;while(T--){ull N;scanf("%llu",&N);long long cnt=0;
 for(ull b=2;b<=B&&b<=N;b++){ull x=N;bool ok=true;while(x){if(x%b>1){ok=false;break;}x/=b;}if(ok)cnt++;}
 for(int len=2;len<=7;len++)for(int mask=0;mask<(1<<(len-1));mask++){ // digits: leading 1 then bits of mask
   auto val=[&](ull b)->L{L v=1;for(int i=len-2;i>=0;i--){v=v*b+((mask>>i)&1);if(v>(L)N*2)return (L)N*2;}return v;};
   ull lo=B+1,hi=2000000000000000000ULL; if(val(lo)>(L)N)continue;
   while(lo<hi){ull mid=lo+(hi-lo+1)/2;if(val(mid)<=(L)N)lo=mid;else hi=mid-1;}
   if(val(lo)==(L)N)cnt++;}
 printf("%lld\n",cnt);}}
