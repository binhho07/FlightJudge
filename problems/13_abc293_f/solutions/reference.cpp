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
int t;cin>>t;while(t--){
 ll n;cin>>n;int ans=0;
 for(int b=2;b<=1000;b++){
  ll x=n;while(x&&x%b<=1)x/=b;
  ans+=!x;
 }
 for(int mask=2;mask<64;mask++){
  ll l=1001,r=n;
  while(l<=r){
   ll b=(l+r)/2;__int128 x=0;
   for(int j=5;j>=0&&x<=n;j--)x=x*b+((mask>>j)&1);
   if(x==n){ans++;break;}
   if(x<n)l=b+1;else r=b-1;
  }
 }
 cout<<ans<<'\n';
}
}
