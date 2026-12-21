#include <bits/stdc++.h>
using namespace std;
using ll=long long;
constexpr ll P=998244353;
ll pw(ll a,ll n,ll mod=P){
 ll r=1;a%=mod;
 while(n){if(n&1)r=r*a%mod;a=a*a%mod;n>>=1;}
 return r;
}
vector<ll> F,I;
void comb(int n){
 F.resize(n+1);I.resize(n+1);F[0]=1;
 for(int i=1;i<=n;i++)F[i]=i*F[i-1]%P;
 I[n]=pw(F[n],P-2);
 for(int i=n;i;i--)I[i-1]=I[i]*i%P;
}
ll C(int n,int k){return k<0||k>n?0:F[n]*I[k]%P*I[n-k]%P;}
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
int n;cin>>n;comb(2*n);map<int,int> cnt;
for(int i=0,x;i<2*n;i++){cin>>x;cnt[x]++;}
vector<ll>d(n+1);d[0]=1;ll v=F[n];
for(auto [x,c]:cnt){
 v=v*I[c]%P;bool prime=x>=2;
 for(int j=2;j*j<=x;j++)if(x%j==0){prime=false;break;}
 if(prime)for(int i=n;i;i--)d[i]=(d[i]+c*d[i-1])%P;
}
cout<<v*d[n]%P;
}
