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
int n;cin>>n;const int M=100000;vector<int>cnt(M+1);vector<ll>d(M+1);
for(int i=0,x;i<n;i++){cin>>x;cnt[x]++;}
for(int i=M;i;i--){
 int c=0;for(int j=i;j<=M;j+=i){c+=cnt[j];if(i!=j)d[i]-=d[j];}
 d[i]=(d[i]+pw(2,c,1000000007)-1)%1000000007;
}
cout<<(d[1]+1000000007)%1000000007;
}
