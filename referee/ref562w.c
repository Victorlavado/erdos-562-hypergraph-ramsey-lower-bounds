/* Wide variant of ref562.c, the referee's checker for a claimed 2-colouring of the triples of
 * {0..N-1} (N set with -DN=...) with no monochromatic K_5^(3).
 * ref562.c was written by the referee agent; this copy was made by the submitting agent and differs only in
 * method B, whose 128-bit masks are replaced by masks of ceil(N/64) words so that N > 128 works.
 *
 * Usage:
 *   ref562 check    <file.csv>             strict parse + naive full enumeration + bitset cross-check
 *   ref562 controls <file.csv> <seed>      negative controls
 *   ref562 sym      <file.csv> <file.spec> symmetry check of generators
 *   ref562 parsetest <file.csv>            just the strict parser (exit code 0 ok / 1 reject)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#ifndef N
#define N 104
#endif
static const long long C5 = (long long)N*(N-1)*(N-2)*(N-3)*(N-4)/120;
static unsigned char col[N][N][N];      /* full symmetric storage, 255 = unset */

static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }

/* ---------- strict parser ---------- */
static int parse_file(const char *path, int verbose){
    FILE *f = fopen(path,"rb");
    if(!f){ fprintf(stderr,"cannot open %s\n",path); return 0; }
    fseek(f,0,SEEK_END); long sz = ftell(f); fseek(f,0,SEEK_SET);
    char *buf = malloc(sz+1);
    if(fread(buf,1,sz,f)!=(size_t)sz){ fprintf(stderr,"read error\n"); return 0; }
    buf[sz]=0; fclose(f);
    memset(col,255,sizeof col);
    long pos=0, line=0, crlf=0, lf=0, ones=0, zeros=0;
    int last_newline=1;
    while(pos<sz){
        line++;
        int v[4];
        for(int fld=0; fld<4; fld++){
            long start=pos; long val=0;
            while(pos<sz && buf[pos]>='0' && buf[pos]<='9'){ val=val*10+(buf[pos]-'0'); pos++; if(val>100000) break; }
            if(pos==start){ fprintf(stderr,"line %ld: field %d: expected digit, got byte 0x%02x\n",line,fld,(unsigned char)buf[pos]); return 0; }
            if(pos-start>3){ fprintf(stderr,"line %ld: field %d too long\n",line,fld); return 0; }
            v[fld]=(int)val;
            if(fld<3){
                if(pos>=sz || buf[pos]!=','){ fprintf(stderr,"line %ld: expected ',' after field %d\n",line,fld); return 0; }
                pos++;
            }
        }
        /* end of line */
        if(pos<sz){
            if(buf[pos]=='\n'){ pos++; lf++; }
            else if(buf[pos]=='\r' && pos+1<sz && buf[pos+1]=='\n'){ pos+=2; crlf++; }
            else { fprintf(stderr,"line %ld: junk after colour (byte 0x%02x)\n",line,(unsigned char)buf[pos]); return 0; }
            last_newline=1;
        } else last_newline=0;
        int a=v[0],b=v[1],c=v[2],k=v[3];
        if(a<0||a>=N||b<0||b>=N||c<0||c>=N){ fprintf(stderr,"line %ld: point out of range %d,%d,%d\n",line,a,b,c); return 0; }
        if(a==b||a==c||b==c){ fprintf(stderr,"line %ld: repeated point %d,%d,%d\n",line,a,b,c); return 0; }
        if(k!=0 && k!=1){ fprintf(stderr,"line %ld: bad colour %d\n",line,k); return 0; }
        if(col[a][b][c]!=255){ fprintf(stderr,"line %ld: duplicate triple {%d,%d,%d}\n",line,a,b,c); return 0; }
        col[a][b][c]=col[a][c][b]=col[b][a][c]=col[b][c][a]=col[c][a][b]=col[c][b][a]=(unsigned char)k;
        if(k) ones++; else zeros++;
    }
    free(buf);
    long missing=0;
    for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++) if(col[a][b][c]==255){ if(missing<5) fprintf(stderr,"missing triple {%d,%d,%d}\n",a,b,c); missing++; }
    long expect = (long)N*(N-1)*(N-2)/6;
    if(missing){ fprintf(stderr,"%ld triples missing\n",missing); return 0; }
    if(line!=expect){ fprintf(stderr,"line count %ld != %ld\n",line,expect); return 0; }
    if(verbose) printf("parse OK: %ld lines (=C(%d,3)=%ld), LF=%ld CRLF=%ld, final newline=%s, colour0=%ld colour1=%ld\n",
                       line,N,expect,lf,crlf,last_newline?"yes":"no",zeros,ones);
    return 1;
}

