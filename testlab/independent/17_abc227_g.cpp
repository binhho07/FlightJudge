#include <bits/stdc++.h>
using namespace std;
typedef long long ll;const ll MOD=998244353;
int main(){ll N,K;cin>>N>>K;const ll S=1000000;vector<char>comp(S+1,0);vector<ll>pr;for(ll i=2;i<=S;i++){if(!comp[i]){pr.push_back(i);for(ll j=i*i;j<=S;j+=i)comp[j]=1;}}
 ll ans=1;
 for(ll p:pr){ // Legendre: v_p(C(N,K)) = sum floor(N/p^i)-floor(K/p^i)-floor((N-K)/p^i)
   ll e=0;ll q=p;while(true){e+=N/q-K/q-(N-K)/q;if(q>N/p)break;q*=p;}
   ans=ans*((e+1)%MOD)%MOD;}
 // primes > 10^6 dividing the numerator N-K+1..N (each appears once)
 if(K>0){ll lo=N-K+1;vector<ll>rem(K);for(ll i=0;i<K;i++)rem[i]=lo+i;
   for(ll p:pr){ll st=(lo+p-1)/p*p;for(ll x=st;x<=N;x+=p){ll&r=rem[x-lo];while(r%p==0)r/=p;}}
   ll big=0;for(ll i=0;i<K;i++)if(rem[i]>S)big++; // leftover is a prime > S
   for(ll i=0;i<big;i++)ans=ans*2%MOD;}
 cout<<ans<<"\n";}
