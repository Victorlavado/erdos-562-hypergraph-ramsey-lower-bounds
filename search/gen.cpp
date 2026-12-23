// Orbit CNF for 2-colourings of triples of N points with no monochromatic 5-set,
// invariant (sign +1) or colour-reversing (sign -1) under given permutations.
// stdin: N k, then k lines: sign p(0)..p(N-1).
// gen cnf OUT      -> writes DIMACS, prints "V nae hist | status"
// gen csv MODEL OUT -> expands a model (solver "v" lines) to a,b,c,colour
#include <bits/stdc++.h>
using namespace std;
int N; static int id[256][256][256]; // signed var +-v
int main(int c,char**a){
  int k; if(scanf("%d %d",&N,&k)!=2) return 2;
  vector<vector<int>> p(k,vector<int>(N)); vector<int> s(k);
  for(int i=0;i<k;i++){ if(scanf("%d",&s[i])!=1) return 2; vector<char> seen(N,0);
    for(int&x:p[i]){ if(scanf("%d",&x)!=1||x<0||x>=N||seen[x]) {fprintf(stderr,"bad perm\n");return 2;} seen[x]=1; } }
  int V=0; bool conflict=false; vector<int> osz;
  for(int x=0;x<N;x++)for(int y=x+1;y<N;y++)for(int z=y+1;z<N;z++) if(!id[x][y][z]){
    ++V; vector<array<int,3>> q{{x,y,z}}; id[x][y][z]=V;
    for(size_t h=0;h<q.size();h++){ auto t=q[h]; int v=id[t[0]][t[1]][t[2]];
      for(int i=0;i<k;i++){ array<int,3> u{p[i][t[0]],p[i][t[1]],p[i][t[2]]}; sort(u.begin(),u.end());
        int w=v*s[i]; int&r=id[u[0]][u[1]][u[2]]; if(!r){r=w;q.push_back(u);} else if(r!=w) conflict=true; } }
    osz.push_back(q.size()); }
  if(string(a[1])=="csv"){ vector<int> val(V+1,0); ifstream f(a[2]); string L; while(getline(f,L)) if(L.size()&&L[0]=='v'){ stringstream ss(L.substr(1)); int x; while(ss>>x) if(x) val[abs(x)]=x>0?1:-1; }
    ofstream o(a[3]); for(int x=0;x<N;x++)for(int y=x+1;y<N;y++)for(int z=y+1;z<N;z++){int v=id[x][y][z]; int b=val[abs(v)]*(v>0?1:-1); o<<x<<','<<y<<','<<z<<','<<(b>0)<<'\n';} return 0; }
  // gen init COLOURING.csv OUT : assignment for this group's variables, by majority over each orbit
  if(string(a[1])=="init"){ vector<int> b(V+1,0); ifstream f(a[2]); string L; while(getline(f,L)){ int x,y,z,q; if(sscanf(L.c_str(),"%d,%d,%d,%d",&x,&y,&z,&q)!=4) return 3; int v=id[x][y][z]; b[abs(v)]+=(q?1:-1)*(v>0?1:-1); } ofstream o(a[3]); o<<"v"; for(int v=1;v<=V;v++) o<<' '<<(b[v]>=0?v:-v); o<<" 0\n"; return 0; }
  if(conflict){ printf("%d 0 - | CONFLICT\n",V); return 0; }
  // Every 5-set is equivalent to one containing the representative pair of some pair orbit; pairs of orbits already treated are skipped.
  static int po[256][256]; vector<pair<int,int>> prep; int np=0;
  for(int x=0;x<N;x++)for(int y=x+1;y<N;y++) if(!po[x][y]){ ++np; prep.push_back({x,y}); po[x][y]=po[y][x]=np; vector<pair<int,int>> q{{x,y}}; for(size_t h=0;h<q.size();h++) for(int j=0;j<k;j++){ int u=p[j][q[h].first],v=p[j][q[h].second]; if(!po[u][v]){po[u][v]=po[v][u]=np;q.push_back({u,v});} } }
  auto T=[&](int x,int y,int z){ if(x>y)swap(x,y); if(y>z)swap(y,z); if(x>y)swap(x,y); return id[x][y][z]; };
  typedef array<short,10> C; vector<C> S; bool triv=false; size_t lim=4000000;
  auto shrink=[&]{ sort(S.begin(),S.end()); S.erase(unique(S.begin(),S.end()),S.end()); };
  for(int e=1;e<=np&&!triv;e++){ int r=prep[e-1].first,q0=prep[e-1].second; vector<int> P; for(int i=0;i<N;i++) if(i!=r&&i!=q0&&po[i][r]>=e&&po[i][q0]>=e) P.push_back(i); int m=P.size();
    for(int j=0;j<m&&!triv;j++){ int t1=T(r,q0,P[j]); for(int l=j+1;l<m&&!triv;l++){ if(po[P[j]][P[l]]<e) continue; int t2=T(r,q0,P[l]),t3=T(r,P[j],P[l]),t4=T(q0,P[j],P[l]); if(t2==-t1||t3==-t1||t4==-t1||t3==-t2||t4==-t2||t4==-t3) continue;
      for(int n=l+1;n<m;n++){ if(po[P[j]][P[n]]<e||po[P[l]][P[n]]<e) continue; int L[10]={t1,t2,t3,t4,T(r,q0,P[n]),T(r,P[j],P[n]),T(r,P[l],P[n]),T(q0,P[j],P[n]),T(q0,P[l],P[n]),id[P[j]][P[l]][P[n]]};
        for(int x=1;x<10;x++){int v=L[x],y=x-1; while(y>=0&&abs(L[y])>abs(v)){L[y+1]=L[y];y--;} L[y+1]=v;}
        C q; q.fill(0); int z=0; bool ok=false; for(int x=0;x<10;x++){ if(x&&L[x]==L[x-1])continue; if(x&&L[x]==-L[x-1]){ok=true;break;} q[z++]=L[x]; }
        if(ok)continue; if(q[0]<0) for(int x=0;x<z;x++) q[x]=-q[x];
        if(z==1){triv=true;break;} S.push_back(q); } if(S.size()>lim){shrink(); lim=max<size_t>(4000000,2*S.size());} } } }
  if(triv){ printf("%d 0 - | TRIVIAL_UNSAT\n",V); return 0; }
  shrink(); map<int,int> hist; auto len=[](const C&q){int z=0;while(z<10&&q[z])z++;return z;};
  stable_sort(S.begin(),S.end(),[&](const C&x,const C&y){return len(x)<len(y);}); int M=S.size(); vector<char> gone(M,0); vector<vector<int>> occ(V+1); for(int i=0;i<M;i++) for(int x:S[i]) if(x) occ[abs(x)].push_back(i);
  int maxs=M<200000?8:7; // drop sets containing (up to global sign) a shorter one
  for(int i=0;i<M;i++){ int z=len(S[i]); if(z>maxs)break; if(gone[i])continue; int bv=abs(S[i][0]); for(int x=0;x<z;x++) if(occ[abs(S[i][x])].size()<occ[bv].size()) bv=abs(S[i][x]);
    for(int j:occ[bv]){ if(j<=i||gone[j]||len(S[j])<=z)continue; int g=0,x=0,y=0; for(;x<z&&y<10&&S[j][y];y++) if(abs(S[j][y])==abs(S[i][x])){ int h=S[j][y]==S[i][x]?1:-1; if(g&&h!=g)break; g=h; x++; } if(x==z) gone[j]=1; } }
  vector<C> keep; for(int i=0;i<M;i++) if(!gone[i]){keep.push_back(S[i]);hist[len(S[i])]++;}
  FILE*o=fopen(a[2],"w"); fprintf(o,"p cnf %d %zu\n1 0\n",V,2*keep.size()+1); // colour swap: fix variable 1
  for(auto&q:keep) for(int g=1;g>=-1;g-=2){ for(int x=0;x<10&&q[x];x++) fprintf(o,"%d ",g*q[x]); fprintf(o,"0\n"); } fclose(o);
  printf("%d %zu ",V,keep.size()); for(auto&h:hist) printf("%d:%d,",h.first,h.second); printf(" | OK\n"); }