/* ---------- method A: naive enumeration of every 5-subset ---------- */
static void naive(long long *n5, long long *m0, long long *m1, int first[2][5]){
    long long cnt=0, c0=0, c1=0;
    first[0][0]=first[1][0]=-1;
    for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++){
        int s3 = col[a][b][c];
        for(int d=c+1;d<N;d++){
            int s4 = s3 + col[a][b][d] + col[a][c][d] + col[b][c][d];
            for(int e=d+1;e<N;e++){
                int s = s4 + col[a][b][e] + col[a][c][e] + col[a][d][e] + col[b][c][e] + col[b][d][e] + col[c][d][e];
                cnt++;
                if(s==0){ if(first[0][0]<0){first[0][0]=a;first[0][1]=b;first[0][2]=c;first[0][3]=d;first[0][4]=e;} c0++; }
                else if(s==10){ if(first[1][0]<0){first[1][0]=a;first[1][1]=b;first[1][2]=c;first[1][3]=d;first[1][4]=e;} c1++; }
            }
        }
    }
    *n5=cnt; *m0=c0; *m1=c1;
}

/* ---------- method B: bitset enumeration, W = ceil(N/64) words (wide variant of the referee checker) ---------- */
#define W ((N+63)/64)
typedef struct { uint64_t w[W]; } mw;
static mw Nb[2][N][N];
static mw above[N];   /* bits strictly greater than i */
static inline void setbit(mw *m,int z){ m->w[z>>6] |= 1ULL<<(z&63); }
static void build_bits(void){
    memset(Nb,0,sizeof Nb);
    for(int x=0;x<N;x++)for(int y=0;y<N;y++){ if(x==y) continue;
        for(int z=0;z<N;z++){ if(z==x||z==y) continue; setbit(&Nb[col[x][y][z]][x][y],z); }}
    memset(above,0,sizeof above);
    for(int i=0;i<N;i++) for(int z=i+1;z<N;z++) setbit(&above[i],z);
}
static inline mw and2(mw a, mw b){ mw r; for(int i=0;i<W;i++) r.w[i]=a.w[i]&b.w[i]; return r; }
static void bitset_count(long long m[2]){
    m[0]=m[1]=0;
    for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++){
        int k=col[a][b][c];
        mw S = and2(and2(and2(Nb[k][a][b],Nb[k][a][c]),Nb[k][b][c]),above[c]);
        for(int h=0;h<W;h++){ uint64_t x=S.w[h]; while(x){
            int d = __builtin_ctzll(x) + 64*h; x&=x-1;
            mw T = and2(and2(and2(and2(S,Nb[k][a][d]),Nb[k][b][d]),Nb[k][c][d]),above[d]);
            for(int i=0;i<W;i++) m[k] += __builtin_popcountll(T.w[i]);
        }}
    }
}
static void rebuild_after_set(int a,int b,int c,int k){
    col[a][b][c]=col[a][c][b]=col[b][a][c]=col[b][c][a]=col[c][a][b]=col[c][b][a]=(unsigned char)k;
}

