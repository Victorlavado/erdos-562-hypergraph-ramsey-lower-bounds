"""descend.py SRC_LOG BEST VMAX TLIM WORKERS LOG : from each near miss, take the best colouring, pass to subgroups, continue the search there."""
import sys,json,os,subprocess,hashlib,time
from multiprocessing.pool import ThreadPool
from math import comb
import fam
H=os.path.expanduser('~/e562'); T=H+'/desc'; os.makedirs(T,exist_ok=True)
src,best,vmax,tl,w,log=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
gen=lambda inp,*a: subprocess.run([H+'/gen',*a],input=inp,capture_output=True,text=True)
txt=lambda N,g: f"{N} {len(g)}\n"+"\n".join(f"{s} "+" ".join(map(str,p)) for s,p in g)
def ls(cnf,t,seed,out,init=()): 
    q=subprocess.run([H+'/ls',cnf,str(t),str(seed),out,'10','0.15','3',*init],capture_output=True,text=True); return q.stdout.split()
def start(sp):
    name,N,g=sp; b=T+'/'+hashlib.sha1(name.encode()).hexdigest()[:8]
    if gen(txt(N,g),'cnf',b+'.cnf').returncode: return None
    r=ls(b+'.cnf',40,7,b+'.m'); gen(txt(N,g),'csv',b+'.m',b+'.csv'); return sp,b,r
def subs(sp,b):
    """Subgroups <x+d, H'> with H' a (signed) subgroup of the multipliers; index 2..12."""
    name,N,g=sp; f=int(name.split('+')[1].split('|')[0]); n=N-f; mul=name.split('|')[1]; ts=g[0][0]; h=int(name.split('|h')[1]); out={}
    top=[k for gg,o,k in fam.subgroups(n) if ",".join(f"{a}{'-' if s<0 else ''}" for a,s in gg)==mul][0]
    for gg,o,k in fam.subgroups(n):
        if not k<=top: continue
        for d in [d for d in range(1,7) if n%d==0]:
            i=d*(h//o)
            if not 2<=i<=12: continue
            fx=list(range(n,N)); G=[(ts**d,[(x+d)%n for x in range(n)]+fx)]+[(s,[a*x%n for x in range(n)]+fx) for a,s in gg]
            if comb(N,3)/(n/d*o)<=vmax: out[(d,k)]=(f"{name} > d{d}|"+",".join(f"{a}{'-' if s<0 else ''}" for a,s in gg)+f"|h{o}",N,G,b)
    return list(out.values())
def job(x):
    name,N,g,b=x; c=T+'/'+hashlib.sha1(name.encode()).hexdigest()[:10]; q=gen(txt(N,g),'cnf',c+'.cnf'); rec=dict(name=name,N=N,info=q.stdout.strip(),tl=tl)
    if q.stdout.strip().endswith('OK'):
        gen(txt(N,g),'init',b+'.csv',c+'.i'); r=ls(c+'.cnf',tl,3,c+'.m',(c+'.i',)); rec.update(best=int(r[0]),flips=int(r[1]),t=float(r[2]),lens=r[3] if len(r)>3 else '')
        if rec['best']==0:
            o=f"found/{N}_"+hashlib.sha1(name.encode()).hexdigest()[:8]; open(o+'.spec','w').write(txt(N,g)); open(o+'.model','w').write(open(c+'.m').read()); gen(txt(N,g),'csv',c+'.m',o+'.csv'); rec['file']=o
        os.path.exists(c+'.cnf') and os.remove(c+'.cnf')
    return rec
S=fam.near(src,best,20,400)
with ThreadPool(w) as P, open(log,'a') as L:
    J=[]
    for r in P.imap_unordered(start,S):
        if r: print('start',r[0][0],r[2],flush=True); J+=subs(r[0],r[1])
    print(len(J),'instances',flush=True); J.sort(key=lambda x:x[1])
    for r in P.imap_unordered(job,J):
        L.write(json.dumps(r)+'\n'); L.flush()
        if r.get('best')==0: print('*** SAT',r,flush=True)
print('END')
