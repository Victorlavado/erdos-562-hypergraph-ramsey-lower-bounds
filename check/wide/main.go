// Independent check: counts monochromatic 5-sets of a 2-colouring of triples "a,b,c,colour".
package main

import (
	"bufio"
	"fmt"
	"math/bits"
	"os"
	"strconv"
	"strings"
)

type set [4]uint64

func and(a, b set) set { return set{a[0] & b[0], a[1] & b[1], a[2] & b[2], a[3] & b[3]} }

func count(n int, col map[[3]int]int) (sets, mono int) {
	var adj [2][256][256]set // adj[c][x][y] = {z>y : col(xyz)=c}
	for t, c := range col {
		adj[c][t[0]][t[1]][t[2]>>6] |= 1 << (t[2] & 63)
	}
	for c := 0; c < 2; c++ {
		for a := 0; a < n; a++ {
			for b := a + 1; b < n; b++ {
				ab := adj[c][a][b]
				for d := b + 1; d < n; d++ {
					if ab[d>>6]>>(d&63)&1 == 0 {
						continue
					}
					s := and(and(ab, adj[c][a][d]), adj[c][b][d])
					for e := d + 1; e < n; e++ {
						if s[e>>6]>>(e&63)&1 == 0 {
							continue
						}
						r := and(and(and(s, adj[c][a][e]), adj[c][b][e]), adj[c][d][e])
						mono += bits.OnesCount64(r[0]) + bits.OnesCount64(r[1]) + bits.OnesCount64(r[2]) + bits.OnesCount64(r[3])
					}
				}
			}
		}
	}
	return n * (n - 1) * (n - 2) * (n - 3) * (n - 4) / 120, mono
}

func main() {
	n, _ := strconv.Atoi(os.Args[2])
	f, _ := os.Open(os.Args[1])
	col := map[[3]int]int{}
	var tot [2]int
	for s := bufio.NewScanner(f); s.Scan(); {
		p := strings.Split(strings.TrimSpace(s.Text()), ",")
		if len(p) != 4 {
			fmt.Println("skip:", s.Text())
			continue
		}
		var v [4]int
		ok := true
		for i := range v {
			x, err := strconv.Atoi(strings.TrimSpace(p[i]))
			ok = ok && err == nil
			v[i] = x
		}
		if !ok {
			fmt.Println("skip:", s.Text())
			continue
		}
		k := [3]int{v[0], v[1], v[2]}
		_, dup := col[k]
		if dup || !(0 <= k[0] && k[0] < k[1] && k[1] < k[2] && k[2] < n) || v[3] < 0 || v[3] > 1 {
			panic(fmt.Sprint("bad row ", v))
		}
		col[k] = v[3]
		tot[v[3]]++
	}
	if len(col) != n*(n-1)*(n-2)/6 {
		panic(fmt.Sprint("triples missing: ", len(col)))
	}
	s, m := count(n, col)
	fmt.Println("n", n, "triples", len(col), "by colour", tot, "5-sets", s, "monochromatic", m)
	cyc := true
	for k, c := range col {
		a, b, d := (k[0]+1)%n, (k[1]+1)%n, (k[2]+1)%n
		if d < a { // only k[2] can wrap, or k[1],k[2]
			a, b, d = d, a, b
		}
		if col[[3]int{a, b, d}] != c {
			cyc = false
		}
	}
	fmt.Println("invariant under x->x+1:", cyc)
	hits, try := 0, 0
	for k := range col {
		if try++; try > 20 {
			break
		}
		col[k] ^= 1
		if _, m := count(n, col); m > 0 {
			hits++
		}
		col[k] ^= 1
	}
	fmt.Println("negative control: single flips creating a monochromatic 5-set:", hits, "/ 20")
}
