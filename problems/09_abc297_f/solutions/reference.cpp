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
int h,w,k;cin>>h>>w>>k;comb(h*w);ll ans=0;
for(int i=1;i<=h;i++)for(int j=1;j<=w;j++){
 ll count=C(h*w,k)-C((i-1)*w,k)-C((h-i)*w,k)-C((j-1)*h,k)-C((w-j)*h,k);
 for(int a:{i-1,h-i})for(int b:{j-1,w-j})count+=C(a*b,k);
 ans=(ans+count)%P;
}
cout<<(ans+P)*pw(C(h*w,k),P-2)%P;
}
