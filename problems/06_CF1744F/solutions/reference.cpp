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
int T;cin>>T;while(T--){
 int n;cin>>n;vector<int> p(n);
 for(int i=0,x;i<n;i++){cin>>x;p[x]=i;}
 int l=n,r=-1;ll ans=0;
 for(int d=1;d<=n;d++){
  int x=p[(d-1)/2];l=min(l,x);r=max(r,x);
  ans+=max(0,min(l,n-d)-max(0,r-d+1)+1);
 }
 cout<<ans<<'\n';
}
}
