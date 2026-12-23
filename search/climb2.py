"""climb2.py BASE.csv BASE.spec GENS f0 TLIM WORKERS LOG fmax : like climb.py for any group. BASE has N0+f0-1 points, the last f0-1 fixed;
GENS = indices of the generators of BASE.spec to keep (e.g. only the translations)."""
import sys,os,subprocess,json,random,hashlib
from multiprocessing.pool import ThreadPool
H=os.path.expanduser('~/e562'); T=H+'/climb'; os.makedirs(T,exist_ok=True)
base,spec,gi,f,tl,w,log,fmax=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7],int(sys.argv[8])
L0=open(spec).read().split('\n'); N0=int(L0[0].split()[0])-0; G=[[int(x) for x in l.split()] for l in L0[1:] if l.strip()]; G=[G[i] for i in gi]
n0=N0-(f-1) if len(sys.argv)>9 else N0; G=[g[:1+n0] for g in G]; label=os.path.basename(spec).split('.')[0]
gen=lambda inp,*a: subprocess.run([H+'/gen',*a],input=inp,capture_output=True,text=True).stdout.strip()
def job(j):
    src,f,s,tl=j; N=n0+f; tag=hashlib.sha1(open(src,'rb').read()).hexdigest()[:6]; t=f"{T}/{label}+{f}_{tag}_{s}"
    i=f"{N} {len(G)}\n"+"\n".join(" ".join(map(str,g+list(range(n0,N)))) for g in G); R=random.Random(s)
    with open(t+'.x','w') as o:
        o.write(open(src).read())
        for a in range(N-1):
            for b in range(a+1,N-1): o.write(f"{a},{b},{N-1},{R.randrange(2)}\n")
    info=gen(i,'cnf',t+'.cnf'); gen(i,'init',t+'.x',t+'.i'); p=subprocess.run([H+'/ls',t+'.cnf',str(tl),str(s),t+'.m','10','0.15','3',t+'.i'],capture_output=True,text=True); r=p.stdout.split()
    rec=dict(N=N,seed=s,info=info,src=src,best=int(r[0]) if r else None,flips=int(r[1]) if r else None,t=float(r[2]) if r else None,rc=p.returncode)
    if rec['best']==0:
        o=f"found/{N}_{label}+{f}_{tag}_s{s}"; open(o+'.spec','w').write(i); open(o+'.model','w').write(open(t+'.m').read()); gen(i,'csv',t+'.m',o+'.csv'); rec['file']=o
    for e in ('.cnf','.x'): os.path.exists(t+e) and os.remove(t+e)
    return rec
S=[base]; r0=0
with ThreadPool(w) as P, open(log,'a') as L:
    while f<=fmax and r0<int(os.environ.get('RETRY','3')):
        J=[(src,f,s+100*r0,tl*2**r0) for s in range(1,99) for src in S[:3]][:w]; W=[]; print('level',n0+f,'round',r0,len(J),'jobs',tl*2**r0,'s',flush=True)
        for r in P.imap_unordered(job,J):
            L.write(json.dumps(r)+'\n'); L.flush(); print(r['N'],'V',r['info'].split()[0],'best',r['best'],r['t'],flush=True)
            if r['best']==0: W.append(r['file']+'.csv'); print('*** SAT',r['N'],r['file'],flush=True)
        if W: S=W; f+=1; r0=0
        else: r0+=1
print('END')
