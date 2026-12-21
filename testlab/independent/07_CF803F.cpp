#include <bits/stdc++.h>
using namespace std;
const long long MOD=1000000007;
int main(){int n;scanf("%d",&n);const int M=100000;vector<int>c(M+1,0);for(int i=0;i<n;i++){int x;scanf("%d",&x);c[x]++;}
 vector<long long>p2(n+1,1);for(int i=1;i<=n;i++)p2[i]=p2[i-1]*2%MOD;
 vector<long long>g(M+2,0);for(int d=M;d>=1;d--){long long m=0;for(int k=d;k<=M;k+=d)m+=c[k];long long v=(p2[m]-1+MOD)%MOD;for(int k=2*d;k<=M;k+=d)v=(v-g[k]+MOD)%MOD;g[d]=v;}
 printf("%lld\n",g[1]);}
