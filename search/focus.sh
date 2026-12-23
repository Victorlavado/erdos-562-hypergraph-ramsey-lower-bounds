# focus.sh TLIM "n|mults|h seed" ... : several long cold runs in parallel on cyclic groups; saves solutions to found/
cd "$(dirname "$0")"; E=~/e562; tl=$1; shift; mkdir -p $E/focus
for a in "$@"; do set -- $a; g=$1; s=$2; n=${g%%|*}; b=$(echo "$g" | tr '|,' '__'); [ -s $E/focus/$b.cnf ] || { python3 mk.py "affine($n,0,100,1300)" "Z$n+0${g#$n}" $E/focus/$b.in && $E/gen cnf $E/focus/$b.cnf < $E/focus/$b.in; }
 (r=$(nice $E/ls $E/focus/$b.cnf $tl $s $E/focus/$b.$s.m 10 0.15 3); echo "$g seed $s: $r"; case "$r" in 0\ *) o=found/${n}_${b}_s$s; cp $E/focus/$b.in $o.spec; cp $E/focus/$b.$s.m $o.model; $E/gen csv $o.model $o.csv < $o.spec; echo "*** SAT $n $o";; esac) &
done; wait; echo END
