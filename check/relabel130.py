import sys, itertools, hashlib
src, out = sys.argv[1], sys.argv[2]
C = {}
for ln in open(src):
    a, b, c, k = map(int, ln.split(','))
    C[frozenset((a, b, c))] = k
assert len(C) == 357760
# point (a,b) = 26a+b in Z5 x Z26; the translation by (1,1) is a single 130-cycle
g = lambda p: ((p // 26 + 1) % 5) * 26 + (p % 26 + 1) % 26
orbit = [0]
while len(orbit) < 130:
    orbit.append(g(orbit[-1]))
assert len(set(orbit)) == 130
new = {p: k for k, p in enumerate(orbit)}  # old point -> position in the cycle
D = {}
for key, k in C.items():
    D[tuple(sorted(new[p] for p in key))] = k
# invariance under x -> x+1 mod 130
bad = sum(1 for t, k in D.items() if D[tuple(sorted((x + 1) % 130 for x in t))] != k)
print('violations of x->x+1:', bad)
with open(out, 'w', newline='\n') as f:
    for t in itertools.combinations(range(130), 3):
        f.write(f'{t[0]},{t[1]},{t[2]},{D[t]}\n')
print('sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest())
