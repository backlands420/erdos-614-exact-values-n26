# Erdős Problem #614: exact values of f(n,4) and f(n,5) beyond n = 20

f(n,k) is the least number of edges of a graph on n vertices in which every set of k+2 vertices induces a subgraph of maximum degree at least k. The problem asks to determine f(n,k). **This repository does not solve it.** It adds exact values for small n.

## New values

| k | n | f(n,k) | ex(n, D_{k+2}) | extremal graphs up to isomorphism |
|---|---|---|---|---|
| 4 | 21 | 172 | 38 | 7 |
| 4 | 22 | 191 | 40 | 18 |
| 4 | 23 | 210 | 43 | 1 |
| 5 | 21 | 171 | 39 | 15 |
| 5 | 22 | 190 | 41 | 36 |
| 5 | 23 | 209 | 44 | 3 |
| 5 | 24 | 230 | 46 | 9 |
| 5 | 25 | 251 | 49 | 2 |
| 5 | 26 | 273 | 52 | 1 |

With B(n,k) = (n−k−1)(n+k−2)/2, the savings B − f are:
- k = 4: 12, 13, 15 at n = 21, 22, 23.
- k = 5: 9, 10, 12, 13, 15, 17 at n = 21, …, 26.

In the threshold language of tunaovul's repository (Q_j = first q = n−k−1 with saving at least j), the k = 5 values give **Q_9(5) = 15** (listed there as open, "≥ 15", given their value at n = 20) and Q_10(5) = 16. This reading assumes their exact value f(20,5) = 153.

## What was already known (not claimed here)

- n ≤ 2k+1: proved for all k (Erdős Problem a Day submission 49pmyv, with Lean; also tunaovul/erdos614-certified-values and earlier preprints).
- k = 2, 3: OEIS A400809, A400627.
- k = 4, 5, 6 up to n = 20, k = 7 up to n = 19, k = 8 up to n = 18: github.com/tunaovul/erdos614-certified-values (December 2026). Earlier partial tables: Shmalo, Zenodo 25072443; victormunoz/erdos-614; JaviCDiaz/ErdosMath.
- Our programs reproduce those values where they overlap (k = 4…7). We computed them before finding that repository.
- f(21,6) = 170, which we also computed, already follows from the thresholds claimed there.

## Method

Complement H = K_n − G. The condition says H has no set of k+2 vertices inducing minimum degree at least 2 (H is "D_{k+2}-free"), so f(n,k) = C(n,2) − ex(n, D_{k+2}).

D-freeness is hereditary, and a graph with m edges on n vertices has a vertex of degree d ≤ ⌊2m/n⌋. So all D-free graphs with at least T edges arise by adding a minimum-degree vertex to D-free graphs on n−1 vertices with at least T − ⌊2T/n⌋ edges. The search at threshold T is exhaustive, so the largest edge count found is ex(n). The starting T comes from a local search.

Two programs:
- `src/ex.cpp`: level by level, with all isomorphism classes of each level stored (nauty canonical forms).
- `src/dfs.cpp`: depth first with McKay canonical augmentation, run in 400 parts.

## What was checked, and how far

- Every witness in `results/` was checked directly from the definition of f(n,k) (`src/verify_witnesses.py`).
- `ex.cpp` and `dfs.cpp` agree on the value and on the number of extremal graphs for every new value with n ≤ 23 (`results/check_second_method.txt`) and on 38 smaller cases. The values for k = 5, n = 24, 25, 26 come from `ex.cpp` alone.
- A third generator (nauty `geng` with a brute-force PRUNE function, `src/prune.c`, `src/check_geng.py`) agrees for n ≤ 12–13 (`results/check_geng.txt`).
- A separate Claude instance, told to refute the claims, wrote its own witness checker (all lines passed) and its own SAT optimality proofs for n ≤ 15–16 (`review/`). Larger n it only attacked with local search, which found nothing better.
- **Optimality for n ≥ 21 rests on our own exhaustive programs.** No DRAT certificates, no Lean, no human referee.

## Run

    apt-get install nauty libnauty-dev
    g++ -O3 -march=native src/dfs.cpp -o dfs -lnauty
    ./dfs 6 21 38 0 1 0      # k = 4, n = 21: all D_6-free graphs with >= 38 edges (arguments: k+2, n, T, part, parts, split level)
    python3 src/verify_witnesses.py results/k4_s6.txt

## Second session (independent recheck, 25 Dec 2026)

Before publication a second Claude session, with its own plain-Python script, re-checked the nine new witnesses in
`results/k4_s6.txt` and `results/k5_s7.txt`: each listed complement graph H is simple, has the stated number of edges,
C(n,2) − ex(n) equals the claimed f(n,k), and no (k+2)-subset of H induces minimum degree ≥ 2 (all subsets checked).
So every new value is confirmed as an upper bound. Optimality (the lower bounds) was **not** re-checked here; it rests on
the exhaustive programs described above.

On 25 Dec 2026 we also looked for newer work: the #614 page of erdosproblemaday.com lists four earlier submissions (none
beyond n = 20 for k = 4, 5; the latest is about f(14,6)), and tunaovul/erdos614-certified-values, updated that morning,
still stops at n = 20 for k = 4, 5, 6.
