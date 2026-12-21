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
string n;ll k;cin>>n>>k;
map<ll,ll>d;ll prod=1;
for(int i=0;i<(int)n.size();i++){
 map<ll,ll>e;int b=n[i]-'0';
 for(auto [p,c]:d)for(int j=0;j<10;j++)e[min(k+1,p*j)]+=c;
 if(i)for(int j=1;j<10;j++)e[j]++;
 for(int j=!i;j<b;j++)e[min(k+1,prod*j)]++;
 prod=min(k+1,prod*b);d.swap(e);
}
ll ans=prod<=k;for(auto [p,c]:d)if(p<=k)ans+=c;
cout<<ans;
}
