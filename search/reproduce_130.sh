#!/usr/bin/env bash
# Reruns the last search stage for the 130-point colouring and compares it with cert/130_t_s41.csv.
# Starting point: cert/130_t_start.{spec,model}, a stored state of the search with 4 violated orbit constraints
# (520 monochromatic 5-sets). Needs g++. Writes a CNF of about 233 MB into a temporary folder; ls takes a few seconds.
# Usage: bash search/reproduce_130.sh
set -e
S="$(cd "$(dirname "$0")" && pwd)"; C="$S/../cert"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; cd "$W"
g++ -O3 -march=native -o gen "$S/gen.cpp"; g++ -O3 -march=native -o ls "$S/ls.cpp"
./gen csv "$C/130_t_start.model" start.csv < "$C/130_t_start.spec"
./gen cnf a.cnf < "$C/130_t_start.spec"
./gen init start.csv a.i < "$C/130_t_start.spec"
./ls a.cnf 1200 41 a.m 10 0.15 3 a.i || true   # the exit status of ls is not used; the comparison below decides
./gen csv a.m a.csv < "$C/130_t_start.spec"
sha256sum a.csv "$C/130_t_s41.csv"
cmp a.csv "$C/130_t_s41.csv" && echo "identical to cert/130_t_s41.csv"
