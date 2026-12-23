"""Expand Hashimoto's R553_109_points_rule.json (Zenodo 10.5281/zenodo.24624899) into a full
a,b,c,colour CSV, using only the rule text in the JSON:
  'Orbits of 3-subsets of {0..108} under x -> (x + b) mod 106 (fixing 106, 107, 108)
   ordered by lexicographically smallest representative triple.'
Bit i of orbit_string = colour of the i-th orbit in that order.
usage: python -I expand_hashimoto.py <rule.json> <out.csv>"""
import json, sys, hashlib, itertools

rule = json.load(open(sys.argv[1], encoding='utf-8'))
n, m, ninf = rule['points'], rule['n_mod'], rule['n_infinity']
assert n == m + ninf and rule['multiplier_a'] == 1
s = rule['orbit_string']
print('orbit_string length', len(s), 'num_orbits', rule['num_orbits'],
      'sha256 ok', hashlib.sha256(s.encode()).hexdigest() == rule['orbit_string_sha256'])

def shift(x, b):
    return (x + b) % m if x < m else x

def canon(t):
    return min(tuple(sorted(shift(x, b) for x in t)) for b in range(m))

triples = list(itertools.combinations(range(n), 3))
can = {t: canon(t) for t in triples}
reps = sorted(set(can.values()))
print('orbits found', len(reps))
assert len(reps) == rule['num_orbits'] == len(s) and set(s) <= {'0', '1'}
idx = {r: i for i, r in enumerate(reps)}
with open(sys.argv[2], 'w', newline='\n') as f:
    for t in triples:
        f.write(f'{t[0]},{t[1]},{t[2]},{s[idx[can[t]]]}\n')
print('wrote', len(triples), 'triples')
