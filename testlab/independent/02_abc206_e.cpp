#include <bits/stdc++.h>
using namespace std;
int main(){long long L,R;cin>>L>>R;vector<long long> cnt(R+2,0);long long ans=0;
for(long long g=R;g>=2;g--){long long m=R/g-(L-1)/g;long long c=m*m;for(long long k=2*g;k<=R;k+=g)c-=cnt[k];cnt[g]=c;
 long long bad=(g>=L)?(2*m-1):0; ans+=c-bad;}
cout<<ans<<"\n";}
