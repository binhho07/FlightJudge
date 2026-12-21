#include <bits/stdc++.h>
using namespace std;
// state value: product (<=K), or -1 meaning "over K but nonzero"
int main(){unsigned long long N;long long K;cin>>N>>K;string s=to_string(N);int L=s.size();
 map<long long,unsigned long long> less;long long tight=1;bool tightOver=false;
 auto mul=[&](long long v,int d)->long long{ if(d==0) return 0; if(v<0) return -1; if(v==0) return 0; __int128 p=(__int128)v*d; return p>K?-1:(long long)p;};
 for(int i=0;i<L;i++){int nd=s[i]-'0';map<long long,unsigned long long> nx;
  for(auto&[v,c]:less)for(int d=0;d<10;d++)nx[mul(v,d)]+=c;
  long long tv=tightOver?-1:tight;
  for(int d=(i==0?1:0);d<nd;d++)nx[mul(tv,d)]+=1;
  if(i>0)for(int d=1;d<10;d++)nx[mul(1,d)]+=1; // numbers starting here (shorter than N)
  long long t2=mul(tv,nd); if(t2<0)tightOver=true; else {tightOver=false;tight=t2;}
  less.swap(nx);}
 unsigned long long ans=0;for(auto&[v,c]:less)if(v>=0&&v<=K)ans+=c; if(!tightOver&&tight<=K)ans++; cout<<ans<<"\n";}
