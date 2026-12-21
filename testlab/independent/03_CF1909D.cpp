#include <bits/stdc++.h>
using namespace std;
int main(){int t;scanf("%d",&t);while(t--){int n;long long k;scanf("%d %lld",&n,&k);vector<long long>b(n);int pos=0,neg=0,zer=0;
 for(auto&v:b){long long a;scanf("%lld",&a);v=a-k;if(v>0)pos++;else if(v<0)neg++;else zer++;}
 if(zer==n){puts("0");continue;} if(zer||(pos&&neg)){puts("-1");continue;}
 long long g=0;for(auto v:b)g=__gcd(g,llabs(v)); long long s=0;for(auto v:b)s+=llabs(v)/g-1; printf("%lld\n",s);}}
