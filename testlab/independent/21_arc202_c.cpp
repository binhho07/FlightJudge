#include <bits/stdc++.h>
using namespace std;
typedef long long ll;const ll MOD=998244353;
ll pw(ll b,ll e){ll r=1;b%=MOD;if(b<0)b+=MOD;while(e){if(e&1)r=r*b%MOD;b=b*b%MOD;e>>=1;}return r;}
int main(){int n;scanf("%d",&n);vector<int>a(n);int M=1;for(auto&x:a){scanf("%d",&x);M=max(M,x);}
 vector<int>mu(M+1,1),isc(M+1,0);vector<int>pr;mu[1]=1;
 for(int i=2;i<=M;i++){if(!isc[i]){pr.push_back(i);mu[i]=-1;}for(int p:pr){if((ll)p*i>M)break;isc[p*i]=1;if(i%p==0){mu[p*i]=0;break;}mu[p*i]=-mu[i];}}
 vector<ll>t(M+1),ti(M+1);ll p10=1;for(int e=1;e<=M;e++){p10=p10*10%MOD;t[e]=(p10-1+MOD)%MOD;if(t[e]==0){fprintf(stderr,"10^%d == 1 mod P\n",e);return 2;}ti[e]=pw(t[e],MOD-2);}
 vector<ll>phi(M+1,1); // cyclotomic value Phi_d(10) mod P
 for(int e=1;e<=M;e++)for(int d=e,q=1;d<=M;d+=e,q++){if(mu[q]==1)phi[d]=phi[d]*t[e]%MOD;else if(mu[q]==-1)phi[d]=phi[d]*ti[e]%MOD;}
 vector<vector<int>>divs(M+1);vector<char>need(M+1,0);for(int x:a)need[x]=1;
 for(int d=2;d<=M;d++)for(int m=d;m<=M;m+=d)if(need[m])divs[m].push_back(d);
 vector<char>used(M+1,0);ll cur=1;string out;out.reserve(n*11);
 for(int x:a){if(need[x]==1){for(int d:divs[x])if(!used[d]){used[d]=1;cur=cur*phi[d]%MOD;}need[x]=2;}out+=to_string(cur);out+='\n';}
 fputs(out.c_str(),stdout);}
