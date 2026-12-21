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
int n;cin>>n;vector<int>a(n);for(int&x:a)cin>>x;
ll ans=0,prev=0;
for(int m=1<<24;m;m>>=1){
 unordered_map<int,pair<int,ll>> mp;mp.reserve(n*2);ll s=0;
 for(int x:a){
  auto &v=mp[x&(m-1)];v.first++;v.second+=x;
  auto it=mp.find((-x)&(m-1));
  if(it!=mp.end())s+=it->second.second+(ll)x*it->second.first;
 }
 ans+=(s-prev)/m;prev=s;
}
cout<<ans;
}
