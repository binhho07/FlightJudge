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
int n;cin>>n;const int M=200000;
vector<ll> v(M+1);vector<vector<int>> divs(M+1);
for(int i=1;i<=M;i++)v[i]=(10*v[i-1]+1)%P;
for(int i=1;i<=M;i++){
 ll inv=pw(v[i],P-2);
 for(int j=i;j<=M;j+=i){
  divs[j].push_back(i);
  if(j!=i)v[j]=v[j]*inv%P;
 }
}
ll ans=1;vector<bool>done(M+1);
while(n--){
 int x;cin>>x;if(!done[x])for(int d:divs[x])if(!done[d]){done[d]=true;ans=ans*v[d]%P;}
 cout<<ans<<'\n';
}

}
