# Erdős Problem #562: R(5,5;3) ≥ 131

**Result.** There is a red/blue colouring of the triples of a 130-point set with no 5 points whose 10 triples all
have the same colour. Hence the 3-uniform hypergraph Ramsey number satisfies

> R(5,5;3) ≥ 131.

The colouring is cyclic: the points can be labelled by Z₁₃₀ so that x ↦ x+1 preserves every colour.

[Erdős Problem #562](https://www.erdosproblems.com/562) asks about the growth of hypergraph Ramsey numbers. The
erdosproblemaday.com report on #562 discusses this small value and cites the bound 88. Our result is a new lower
bound for that one small number, with an explicit witness anyone can check. It says nothing about the asymptotic
question, and we do not claim that 130 points is best possible.

## What was known

All of the following are below 131.

| Bound | Source | Date | Witness |
|---|---|---|---|
| ≥ 82 | G. Exoo, cs.indstate.edu/ge/RAMSEY | Feb 2013 | yes |
| ≥ 88 | J. Dybizbański, a cyclic colouring of 87 points; cited in Radziszowski's survey (DS1 rev. 18) as a web addendum (inf.ug.edu.pl/ramsey) | 2018 | yes |
| ≥ 89 | [SeverinVisionary/hypergraph-ramsey-bounds#3](https://github.com/SeverinVisionary/hypergraph-ramsey-bounds/issues/3) | Sep 2026 | yes |
| ≥ 99 | C. Lysenstøen, [arXiv:2611.25143](https://arxiv.org/abs/2611.25143) | 18 Nov 2026 | yes |
| ≥ 101 | C. Lysenstøen, [arXiv:2612.00040](https://arxiv.org/abs/2612.00040) | 26 Nov 2026 | yes |
| **≥ 110** | **K. Hashimoto, Zenodo v1.2.0 [10.5281/zenodo.24587745](https://doi.org/10.5281/zenodo.24587745); v1.2.1 [10.5281/zenodo.24624899](https://doi.org/10.5281/zenodo.24624899); concept DOI 10.5281/zenodo.24462206** | **27 Nov 2026** | **yes** |
| ≥ 104 | M. Van Horn, Zenodo [10.5281/zenodo.24918814](https://doi.org/10.5281/zenodo.24918814) | 6 Dec 2026 | yes |
| ≥ 102, ≥ 103 | [Groundtruth-Data/AXIOM-Ramsey-102](https://github.com/Groundtruth-Data/AXIOM-Ramsey-102) and [-103](https://github.com/Groundtruth-Data/AXIOM-Ramsey-103) | 18 Dec 2026 | no, hash commitments only |

Hashimoto's 110 was the record. His witness is a 109-point colouring, published as an orbit rule: the translations
of Z₁₀₆ act on the triples, and 3 points are fixed. We expanded it with `referee/expand_hashimoto.py` and checked it:
it is valid.

Before publishing, on 23 Dec 2026, we searched the following and found nothing above 110:
- Zenodo, including every version of Hashimoto's record;
- GitHub;
- arXiv, October to December 2026;
- Figshare;
- erdosproblems.com/562 and erdosproblemaday.com/problem/562;
- the teorth/erdosproblems repository.

OSF could not be searched (the API returned errors).

Two ideas in our search come from Hashimoto's work: searching affine groups with very few multipliers, and adding
fixed points one at a time, starting each search from the previous colouring. None of our colourings is derived
from his. For the 125- to 130-point searches we used translation groups of Z₅ × Z_m. We found no earlier use of
Z₅ × Z₂₆, or of a 130-point cyclic construction, for this number.

## The witness

There are two files for the same colouring; they differ only in the labelling of the points.

| File | Labelling | SHA-256 |
|---|---|---|
| `cert/130_t_s41.csv` | the point (a, b) of Z₅ × Z₂₆ is numbered 26a + b, 0 to 129, as the search produced it | `f7a719d7a69b72398fa35b9ad73f98d000717729333462932230af641b0ccc17` |
| `cert/130_cyclic.csv` | the same colouring relabelled by `check/relabel130.py`, invariant under x ↦ x+1 mod 130 | `4732e15e551e1ad422bf7db55d591d1a508020757e98882a9f4e21c987548f4a` |

- **Format:** one line `a,b,c,colour` per triple, with 0 ≤ a < b < c ≤ 129 and colour ∈ {0, 1}. All
  C(130,3) = 357,760 triples are present: 176,540 of colour 0 and 181,220 of colour 1.
- **Symmetry:** the search imposed the translations of Z₅ × Z₂₆, a group of order 130 with 2752 orbits of triples.
  Because gcd(5, 26) = 1, this group is cyclic: the translation by (1,1) is a single 130-cycle. Numbering the points
  along that cycle gives `130_cyclic.csv`. Equivalently, point k of `130_cyclic.csv` is point 26(k mod 5) + (k mod 26)
  of `130_t_s41.csv`.
- In the 26a + b labelling, x ↦ x+1 is not a symmetry, so `check/wide/main.go` prints
  "invariant under x->x+1: false" for `130_t_s41.csv` and "true" for `130_cyclic.csv`. This is expected.
- We did not look for further symmetries. None of the checks below uses the symmetry.

### Smaller colourings

These were found the same night and kept to document the search. Each is valid.

| Points | File in `cert/` | Group imposed |
|---|---|---|
| 104 | `104_ce31743c` | Z₁₀₄: translations and the multipliers 5 and 27 |
| 105 | `105_s11` | Z₁₀₅: translations and the multiplier 59 |
| 110 | `110_10f468b4` | Z₁₁₀: translations and the multipliers {1, 21, 89, 109} |
| 115 | `115_115_24_91_h4_s12` | Z₁₁₅: translations and the multipliers {1, 24, 91, 114} |
| 120 | `120_m71_s1` | Z₁₂₀: translations and the multipliers {1, 71} |
| 125 | `125_n25_s1` | translations of Z₅ × Z₂₅ and (a, b) ↦ (a, −b) |
| 126 | `126_125_n25_s1+1_901c0d_s2` | translations of Z₅ × Z₂₅ (order 125) and 1 fixed point |
| 127 | `127_125_n25_s1+2_3f3427_s1` | translations of Z₅ × Z₂₅ (order 125) and 2 fixed points |

Each `.spec` file lists the generators: first a line `n k`, then one line per generator with a sign followed by the
images of 0, 1, …, n−1. A sign of +1 means the generator preserves the colours; −1 means it swaps them.
`SHA256SUMS` lists the hashes of every CSV; check them from the top folder with `sha256sum -c SHA256SUMS`.

## How to check it

All of the checkers below test every one of the C(130,5) = 286,243,776 five-point subsets in both colours, without
using the symmetry. All report 0 monochromatic 5-sets for both 130-point files.

**From the search session:**
- `check/wide/main.go` (Go, bitset intersection): the same as `check/main.go`, which is limited to 128 points, but
  with wider bitsets.
- `check/check_numpy.py` (NumPy).

Both count the triples and reject a file that does not contain each triple exactly once. Lines they cannot parse
are skipped, which then fails the count. As a negative control they flip random triples (20 and 8 respectively) and
confirm that monochromatic 5-sets appear.

```
go run check/wide/main.go cert/130_t_s41.csv 130
python check/check_numpy.py cert/130_t_s41.csv 130      # Python with NumPy; takes a few minutes
```

**From a referee:** a separate Claude agent, with no access to the search or the code above, wrote
`referee/ref562.c` and `referee/ref562_indep.py`.
- `ref562.c` parses strictly. It rejects missing, duplicate and out-of-range triples, bad colours and stray
  characters.
- It then counts monochromatic 5-sets two ways: a naive loop over all five-sets and a 128-bit bitset method.
- Its `controls` mode runs random flips, constant colourings and planted monochromatic 5-sets.
- `ref562.c` handles at most 128 points. The submitting agent made `referee/ref562w.c` from it, changing only the
  bitset width so that more points work.
- `ref562_indep.py` is a separate parser and bitmask counter. It has no control mode.

```
gcc -O2 -DN=130 -o ref562w_130 referee/ref562w.c
./ref562w_130 check cert/130_t_s41.csv          # about 3 s
./ref562w_130 controls cert/130_t_s41.csv 1
python referee/ref562_indep.py cert/130_t_s41.csv fast 130
```

For the 130-point file, the controls behave as expected:
- **One random flipped triple:** a monochromatic 5-set appears in about 1900 of 2000 trials.
- **Five or more flips:** one appears in every trial.
- **Constant colourings:** every 5-set is counted as monochromatic.
- **Planted monochromatic 5-sets:** always found.

A second referee agent wrote a third C checker from scratch (not included here). It also reports 0 for both
130-point files. It rejected 10 kinds of malformed file and detected planted sets and single flips.

All of these programs were written by Claude agents running in Claude Code (Claude Opus models). No human has checked
the result by hand.

## How it was found

1. `search/gen.cpp` turns a group of permutations into a CNF. The variables are the orbits of triples, and each
   5-set gives a "not all equal" constraint. A generator may also swap the colours.
2. `search/ls.cpp` is a weighted local search (PAWS-style) on those constraints. It is not a CDCL solver.
3. When a group came close, we dropped generators and restarted from the best state on the smaller group.

For 130 points the search started from a larger group on Z₅ × Z₂₆ with sign changes, then dropped generators down
to the translations only. That earlier part of the search is not included: its scripts depended on the authors'
environment, and it stopped on wall-clock limits, so it would not repeat exactly.

The last stage does repeat exactly. `cert/130_t_start.{spec,model}` is the stored state, with 4 violated orbit
constraints (520 monochromatic 5-sets). From it, `search/reproduce_130.sh` reproduces `130_t_s41.csv` bit for bit.
It needs g++, writes a temporary CNF of about 233 MB, and the local search takes a few seconds.

```
bash search/reproduce_130.sh
```

Other scripts:
- `search/reproduce_127.sh` rebuilds the 125-, 126- and 127-point colourings from `cert/125_K5_25_start`. Our one
  full run was stopped when other programs had filled the machine's memory, so each step was reproduced bit for bit
  separately.
- `search/r110.sh` rebuilds the 110-point colouring from scratch in a few seconds. It expects the binaries in `~/e562`:
  ```
  mkdir -p ~/e562
  g++ -O3 -march=native -o ~/e562/gen search/gen.cpp
  g++ -O3 -march=native -o ~/e562/ls search/ls.cpp
  ```

The arguments of `ls`, in order:
- the instance file;
- the time limit in seconds;
- the seed;
- the output file;
- the number of weight increases before smoothing;
- the probability of a sideways move;
- the tabu tenure;
- optionally, a starting assignment.

## Credits

Victorlavado. The search, the witnesses and the checkers were produced with Claude Code (Claude Opus models), as
described above.

## License

MIT (see `LICENSE`). The colourings may be used freely.
