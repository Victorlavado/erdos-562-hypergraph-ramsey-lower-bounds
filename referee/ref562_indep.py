"""Third, independent implementation (no shared code with ref562.c).
Strict parse with a regex, then count monochromatic 5-sets with Python-int bitmasks,
plus a separate direct test of every 5-set using itertools (counted, not sampled)."""
import re, sys, hashlib, itertools, time
from math import comb

N = int(sys.argv[3]) if len(sys.argv) > 3 else 104   # usage: file [full|fast] [N]
path = sys.argv[1]
data = open(path, 'rb').read()
print('sha256', hashlib.sha256(data).hexdigest())
text = data.decode('ascii')
assert text.endswith('\n')
lines = text[:-1].split('\n')
pat = re.compile(r'^(\d{1,3}),(\d{1,3}),(\d{1,3}),([01])$')
colour = {}
for i, ln in enumerate(lines, 1):
    m = pat.match(ln)
    assert m, f'line {i} malformed: {ln!r}'
    a, b, c, k = map(int, m.groups())
    assert all(0 <= x < N for x in (a, b, c)), f'line {i} range'
    key = frozenset((a, b, c))
    assert len(key) == 3, f'line {i} repeated point'
    assert key not in colour, f'line {i} duplicate'
    colour[key] = k
assert len(lines) == comb(N, 3) == len(colour)
assert set(colour) == {frozenset(t) for t in itertools.combinations(range(N), 3)}
print('parse ok', len(lines))

# dense table indexed by sorted triple
C = {}
for key, k in colour.items():
    C[tuple(sorted(key))] = k

def col(x, y, z):
    return C[tuple(sorted((x, y, z)))]

# Method P1: bitmasks M[k][x][y] = set of z with colour(x,y,z)==k
t0 = time.time()
M = [[[0] * N for _ in range(N)] for _ in range(2)]
for (a, b, c), k in C.items():
    M[k][a][b] |= 1 << c; M[k][b][a] |= 1 << c
    M[k][a][c] |= 1 << b; M[k][c][a] |= 1 << b
    M[k][b][c] |= 1 << a; M[k][c][b] |= 1 << a
mono = [0, 0]
for (a, b, c), k in C.items():
    Mk = M[k]
    S = Mk[a][b] & Mk[a][c] & Mk[b][c] & ~((1 << (c + 1)) - 1)
    s = S
    while s:
        low = s & -s
        d = low.bit_length() - 1
        s ^= low
        T = S & Mk[a][d] & Mk[b][d] & Mk[c][d] & ~((1 << (d + 1)) - 1)
        mono[k] += bin(T).count('1')
print(f'P1 bitmask: mono0={mono[0]} mono1={mono[1]}  ({time.time()-t0:.1f}s)')

# Method P2 (optional, slow): plain itertools over all 5-sets
if len(sys.argv) > 2 and sys.argv[2] == 'full':
    t0 = time.time()
    n = 0; bad = 0
    tri = list(itertools.combinations(range(5), 3))
    for S5 in itertools.combinations(range(N), 5):
        n += 1
        s = sum(C[(S5[i], S5[j], S5[l])] for i, j, l in tri)
        if s == 0 or s == 10:
            bad += 1
            if bad <= 3: print('mono', S5, s // 10)
    print(f'P2 itertools: checked {n} 5-sets (C(104,5)={comb(N,5)}), mono={bad} ({time.time()-t0:.0f}s)')
