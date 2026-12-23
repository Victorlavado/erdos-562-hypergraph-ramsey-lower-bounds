// Weighted local search (PAWS style) for signed not-all-equal constraints read from gen's DIMACS.
// ls CNF TLIM SEED OUTMODEL -> prints best violated count, flips; exit 10 if solved
#include <bits/stdc++.h>
using namespace std;
int main(int c,char**a){
  ifstream f(a[1]); string s; long m; int V; f>>s>>s>>V>>m; vector<vector<int>> C; int x; f>>x>>x; vector<int> q; bool odd=true;
  while(f>>x){ if(x)q.push_back(x); else { if(odd)C.push_back(q); odd=!odd; q.clear(); } }
  double tl=atof(a[2]); mt19937_64 R(atoi(a[3])*7919+13); int M=C.size(); int maxinc=c>5?atoi(a[5]):30; double flat=c>6?atof(a[6]):0.15; int ten=c>7?atoi(a[7]):3;
  vector<int> st(M+1,0),L(M); for(int i=0;i<M;i++){L[i]=C[i].size(); st[i+1]=st[i]+L[i];} vector<int> lit(st[M]); for(int i=0;i<M;i++) copy(C[i].begin(),C[i].end(),lit.begin()+st[i]);
  vector<vector<int>> occ(V+1); for(int i=0;i<M;i++) for(int l:C[i]) occ[abs(l)].push_back(l>0?i+1:-(i+1));
  vector<char> val(V+1); vector<int> T(M),pos(M,-1),viol; vector<int> w(M); vector<long> d(V+1); vector<long> last(V+1); vector<int> wl; // clauses w>1
  auto contrib=[&](int i,int sg){ int t=T[i],l=L[i],W=w[i]*sg; if(t==0||t==l){ for(int k=st[i];k<st[i+1];k++) d[abs(lit[k])]-=W; if(l==1)abort(); return; }
    if(t==1||t==l-1) for(int k=st[i];k<st[i+1];k++){ bool tr=(lit[k]>0)==(bool)val[abs(lit[k])]; if((tr&&t==1)||(!tr&&t==l-1)) d[abs(lit[k])]+=W; } };
  auto addv=[&](int i){pos[i]=viol.size();viol.push_back(i);}; auto delv=[&](int i){int b=viol.back();viol[pos[i]]=b;pos[b]=pos[i];viol.pop_back();pos[i]=-1;};
  auto t0=chrono::steady_clock::now(); auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  size_t best=1e9; long flips=0,it=0; vector<char> bv; string bl; vector<char> init; if(c>8){ ifstream g(a[8]); string t; init.assign(V+1,0); while(g>>t) if(t!="v"){int y=stoi(t); if(y) init[abs(y)]=y>0;} }
  while(el()<tl){ // restart
    for(int v=1;v<=V;v++) val[v]=init.empty()?R()&1:init[v]; fill(d.begin(),d.end(),0); fill(w.begin(),w.end(),1); fill(last.begin(),last.end(),-1000); viol.clear(); wl.clear(); fill(pos.begin(),pos.end(),-1);
    for(int i=0;i<M;i++){ T[i]=0; for(int k=st[i];k<st[i+1];k++) T[i]+=(lit[k]>0)==(bool)val[abs(lit[k])]; contrib(i,1); if(T[i]==0||T[i]==L[i]) addv(i);} int inc=0;
    for(long r=0;r<3000000;r++,it++){ if((it&1023)==0&&el()>tl) break;
      if(viol.size()<best){best=viol.size();bv=val; bl=""; if(best<=6) for(int i:viol) bl+=to_string(L[i])+",";} if(viol.empty()) goto done;
      long bd=LONG_MAX; int bx=0,nt=0; for(int v=1;v<=V;v++){ if(d[v]>bd||it-last[v]<ten) continue; if(d[v]<bd){bd=d[v];bx=v;nt=1;} else if(R()%++nt==0) bx=v; }
      if(bx&&(bd<0||(bd==0&&(R()&1023)<flat*1024))){ // flip: remove contributions only of constraints whose status is critical before or after
        for(int o:occ[bx]){ int i=abs(o)-1; bool tr=(o>0)==(bool)val[bx]; int t=T[i],u=t+(tr?-1:1),l=L[i]; if(t<=1||t>=l-1) contrib(i,-1); (void)u; }
        val[bx]^=1; for(int o:occ[bx]){ int i=abs(o)-1; bool now=(o>0)==(bool)val[bx]; int t=T[i]; T[i]+=now?1:-1; int u=T[i],l=L[i]; if(u<=1||u>=l-1) contrib(i,1); bool vb=t==0||t==l, va=u==0||u==l; if(vb&&!va)delv(i); if(va&&!vb)addv(i); }
        last[bx]=it; flips++; }
      else { for(int i:viol){ contrib(i,-1); if(w[i]==1) wl.push_back(i); w[i]++; contrib(i,1);} if(++inc>=maxinc){ inc=0; size_t k=0; for(int i:wl){ contrib(i,-1); w[i]--; contrib(i,1); if(w[i]>1) wl[k++]=i; } wl.resize(k);} }
    } }
  done: printf("%zu %ld %.1f %s\n",best,flips,el(),bl.c_str()); { FILE*o=fopen(a[4],"w"); fprintf(o,"v"); for(int v=1;v<=V;v++) fprintf(o," %d",bv[v]?v:-v); fprintf(o," 0\n"); fclose(o); return best==0?10:0; } }
