#include <bits/stdc++.h>
using namespace std;
typedef long long ll;const ll MOD=1000000007;
int main(){int n;cin>>n;vector<int>phi(n+1);iota(phi.begin(),phi.end(),0);for(int i=2;i<=n;i++)if(phi[i]==i)for(int j=i;j<=n;j+=i)phi[j]-=phi[j]/i;
 ll ans=0;for(int g=1;g<=n;g++)for(int s=2*g;s<=n-1;s+=g){ // s=a+b, gcd(a,b)=g, s/g>=2
   ll c=n-s;ll l=c/__gcd(c,(ll)g)*g%MOD;ans=(ans+l*phi[s/g])%MOD;}
 cout<<ans<<"\n";}
