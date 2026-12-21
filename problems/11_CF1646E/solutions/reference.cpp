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
int n,m;cin>>n>>m;vector<bool>seen(n+1),used(20*m+1);ll ans=1,c=0;ll f[21]={};
for(int i=1;i<=19;i++){
 for(int j=i;j<=m*i;j+=i)if(!used[j]){used[j]=true;c++;}
 f[i]=c;
}
for(int i=2;i<=n;i++)if(!seen[i]){
 int k=0;for(ll x=i;x<=n;x*=i){seen[x]=true;k++;}
 ans+=f[k];
}
cout<<ans;
}
