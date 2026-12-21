#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
int main(){int n;scanf("%d",&n);vector<ll>a(n);for(auto&x:a)scanf("%lld",&x);
 ll diag=0;for(ll x:a){ll y=x;while(y%2==0)y/=2;diag+=y;}
 // S[k] = sum over i<j with 2^k | (a_i+a_j) of (a_i+a_j)
 vector<ll>S(27,0);vector<pair<ll,ll>>v(n);
 for(int k=0;k<=26;k++){ll M=1LL<<k;for(int i=0;i<n;i++)v[i]={a[i]&(M-1),a[i]};sort(v.begin(),v.end());
  // group
  vector<array<ll,3>>gr; // residue, count, sum
  for(int i=0;i<n;){int j=i;ll s=0;while(j<n&&v[j].first==v[i].first){s+=v[j].second;j++;}gr.push_back({v[i].first,(ll)(j-i),s});i=j;}
  ll tot=0;int m=gr.size();
  for(int i=0;i<m;i++){ll r=gr[i][0];ll want=(M-r)&(M-1);
   if(want==r){tot+=(gr[i][1]-1)*gr[i][2];}
   else if(r<want){auto it=lower_bound(gr.begin(),gr.end(),array<ll,3>{want,LLONG_MIN,LLONG_MIN});
    if(it!=gr.end()&&(*it)[0]==want)tot+=gr[i][1]*(*it)[2]+(*it)[1]*gr[i][2];}}
  S[k]=tot;}
 ll ans=diag;for(int k=0;k<26;k++)ans+=(S[k]-S[k+1])>>k;printf("%lld\n",ans);}
