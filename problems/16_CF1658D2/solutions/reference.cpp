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
 int l,r;cin>>l>>r;vector<int>a(r-l+1);
 vector<array<int,2>>tr(1);
 for(int &x:a){
  cin>>x;int v=0;
  for(int i=16;i>=0;i--){
   int b=x>>i&1;
   if(!tr[v][b]){tr[v][b]=tr.size();tr.push_back({});}
   v=tr[v][b];
  }
 }
 auto low=[&](int x){
  int v=0,res=0;
  for(int i=16;i>=0;i--){
   int b=x>>i&1;
   if(!tr[v][b]){b^=1;res|=1<<i;}
   v=tr[v][b];
  }
  return res;
 };
 for(int y:a){int x=y^l;if(low(x)==l&&131071-low(131071^x)==r){cout<<x<<'\n';break;}}
}
}
