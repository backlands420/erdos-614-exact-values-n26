#!/usr/bin/env python3
"""Check every witness from the original definition of f(n,k).
G = complement of the listed graph H; every (k+2)-set of G must induce max degree >= k and |E(G)| = f.
Usage: python3 verify_witnesses.py ../results/k4_s6.txt ...   (standard library only; large n takes a few minutes)"""
import re, sys
from itertools import combinations
for fn in sys.argv[1:]:
    for line in open(fn):
        m = re.match(r'RESULT s=(\d+) n=(\d+) ex=(\d+) f=(\d+) extremal=\d+ edges:(.*)', line)
        if not m: continue
        s, n, ex, f = map(int, m.group(1, 2, 3, 4)); k = s - 2
        H = [0]*n
        for e in m.group(5).split():
            u, v = map(int, e.split('-')); H[u] |= 1 << v; H[v] |= 1 << u
        full = (1 << n) - 1
        G = [full & ~H[v] & ~(1 << v) for v in range(n)]
        assert sum(bin(x).count('1') for x in G)//2 == f and f + ex == n*(n-1)//2, (fn, n)
        for S in combinations(range(n), s):
            M = sum(1 << v for v in S)
            assert any(bin(G[v] & M).count('1') >= k for v in S), (fn, n, S)
        print(f'k={k} n={n} f={f} OK', flush=True)
