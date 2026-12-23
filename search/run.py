"""run.py FAMILY_EXPR TLIM WORKERS LOG : builds each CNF, solves with a time limit, appends JSON lines. Skips done."""
import sys,json,subprocess,os,time,tempfile,hashlib
from multiprocessing.pool import ThreadPool
import fam
H=os.path.expanduser('~/e562'); HERE=os.path.dirname(os.path.abspath(__file__))
expr,tl,w,log=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
specs=eval(expr,{**vars(fam)})
done={}
if os.path.exists(log):
    for l in open(log):
        r=json.loads(l); done[r['name']]=max(done.get(r['name'],0),10**9 if r['res'] not in('UNKNOWN',) else r['tl'])
specs=[s for s in specs if done.get(s[0],0)<tl]
print(len(specs),'instances',flush=True); t0=time.time()
def one(sp):
    name,N,g=sp; inp=f"{N} {len(g)}\n"+"\n".join(f"{s} "+" ".join(map(str,p)) for s,p in g)
    d=tempfile.mkdtemp(dir=H+'/tmp'); cnf=d+'/a.cnf'; t=time.time()
    r=subprocess.run([H+'/gen','cnf',cnf],input=inp,capture_output=True,text=True)
    info,st=r.stdout.strip().split(' | ') if r.returncode==0 else ('0 0 -','GENFAIL')
    rec=dict(name=name,N=N,info=info,tl=tl,gen=round(time.time()-t,1))
    if st!='OK': rec['res']=st; rec['t']=0
    else:
        t=time.time(); eng=os.environ.get('ENG','ls'); seed=os.environ.get('SEED','1')
        if eng=='ls':
            q=subprocess.run([H+'/ls',cnf,str(tl),seed,d+'/m','10','0.15','3'],capture_output=True,text=True)
            rec['best']=int(q.stdout.split()[0]) if q.stdout else None; rec['res']='SAT' if q.returncode==10 else 'UNKNOWN'
            if q.returncode==10: q.stdout=open(d+'/m').read()
        else:
            q=subprocess.run([H+'/kissat/build/kissat','-q',f'--time={tl}',f'--seed={seed}',cnf],capture_output=True,text=True)
            rec['res']={10:'SAT',20:'UNSAT'}.get(q.returncode,'UNKNOWN')
        rec['eng']=eng; rec['seed']=seed; rec['t']=round(time.time()-t,1)
        if q.returncode==10:
            b=HERE+'/found/'+f"{N}_"+hashlib.sha1(name.encode()).hexdigest()[:8]; open(b+'.model','w').write(q.stdout); open(b+'.spec','w').write(inp)
            subprocess.run([H+'/gen','csv',b+'.model',b+'.csv'],input=inp,text=True); rec['file']=b
    for x in os.listdir(d): os.remove(d+'/'+x)
    os.rmdir(d); return rec
c={}
with ThreadPool(w) as P, open(log,'a') as L:
    for r in P.imap_unordered(one,specs):
        L.write(json.dumps(r)+'\n'); L.flush(); c[r['res']]=c.get(r['res'],0)+1
        if r['res']=='SAT': print('*** SAT',r,flush=True)
print(c,round(time.time()-t0),'s')
