#include <bits/stdc++.h>
using namespace std;
const int B=17;
int main(){int t;scanf("%d",&t);vector<array<int,2>>tr;tr.reserve(1<<22);
 while(t--){int l,r;scanf("%d %d",&l,&r);int n=r-l+1;vector<int>a(n);for(auto&x:a)scanf("%d",&x);
  tr.assign(1,{0,0});for(int x:a){int u=0;for(int b=B-1;b>=0;b--){int c=(x>>b)&1;if(!tr[u][c]){tr[u][c]=tr.size();tr.push_back({0,0});}u=tr[u][c];}}
  auto ext=[&](int x,bool mx){int u=0,res=0;for(int b=B-1;b>=0;b--){int want=((x>>b)&1)^(mx?1:0);int c=tr[u][want]?want:want^1;res|=(c^((x>>b)&1))<<b;u=tr[u][c];}return res;};
  int ans=-1;for(int x:a){int cand=x^l;if(ext(cand,false)==l&&ext(cand,true)==r){ans=cand;break;}}
  printf("%d\n",ans);}}
