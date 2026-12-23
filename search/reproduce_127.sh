#!/usr/bin/env bash
# Rebuilds the 125-, 126- and 127-point colourings from the stored start state and compares SHA-256 with cert/.
# Needs g++ and python3. Usage: bash search/reproduce_127.sh [WORKDIR]     (about 5 minutes, one thread)
# The start state itself comes from a cold run:  ls 125_K5_25.cnf 540 21 OUT 10 0.15 3   (4 violated constraints; wall-clock limited)
set -e; S="$(cd "$(dirname "$0")" && pwd)"; C="$S/../cert"; W="${1:-$(mktemp -d)}"; mkdir -p "$W"; cd "$W"
g++ -O3 -march=native -o gen "$S/gen.cpp"; g++ -O3 -march=native -o ls "$S/ls.cpp"
step(){ # name spec start.csv seed reference.csv
 ./gen cnf $1.cnf < "$2"; ./gen init "$3" $1.i < "$2"; ./ls $1.cnf 1200 $4 $1.m 10 0.15 3 $1.i || true; ./gen csv $1.m $1.csv < "$2"
 cmp $1.csv "$5" && echo "$1: identical to $(basename "$5")"; }
./gen csv "$C/125_K5_25_start.model" start.csv < "$C/125_K5_25_start.spec"
step r125 "$C/125_n25_s1.spec" start.csv 1 "$C/125_n25_s1.csv"
ext(){ python3 - "$1" "$2" "$3" "$4" <<'P'
import sys,random
src,N,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; R=random.Random(int(sys.argv[4]))   # new triples {a,b,N-1}: random start colours
with open(out,'w') as o:
    o.write(open(src).read())
    for a in range(N-1):
        for b in range(a+1,N-1): o.write(f"{a},{b},{N-1},{R.randrange(2)}\n")
P
}
ext r125.csv 126 x126.csv 2; step r126 "$C/126_125_n25_s1+1_901c0d_s2.spec" x126.csv 2 "$C/126_125_n25_s1+1_901c0d_s2.csv"
ext r126.csv 127 x127.csv 1; step r127 "$C/127_125_n25_s1+2_3f3427_s1.spec" x127.csv 1 "$C/127_125_n25_s1+2_3f3427_s1.csv"
