#include <bits/stdc++.h>
using namespace std;
const long long MOD=998244353;
long long pw(long long b,long long e){long long r=1;b%=MOD;while(e){if(e&1)r=r*b%MOD;b=b*b%MOD;e>>=1;}return r;}
int main(){int n;scanf("%d",&n);const int M=1000000;vector<char>comp(M+1,0);comp[0]=comp[1]=1;
 for(int i=2;(long long)i*i<=M;i++)if(!comp[i])for(int j=i*i;j<=M;j+=i)comp[j]=1;
 map<int,int>cnt;for(int i=0;i<2*n;i++){int x;scanf("%d",&x);cnt[x]++;}
 vector<long long>f(2*n+1,1),inv(2*n+1,1);for(int i=1;i<=2*n;i++)f[i]=f[i-1]*i%MOD;for(int i=0;i<=2*n;i++)inv[i]=pw(f[i],MOD-2);
 long long base=f[n];for(auto&[v,c]:cnt)base=base*inv[c]%MOD;
 vector<long long>dp(n+1,0);dp[0]=1;for(auto&[v,c]:cnt){if(comp[v])continue;for(int j=n;j>=1;j--)dp[j]=(dp[j]+dp[j-1]*c)%MOD;}
 printf("%lld\n",base*dp[n]%MOD);}
