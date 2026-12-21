#include <bits/stdc++.h>
using namespace std;
int main(){int t;scanf("%d",&t);while(t--){int n;scanf("%d",&n);vector<int>pos(n);for(int i=0;i<n;i++){int v;scanf("%d",&v);pos[v]=i;}
 vector<int>lo(n),hi(n);lo[0]=hi[0]=pos[0];for(int v=1;v<n;v++){lo[v]=min(lo[v-1],pos[v]);hi[v]=max(hi[v-1],pos[v]);}
 long long ans=0;for(int len=1;len<=n;len++){int k=(len-1)/2;int L=lo[k],R=hi[k];long long a=max(0,R-len+1),b=min(L,n-len);if(b>=a)ans+=b-a+1;}
 printf("%lld\n",ans);}}
