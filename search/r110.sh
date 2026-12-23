cd "$(dirname "$0")"; E=~/e562; O=$E/rep110; mkdir -p $O
python3 mk.py "affine(110,0,420,1100)" "Z110+0|21,89|h4" $O/z110.in && $E/gen cnf $O/z110.cnf < $O/z110.in && $E/ls $O/z110.cnf 80 1 $O/z110.m 10 0.15 3; $E/gen csv $O/z110.m $O/z110.csv < $O/z110.in; sha256sum $O/z110.csv
