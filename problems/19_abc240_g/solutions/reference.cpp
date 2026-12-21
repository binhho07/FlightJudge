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
int n,x,y,z;cin>>n>>x>>y>>z;z=abs(z);
comb(n);ll ans=0;
for(int i=z;i<=n;i+=2){
 int m=n-i;
 if((m+x+y)%2)continue;
 ll v=C(n,i)*C(i,(i+z)/2)%P;
 ans=(ans+v*C(m,(m+x+y)/2)%P*C(m,(m+x-y)/2))%P;
}
cout<<ans;
}
