"""climb.py BASE.csv n "a,b,.." TLIM WORKERS LOG [fmax] : from a colouring of Z_n (+f fixed points) invariant under multipliers <a,b,..>,
adjoin fixed points one at a time (idea: Hashimoto, Zenodo 24624899), trying every subgroup of the multipliers, warm-started."""
import hashlib,sys,os,subprocess,json,random,time
from multiprocessing.pool import ThreadPool
from math import comb
import fam
H=os.path.expanduser('~/e562'); T=H+'/climb'; os.makedirs(T,exist_ok=True)
base,n,ms,tl,w,log=sys.argv[1],int(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; fmax=int(sys.argv[7]) if len(sys.argv)>7 else 8
gen=lambda inp,*a: subprocess.run([H+'/gen',*a],input=inp,capture_output=True,text=True).stdout.strip()
def close(g):
    S={1}; q=[1]
    for x in q:
        for a in g:
            if x*a%n not in S: S.add(x*a%n); q.append(x*a%n)
    return frozenset(S)
subs=lambda G: sorted({close(c) for r in ((),)+tuple((a,) for a in G)+tuple((a,b) for a in G for b in G) for c in [r]},key=len)
def spec(f,G):
    fx=list(range(n,n+f)); g=[(1,[(x+1)%n for x in range(n)]+fx)]+[(1,[a*x%n for x in range(n)]+fx) for a in sorted(G) if a>1]
    return f"{n+f} {len(g)}\n"+"\n".join(f"{s} "+" ".join(map(str,p)) for s,p in g)
def extend(src,N,out,seed):
    R=random.Random(seed)
    with open(out,'w') as o:
        o.write(open(src).read())
        for a in range(N):
            for b in range(a+1,N): o.write(f"{a},{b},{N},{R.randrange(2)}\n")
def job(j):
    src,f,G,seed,tl=j; N=n+f; tag=hashlib.sha1(open(src,'rb').read()).hexdigest()[:6]; t=f"{T}/{n}_{f}_{'-'.join(map(str,sorted(G)))}_{tag}_{seed}"; i=spec(f,G); extend(src,N-1,t+'.x',seed)
    info=gen(i,'cnf',t+'.cnf'); rec=dict(N=N,n=n,f=f,mult=sorted(G),seed=seed,info=info,src=src)
    if info.endswith('OK'):
        gen(i,'init',t+'.x',t+'.i'); r=subprocess.run([H+'/ls',t+'.cnf',str(tl),str(seed),t+'.m','10','0.15','3',t+'.i'],capture_output=True,text=True).stdout.split()
        rec.update(best=int(r[0]),flips=int(r[1]),t=float(r[2]))
        if rec['best']==0:
            o=f"found/{N}_{n}+{f}_m{'-'.join(map(str,sorted(G)))}_{tag}_s{seed}"; open(o+'.spec','w').write(i); open(o+'.model','w').write(open(t+'.m').read()); gen(i,'csv',t+'.m',o+'.csv'); rec['file']=o
    for e in ('.cnf','.x'): os.path.exists(t+e) and os.remove(t+e)
    return rec
S=[(base,close(ms))]; f=int(os.environ.get('F0','1'))
with ThreadPool(w) as P, open(log,'a') as L:
    seeds=int(os.environ.get('SEEDS','2')); r0=0; tries=int(os.environ.get('RETRY','3'))
    while f<=fmax:
        J=[(src,f,K,s+100*r0,tl*2**r0) for s in range(1,seeds+1) for src,G in S[:3] for K in subs(G)][:int(os.environ.get('MAXJ','12'))]
        W=[]; print('level',n+f,'round',r0,len(J),'jobs',tl*2**r0,'s',flush=True)
        for r in P.imap_unordered(job,J):
            L.write(json.dumps(r)+'\n'); L.flush(); print(r['N'],'h',len(r['mult']),r['mult'],'V',r['info'].split()[0],'best',r.get('best'),r.get('t'),flush=True)
            if r.get('best')==0: W.append((r['file']+'.csv',frozenset(r['mult']))); print('*** SAT',r['N'],r['file'],flush=True)
        if W: S=W; f+=1; r0=0
        else:
            r0+=1
            if r0>=tries: break
print('END')
