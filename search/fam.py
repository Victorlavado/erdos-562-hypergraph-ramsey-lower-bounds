"""Families of signed permutation groups. Each spec: (name, N, [(sign, perm), ...])."""
from math import gcd, comb
from itertools import product

def subgroups(n):
    """All subgroups of Z_n^* with every index-2 sign character: (H, signs) as generator lists."""
    U=[a for a in range(1,n) if gcd(a,n)==1]
    def close(gens):
        """signed closure; None if some element gets both signs"""
        S={1:1}; q=[1]
        for x in q:
            for g,s in gens:
                y=x*g%n; t=S[x]*s
                if y not in S: S[y]=t; q.append(y)
                elif S[y]!=t: return None
        return S
    seen={}; level=[((1,1),)]; seen[frozenset({(1,1)})]=()
    todo=[((),{1:1})]
    for gens,S in todo:
        for g in U:
            if g in S: continue
            for s in (1,-1):
                T=close(list(gens)+[(g,s)])
                if T is None: continue
                k=frozenset(T.items())
                if k not in seen:
                    seen[k]=tuple(gens)+((g,s),); todo.append((seen[k],T))
    return [(gens,len(k),k) for k,gens in seen.items()]

def affine(n,f,vmin,vmax):
    N=n+f; out=[]
    for gens,h,_ in subgroups(n):
        for ts in ((1,-1) if n%2==0 else (1,)):
            est=comb(N,3)/(n*h)
            if not vmin<=est<=vmax: continue
            fx=list(range(n,N))
            g=[(ts,[(x+1)%n for x in range(n)]+fx)]+[(s,[a*x%n for x in range(n)]+fx) for a,s in gens]
            out.append((f"Z{n}{'-' if ts<0 else ''}+{f}|"+",".join(f"{a}{'-' if s<0 else ''}" for a,s in gens)+f"|h{h}",N,g))
    return out

import random
from itertools import permutations
def _closure(gens, limit):
    """Signed closure of (perm tuple, sign). None if inconsistent or larger than limit."""
    n=len(gens[0][0]); e=tuple(range(n)); S={e:1}; q=[e]
    for x in q:
        for g,s in gens:
            y=tuple(g[i] for i in x); t=S[x]*s
            if y not in S:
                S[y]=t; q.append(y)
                if len(S)>limit: return None
            elif S[y]!=t: return None
    return S

def _good(perm, sign):
    """A colour-reversing permutation must not fix a triple setwise (necessary condition on cycle type)."""
    if sign>0: return True
    seen=set(); cyc=[]
    for i in range(len(perm)):
        if i in seen: continue
        c=0; j=i
        while j not in seen: seen.add(j); j=perm[j]; c+=1
        cyc.append(c)
    o=cyc.count(1); return not (3 in cyc or o>=3 or (2 in cyc and o>=1))

def copies(m,k,f,vmin,vmax,tries,seed=1):
    """k copies of Z_m plus f fixed points; translations act on every copy, multipliers (a, sigma, sign) permute copies."""
    rnd=random.Random(f"{m},{k},{f},{seed}"); U=[a for a in range(1,m) if gcd(a,m)==1]; N=m*k+f; out={}
    lo=comb(N,3)/(m*vmax); hi=comb(N,3)/(m*vmin); fx=list(range(m*k,N)); base=2*m  # stabiliser of translations
    for _ in range(tries):
        r=rnd.choice((1,2,2,3)); G=[]
        for _ in range(r):
            a=rnd.choice(U); sg=list(range(k)); rnd.shuffle(sg); s=rnd.choice((1,1,-1)); G.append((a,tuple(sg),s))
        S={(1,tuple(range(k))):1}; q=list(S); ok=True
        for (x,t) in q:
            for a,sg,s in G:
                y=(x*a%m,tuple(sg[i] for i in t)); z=S[(x,t)]*s
                if y not in S:
                    S[y]=z; q.append(y)
                elif S[y]!=z: ok=False; break
            if not ok or len(S)>hi: ok=False; break
        if not ok or len(S)<lo: continue
        key=frozenset(S.items())
        if key in out: continue
        g=[(1,[(x+1)%m+m*i for i in range(k) for x in range(m)]+fx)]
        g+=[(s,[a*x%m+m*sg[i] for i in range(k) for x in range(m)]+fx) for a,sg,s in G]
        if not all(_good(p,s) for s,p in g): continue
        out[key]=(f"{k}xZ{m}+{f}|"+",".join(f"{a}/{''.join(map(str,sg))}{'-' if s<0 else ''}" for a,sg,s in G)+f"|h{len(S)}",N,g)
    return list(out.values())

