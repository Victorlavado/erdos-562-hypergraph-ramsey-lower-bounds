# descent for Z_5 x Z_25 from the best state of the cold run, to the order-2 subgroups
cd "$(dirname "$0")"; E=~/e562; F=$E/focus; until grep -q '^END' f2.out; do sleep 2; done; grep 125 f2.out
python3 - $F <<P
import sys,fam
F=sys.argv[1]
def w(p,g): open(p,'w').write(f"125 {len(g)}\n"+"\n".join(f"{s} "+" ".join(map(str,q)) for s,q in g)+"\n")
k=fam.klein([[5],[25]])[2]; t,a,b=k[:2],k[2],k[3]; ab=(1,[a[1][i] for i in b[1]])
w(F+'/125_n5.in',t+[a]); w(F+'/125_n25.in',t+[b]); w(F+'/125_nall.in',t+[ab])
P
$E/gen csv $F/125_K5_25.21.m $F/125_start.csv < $F/125_K5_25.in
for x in "n5 1" "n25 1"; do set -- $x; (g=125_$1; [ -s $F/$g.cnf ] || $E/gen cnf $F/$g.cnf < $F/$g.in; $E/gen init $F/125_start.csv $F/$g.i < $F/$g.in
 r=$(nice $E/ls $F/$g.cnf 600 $2 $F/$g.$2.m 10 0.15 3 $F/$g.i); echo "$g seed $2: $r"; case "$r" in 0\ *) o=found/${g}_s$2; cp $F/$g.in $o.spec; cp $F/$g.$2.m $o.model; $E/gen csv $o.model $o.csv < $o.spec; echo "*** SAT 125 $o";; esac) & done; wait; echo END
