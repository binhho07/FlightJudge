#include <bits/stdc++.h>
using namespace std;
int main(){long long n,m;cin>>n>>m;int T=1;while((1LL<<(T+1))<=n)T++; // max exponent for base 2
 vector<long long>cnt(T+2,0);vector<char>seen((size_t)(T+1)*m+1,0);long long c=0;
 for(int t=1;t<=T;t++){for(long long j=1;j<=m;j++){long long v=t*j;if(!seen[v]){seen[v]=1;c++;}}cnt[t]=c;}
 vector<char>pp(n+1,0);long long ans=1;
 for(long long b=2;b<=n;b++){if(pp[b])continue;int t=0;long long x=1;while(x<=n/b){x*=b;t++;if(x<=n)pp[x]=1;} // marks b^2.. as perfect powers
  // recount t properly: largest t with b^t<=n
  long long y=b;int tt=1;while(y<=n/b){y*=b;tt++;} ans+=cnt[tt];}
 cout<<ans<<"\n";}
