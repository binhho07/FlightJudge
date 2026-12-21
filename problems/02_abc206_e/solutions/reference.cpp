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
int l,r;cin>>l>>r;vector<ll> f(r+1);ll ans=0;
for(int d=r;d>=2;d--){
 ll c=r/d-(l-1)/d;f[d]=c*(c-1);
 for(int j=d+d;j<=r;j+=d)f[d]-=f[j];
 ans+=f[d]-(d>=l?2*(c-1):0);
}
cout<<ans;
}
