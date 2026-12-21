#include <bits/stdc++.h>
using namespace std;
typedef long long ll;const ll MOD=998244353;
ll pw(ll b,ll e){ll r=1;b%=MOD;if(b<0)b+=MOD;while(e){if(e&1)r=r*b%MOD;b=b*b%MOD;e>>=1;}return r;}
int main(){ll N,X,Y,Z;cin>>N>>X>>Y>>Z;X=llabs(X);Y=llabs(Y);Z=llabs(Z);
 if(X+Y+Z>N||(N-X-Y-Z)%2){cout<<0<<"\n";return 0;}
 vector<ll>f(N+1),fi(N+1);f[0]=1;for(ll i=1;i<=N;i++)f[i]=f[i-1]*i%MOD;fi[N]=pw(f[N],MOD-2);for(ll i=N;i>0;i--)fi[i-1]=fi[i]*i%MOD;
 auto C=[&](ll n,ll k)->ll{if(k<0||k>n||n<0)return 0;return f[n]*fi[k]%MOD*fi[n-k]%MOD;};
 // k steps along x; remaining m=N-k steps in the yz-plane (rotated: two independent 1D walks)
 ll ans=0;for(ll k=X;k<=N-Y-Z;k+=2){ll m=N-k;ll a=(k+X)/2;ll w1=C(k,a);
   if((m+Y+Z)%2)continue; ll u=(m+Y+Z)/2, v=(m+Y-Z); if(v<0||v%2)continue; v/=2; // note Y,Z>=0
   ll w2=C(m,u)*C(m,v)%MOD;ans=(ans+C(N,k)*w1%MOD*w2)%MOD;}
 cout<<ans<<"\n";}
