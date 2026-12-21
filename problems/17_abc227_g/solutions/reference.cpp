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
ll n,k;cin>>n>>k;ll l=n-k+1;vector<ll>a(k);iota(a.begin(),a.end(),l);
vector<bool>seen(1000001);ll ans=1;
for(ll p=2;p<=1000000;p++)if(!seen[p]){
 for(ll j=p*p;j<=1000000;j+=p)seen[j]=true;
 ll c=0;
 for(ll j=(l+p-1)/p*p;j<=n;j+=p)while(a[j-l]%p==0){a[j-l]/=p;c++;}
 for(ll q=k/p;q;q/=p)c-=q;
 ans=ans*(c+1)%P;
}
for(ll x:a)if(x>1)ans=ans*2%P;
cout<<ans;
}
