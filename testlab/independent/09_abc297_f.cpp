#include <bits/stdc++.h>
using namespace std;
typedef long long ll;const ll MOD=998244353;
ll pw(ll b,ll e){ll r=1;b%=MOD;while(e){if(e&1)r=r*b%MOD;b=b*b%MOD;e>>=1;}return r;}
int main(){ll H,W,K;cin>>H>>W>>K;ll N=H*W;vector<ll>f(N+1),fi(N+1);f[0]=1;for(ll i=1;i<=N;i++)f[i]=f[i-1]*i%MOD;fi[N]=pw(f[N],MOD-2);for(ll i=N;i>0;i--)fi[i-1]=fi[i]*i%MOD;
 auto C=[&](ll n)->ll{if(n<K||n<0)return 0;return f[n]*fi[K]%MOD*fi[n-K]%MOD;};
 ll tot=0;for(ll i=1;i<=H;i++)for(ll j=1;j<=W;j++){ll v=C(N);v-=C((i-1)*W)+C((H-i)*W)+C((j-1)*H)+C((W-j)*H);v+=C((i-1)*(j-1))+C((i-1)*(W-j))+C((H-i)*(j-1))+C((H-i)*(W-j));v%=MOD;if(v<0)v+=MOD;tot=(tot+v)%MOD;}
 cout<<tot*pw(C(N),MOD-2)%MOD<<"\n";}