def abelian(mods,f,vmin,vmax,tries,seed=1):
    """Translations of Z_m1 x Z_m2 x ... plus random automorphisms (signed) and f fixed points."""
    rnd=random.Random(f"{mods},{f},{seed}"); r=len(mods); n=1
    for m in mods: n*=m
    N=n+f; el=list(product(*map(range,mods))); ix={e:i for i,e in enumerate(el)}; fx=list(range(n,N)); out={}
    lo=comb(N,3)/(n*vmax); hi=comb(N,3)/(n*vmin)
    def aut():
        while True:
            M=[[rnd.randrange(mods[j])//1*(mods[j]//gcd(mods[i],mods[j]))%mods[j] if i!=j else rnd.randrange(mods[j]) for j in range(r)] for i in range(r)]
            p=[ix[tuple(sum(e[i]*M[i][j] for i in range(r))%mods[j] for j in range(r))] for e in el]
            if len(set(p))==n: return p
    for _ in range(tries):
        G=[(tuple(aut()),rnd.choice((1,1,-1))) for _ in range(rnd.choice((1,2)))]
        S=_closure(G,hi)
        if S is None or len(S)<lo: continue
        key=frozenset(S.items())
        if key in out: continue
        g=[(1,[ix[tuple((e[j]+(i==j))%mods[j] for j in range(r))] for e in el]+fx) for i in range(r)]+[(s,list(p)+fx) for p,s in G]
        if not all(_good(p,s) for s,p in g): continue
        import hashlib
        out[key]=("x".join(map(str,mods))+f"+{f}|"+hashlib.sha1(repr(G).encode()).hexdigest()[:10]+f"|h{len(S)}",N,g)
    return list(out.values())

def near(log,best,vmin,vmax):
    """Affine specs whose recorded best in `log` is <= best."""
    import json
    names={r['name'] for r in map(json.loads,open(log)) if r.get('best') is not None and r['best']<=best and vmin<=int(r['info'].split()[0])<=vmax}
    return [s for f in (0,1,2) for n in range(101-f,115-f) for s in affine(n,f,20,450) if s[0] in names]

def klein(factors, neg=None, f=0):
    """Z_m1 x Z_m2 x ... (translations) with sign changes on blocks of coordinates.
    factors: list of blocks, each a list of moduli; one generator x -> -x on each block listed in neg (default: all)."""
    mods=[m for b in factors for m in b]; el=list(product(*map(range,mods))); ix={e:i for i,e in enumerate(el)}; n=len(el); N=n+f; fx=list(range(n,N))
    g=[(1,[ix[tuple((v+(i==j))%m for j,(v,m) in enumerate(zip(e,mods)))] for e in el]+fx) for i in range(len(mods))]
    pos=0
    for bi,b in enumerate(factors):
        J=range(pos,pos+len(b)); pos+=len(b)
        if neg is None or bi in neg: g.append((1,[ix[tuple(-v%m if j in J else v for j,(v,m) in enumerate(zip(e,mods)))] for e in el]+fx))
    return ("K"+"_".join(".".join(map(str,b)) for b in factors)+(f"n{''.join(map(str,neg))}" if neg is not None else "")+f"+{f}",N,g)

def kfam():
    """Block structures of order 115..130 of the type that worked for 5*22 and 5*23."""
    out=[]
    for a,bs in ([5],[[24],[2,12],[2,2,6],[25],[5,5],[26]]),([4],[[29],[30]]),([3],[[39],[40],[41]]),([7],[[17],[18]]),([6],[[20],[2,10],[21]]),([8],[[15]]),([9],[[13]]),([10],[[12],[2,6]]),([11],[[11]]),([3,3],[[13]]),([2,2],[[29],[30]]),([2,4],[[15]]),([2,2,2],[[15]]):
        for b in bs: out.append(klein([a,b]))
    return out