/* ---------- simple RNG ---------- */
static uint64_t rs=88172645463325252ULL;
static uint64_t xr(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static void rand_triple(int *a,int *b,int *c){
    do{ *a=xr()%N; *b=xr()%N; *c=xr()%N; } while(*a==*b||*a==*c||*b==*c);
}

int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage\n"); return 2; }
    if(!strcmp(argv[1],"parsetest")){ return parse_file(argv[2],1)?0:1; }
    if(!parse_file(argv[2],1)) { printf("PARSE REJECTED\n"); return 1; }
    if(!strcmp(argv[1],"check")){
        double t0=now();
        long long n5,m0,m1; int first[2][5];
        naive(&n5,&m0,&m1,first);
        double t1=now();
        printf("[naive]  5-subsets checked = %lld (C(%d,5)=%lld), mono colour0 = %lld, mono colour1 = %lld, time %.2fs\n",n5,N,C5,m0,m1,t1-t0);
        for(int k=0;k<2;k++) if(first[k][0]>=0) printf("  first mono colour %d: {%d,%d,%d,%d,%d}\n",k,first[k][0],first[k][1],first[k][2],first[k][3],first[k][4]);
        build_bits();
        long long mb[2]; bitset_count(mb);
        double t2=now();
        printf("[bitset] mono colour0 = %lld, mono colour1 = %lld, time %.2fs\n",mb[0],mb[1],t2-t1);
        int ok = (n5==C5 && m0==0 && m1==0 && mb[0]==0 && mb[1]==0);
        int agree = (m0==mb[0] && m1==mb[1]);
        printf("methods agree: %s\nVERDICT: %s\n", agree?"yes":"NO", ok?"OK (no monochromatic 5-set)":"FALLO");
        return ok?0:1;
    }
    if(!strcmp(argv[1],"controls")){
        rs ^= strtoull(argv[3],0,10)*0x9E3779B97F4A7C15ULL; for(int i=0;i<10;i++) xr();
        static unsigned char orig[N][N][N]; memcpy(orig,col,sizeof col);
        /* (a) random flips */
        int ms[] = {1,2,5,10,50,200};
        for(int mi=0; mi<6; mi++){
            int m=ms[mi]; int trials = (m<=5)?2000:300; int hit=0; long long tot=0;
            for(int t=0;t<trials;t++){
                memcpy(col,orig,sizeof col);
                for(int j=0;j<m;j++){ int a,b,c; rand_triple(&a,&b,&c); rebuild_after_set(a,b,c,1-col[a][b][c]); }
                build_bits(); long long mb[2]; bitset_count(mb);
                if(mb[0]+mb[1]>0){ hit++; tot+=mb[0]+mb[1]; }
            }
            printf("(a) flip %3d random triples: %4d/%d trials produce >=1 mono 5-set (bitset), avg count among hits %.2f\n",
                   m,hit,trials,hit?(double)tot/hit:0.0);
        }
        /* (a') a few flip trials cross-checked with the naive method */
        for(int t=0;t<3;t++){
            memcpy(col,orig,sizeof col);
            for(int j=0;j<50;j++){ int a,b,c; rand_triple(&a,&b,&c); rebuild_after_set(a,b,c,1-col[a][b][c]); }
            long long n5,m0,m1; int first[2][5]; naive(&n5,&m0,&m1,first);
            build_bits(); long long mb[2]; bitset_count(mb);
            printf("(a') 50 flips, trial %d: naive mono0=%lld mono1=%lld | bitset mono0=%lld mono1=%lld\n",t,m0,m1,mb[0],mb[1]);
        }
        /* (b) all colour 0 */
        memset(col,0,sizeof col);
        { long long n5,m0,m1; int first[2][5]; naive(&n5,&m0,&m1,first); build_bits(); long long mb[2]; bitset_count(mb);
          printf("(b) all-zero colouring: naive n5=%lld mono0=%lld mono1=%lld | bitset mono0=%lld mono1=%lld\n",n5,m0,m1,mb[0],mb[1]); }
        /* (b2) all colour 1 */
        memset(col,1,sizeof col);
        { long long n5,m0,m1; int first[2][5]; naive(&n5,&m0,&m1,first); build_bits(); long long mb[2]; bitset_count(mb);
          printf("(b2) all-one colouring: naive n5=%lld mono0=%lld mono1=%lld | bitset mono0=%lld mono1=%lld\n",n5,m0,m1,mb[0],mb[1]); }
        /* (c) planted monochromatic 5-set, both colours, several positions incl. extremes */
        int plants[][5] = {{0,1,2,3,4},{99,100,101,102,103},{0,26,52,78,103},{-1,0,0,0,0},{-1,0,0,0,0}};
        for(int p=0;p<5;p++){
            int s[5];
            if(plants[p][0]<0){ /* random */
                int used[N]={0}; for(int i=0;i<5;i++){ int x; do x=xr()%N; while(used[x]); used[x]=1; s[i]=x; }
                /* sort */ for(int i=0;i<5;i++)for(int j=i+1;j<5;j++) if(s[j]<s[i]){int t=s[i];s[i]=s[j];s[j]=t;}
            } else memcpy(s,plants[p],sizeof s);
            for(int k=0;k<2;k++){
                memcpy(col,orig,sizeof col);
                for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)for(int l=j+1;l<5;l++) rebuild_after_set(s[i],s[j],s[l],k);
                long long n5,m0,m1; int first[2][5]; naive(&n5,&m0,&m1,first); build_bits(); long long mb[2]; bitset_count(mb);
                /* confirm the planted set itself is among the detected: check directly */
                printf("(c) planted mono colour %d on {%d,%d,%d,%d,%d}: naive mono0=%lld mono1=%lld | bitset mono0=%lld mono1=%lld",
                       k,s[0],s[1],s[2],s[3],s[4],m0,m1,mb[0],mb[1]);
                if(first[k][0]>=0) printf(" | naive first: {%d,%d,%d,%d,%d}",first[k][0],first[k][1],first[k][2],first[k][3],first[k][4]);
                printf("\n");
            }
        }
        return 0;
    }
    if(!strcmp(argv[1],"sym")){
        FILE *f=fopen(argv[3],"r"); if(!f){fprintf(stderr,"no spec\n");return 2;}
        int n,k; if(fscanf(f,"%d %d",&n,&k)!=2){fprintf(stderr,"bad spec\n");return 2;}
        printf("spec: n=%d, %d generators\n",n,k);
        for(int g=0; g<k; g++){
            int flag; int p[N]; int seen[N]={0}; int okperm=1;
            if(fscanf(f,"%d",&flag)!=1){fprintf(stderr,"bad spec gen %d\n",g);return 2;}
            for(int i=0;i<n;i++){ if(fscanf(f,"%d",&p[i])!=1){fprintf(stderr,"short gen %d\n",g);return 2;} if(p[i]<0||p[i]>=N||seen[p[i]]) okperm=0; else seen[p[i]]=1; }
            long same=0, diff=0;
            for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)for(int c=b+1;c<N;c++){
                if(col[a][b][c]==col[p[a]][p[b]][p[c]]) same++; else diff++;
            }
            /* order of the permutation */
            int q[N]; for(int i=0;i<N;i++) q[i]=i; int ord=0;
            do{ int r[N]; for(int i=0;i<N;i++) r[i]=p[q[i]]; memcpy(q,r,sizeof q); ord++; int id=1; for(int i=0;i<N;i++) if(q[i]!=i){id=0;break;} if(id) break; } while(ord<100000);
            printf("gen %d: flag=%d, valid permutation=%s, order=%d, triples with colour preserved=%ld, swapped=%ld -> %s\n",
                   g,flag,okperm?"yes":"NO",ord,same,diff, diff==0?"AUTOMORPHISM (preserves colours)": same==0?"ANTI-AUTOMORPHISM (swaps colours)":"NEITHER");
        }
        return 0;
    }
    fprintf(stderr,"unknown mode\n"); return 2;
}
