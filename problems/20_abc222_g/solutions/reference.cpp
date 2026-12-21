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
 ll k;cin>>k;ll m=k/gcd(k,2LL)*9;
 if(gcd(m,10LL)>1){cout<<-1<<'\n';continue;}
 ll phi=m,x=m;
 for(ll i=2;i*i<=x;i++)if(x%i==0){phi-=phi/i;while(x%i==0)x/=i;}
 if(x>1)phi-=phi/x;
 ll ans=phi;
 for(ll i=2;i*i<=phi;i++)if(phi%i==0){
  while(phi%i==0)phi/=i;
  while(ans%i==0&&pw(10,ans/i,m)==1)ans/=i;
 }
 if(phi>1&&pw(10,ans/phi,m)==1)ans/=phi;
 cout<<ans<<'\n';
}
}
