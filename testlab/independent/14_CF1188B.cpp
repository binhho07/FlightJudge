#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
int main(){int n;ll p,k;scanf("%d %lld %lld",&n,&p,&k);vector<ll>key(n);for(int i=0;i<n;i++){ll a;scanf("%lld",&a);ll a2=a*a%p;ll a4=a2*a2%p;key[i]=((a4-k*a%p)%p+p)%p;}
 sort(key.begin(),key.end());ll ans=0;for(int i=0;i<n;){int j=i;while(j<n&&key[j]==key[i])j++;ll c=j-i;ans+=c*(c-1)/2;i=j;}printf("%lld\n",ans);}
