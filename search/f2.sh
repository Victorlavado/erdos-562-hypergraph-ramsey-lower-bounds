cd "$(dirname "$0")"; E=~/e562; F=$E/focus; TL=${1:-540}
python3 - $F <<P
import sys,fam
F=sys.argv[1]
def w(p,N,g): open(p,'w').write(f"{N} {len(g)}\n"+"\n".join(f"{s} "+" ".join(map(str,q)) for s,q in g)+"\n")
n=120; T=(1,[(x+1)%n for x in range(n)])
for a in (49,71,119): w(f"{F}/120_m{a}.in",n,[T,(1,[a*x%n for x in range(n)])])
k=fam.klein([[5],[25]]); w(f"{F}/125_K5_25.in",k[1],k[2])
P
$E/gen csv $F/120_49_71_h4.12.m $F/120_start.csv < $F/120_49_71_h4.in
run(){ # tag N seed [init] params
 local r; [ -s $F/$1.cnf ] || $E/gen cnf $F/$1.cnf < $F/$1.in >/dev/null; if [ "$4" = warm ]; then $E/gen init $F/120_start.csv $F/$1.i < $F/$1.in; r=$(nice $E/ls $F/$1.cnf $TL $3 $F/$1.$3.m 10 0.15 3 $F/$1.i); else r=$(nice $E/ls $F/$1.cnf $TL $3 $F/$1.$3.m ${5:-10} ${6:-0.15} ${7:-3}); fi
 echo "$1 seed $3 $4: $r"; case "$r" in 0\ *) o=found/$1_s$3; cp $F/$1.in $o.spec; cp $F/$1.$3.m $o.model; $E/gen csv $o.model $o.csv < $o.spec; echo "*** SAT $2 $o";; esac; }
run 120_m49 120 1 warm & run 120_m71 120 1 warm & run 120_m119 120 1 warm &
run 120_49_71_h4 120 21 cold 10 0.15 3 & run 120_49_71_h4 120 22 cold 10 0.02 3 & run 125_K5_25 125 21 cold & wait; echo END
