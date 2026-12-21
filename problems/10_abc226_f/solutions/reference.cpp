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
int n,k;cin>>n>>k;ll ans=0;
function<void(int,int,ll,ll)> go=[&](int rem,int start,ll order,ll weight){
 if(!rem){ans=(ans+weight*pw(order,k))%P;return;}
 for(int d=start;d<=rem;d++){
  ll w=weight;
  for(int c=1;c*d<=rem;c++){
   w=w*pw(c*d,P-2)%P;
   go(rem-c*d,d+1,lcm(order,(ll)d),w);
  }
 }
};
ll f=1;for(int i=1;i<=n;i++)f=f*i%P;
go(n,1,1,f);cout<<ans;
}
