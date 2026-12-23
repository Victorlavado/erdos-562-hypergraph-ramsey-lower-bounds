"""Independent check (NumPy). For each pair {a,b} and colour c, let H be the graph on the points x with
{a,b,x} coloured c, where x~y iff {a,x,y} and {b,x,y} have colour c. Monochromatic 5-sets {a,b,x,y,z} are the
triangles xyz of H with {x,y,z} coloured c. Each such 5-set is found once per pair, i.e. 10 times in total.
usage: python check_numpy.py colouring.csv N"""
import sys
from itertools import combinations
import numpy as np

def load(path, n):
    rows = [l.split(",") for l in open(path) if l[:1].isdigit()]
    a = np.array(rows, dtype=np.int64)
    assert a.shape == (n*(n-1)*(n-2)//6, 4), "wrong number of triples"
    assert ((0 <= a[:, 0]) & (a[:, 0] < a[:, 1]) & (a[:, 1] < a[:, 2]) & (a[:, 2] < n)).all()
    assert len(np.unique(a[:, 0]*n*n + a[:, 1]*n + a[:, 2])) == len(a), "repeated triple"
    assert set(np.unique(a[:, 3])) <= {0, 1}
    T = np.zeros((2, n, n, n), dtype=bool)
    for p in ((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)):
        T[a[:, 3], a[:, p[0]], a[:, p[1]], a[:, p[2]]] = True
    return T

def mono(T):
    n = T.shape[1]; total = 0
    for A in T:
        for a in range(n):
            for b in range(a+1, n):
                S = np.flatnonzero(A[a, b])
                H = A[a][np.ix_(S, S)] & A[b][np.ix_(S, S)]
                x, y = np.nonzero(np.triu(H))
                if len(x):
                    total += np.count_nonzero(H[x] & H[y] & A[S[x], S[y]][:, S])
    assert total % 30 == 0          # 10 pairs x 3 choices of the edge xy
    return total // 30

if __name__ == "__main__":
    n = int(sys.argv[2]); T = load(sys.argv[1], n)
    print("points", n, "triples by colour", [int(A.sum())//6 for A in T], "monochromatic 5-sets", mono(T))
    # Negative control: flip one triple at a time; compare with a direct count over the C(n-3,2) pairs completing it.
    rng = np.random.default_rng(1); found = 0
    for _ in range(8):
        t = np.sort(rng.choice(n, 3, replace=False)); P = ((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0))
        for p in P: T[(slice(None),) + tuple(t[list(p)])] ^= True
        m = mono(T); direct = 0
        for u, v in combinations([x for x in range(n) if x not in t], 2):
            col = [T[1][q] for q in combinations([*map(int, t), u, v], 3)]
            direct += all(col) or not any(col)
        for p in P: T[(slice(None),) + tuple(t[list(p)])] ^= True
        print("  flip", [int(x) for x in t], "->", m, "monochromatic 5-sets; direct count", direct)
        assert m == direct; found += m > 0
    print("negative control: detected in", found, "of 8 flips"); assert found > 0 and mono(T) == 0
