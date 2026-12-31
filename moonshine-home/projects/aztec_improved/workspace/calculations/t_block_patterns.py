"""
Micro-check 2: is the SIGN PATTERN of the t-blocks stable in n, even though the
block SIZES are not?

Motivation.  t_grading_structure.py showed:
  - every grid edge raises t = i+j+1 by exactly 1  (F1 holds, 0 violations)
  - each level t is purely white or purely black     (F5 holds, 0 violations)
  - level sizes alternate n, n+1, n, n+1, ..., n     (2n+1 levels)
  - level signatures are NOT stable in n             (F4 fails)

So K_n is block tridiagonal in t with alternating pure-white / pure-black
levels.  Since each level is monochromatic, the bipartite structure of K_n is
exactly the t-grading: K_n maps white levels to black levels and vice versa.

This script asks the sharper question: is the *signed adjacency pattern*
between consecutive levels stable in n?  Concretely, for each pair of
consecutive levels (t, t+1), extract the signed biadjacency matrix B_t and
check whether B_t for AZ(n) appears as a submatrix / has a fixed shape
description independent of n.

Also: compute the rank / Smith-style invariants of K_n restricted to a window
of levels, to see whether any local quantity is n-independent.

Region: cell (i,j) in AZ(n) iff |2i+1| + |2j+1| <= 2n.
"""

import sys


def cells_of(n):
    return {(i, j)
            for i in range(-n, n)
            for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def t_of(c):
    return c[0] + c[1] + 1


def levels(n):
    lev = {}
    for c in cells_of(n):
        lev.setdefault(t_of(c), []).append(c)
    return {t: sorted(v) for t, v in lev.items()}


def edge_sign(u, v):
    """Kasteleyn sign: vertical edge whose LOWER endpoint is white gets -1."""
    (i, j), (i2, j2) = u, v
    if i == i2:  # vertical edge
        lower = u if j < j2 else v
        if (lower[0] + lower[1]) % 2 == 0:
            return -1
    return 1


def biadjacency(n, t):
    """Signed biadjacency matrix between level t and level t+1.

    Rows = cells of level t, columns = cells of level t+1.
    Entry = sign if grid-adjacent, else 0.
    """
    lev = levels(n)
    if t not in lev or t + 1 not in lev:
        return None, None, None
    rows = lev[t]
    cols = lev[t + 1]
    M = [[0] * len(cols) for _ in range(len(rows))]
    for a, u in enumerate(rows):
        for b, v in enumerate(cols):
            if abs(u[0] - v[0]) + abs(u[1] - v[1]) == 1:
                M[a][b] = edge_sign(u, v)
    return M, rows, cols


def show(M):
    return ["".join("+" if x == 1 else ("-" if x == -1 else ".") for x in row)
            for row in M]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5

    print("=== Signed biadjacency patterns B_t between level t and t+1 ===")
    for n in range(1, nmax + 1):
        print(f"\n--- n = {n} ---")
        lev = levels(n)
        for t in sorted(lev):
            M, rows, cols = biadjacency(n, t)
            if M is None:
                continue
            pat = show(M)
            print(f"  t={t:3d}  shape {len(rows)}x{len(cols)}  "
                  f"rows={rows}")
            for line in pat:
                print(f"        {line}")

    print()
    print("=== Do the B_t patterns repeat across t within a fixed n? ===")
    for n in range(1, nmax + 1):
        lev = levels(n)
        pats = {}
        for t in sorted(lev):
            M, rows, cols = biadjacency(n, t)
            if M is None:
                continue
            key = tuple(show(M))
            pats.setdefault(key, []).append(t)
        print(f"n={n}: {len(pats)} distinct B_t patterns over "
              f"{sum(len(v) for v in pats.values())} level-pairs")
        for key, ts in pats.items():
            print(f"    levels {ts}: shape {len(key)}x{len(key[0])}")
            for line in key:
                print(f"        {line}")

    print()
    print("=== Rank of each B_t (over Q, exact via fractions) ===")
    from fractions import Fraction

    def rank(M):
        if not M:
            return 0
        A = [[Fraction(x) for x in row] for row in M]
        r = len(A)
        c = len(A[0]) if r else 0
        rank_ = 0
        for col in range(c):
            piv = None
            for row in range(rank_, r):
                if A[row][col] != 0:
                    piv = row
                    break
            if piv is None:
                continue
            A[rank_], A[piv] = A[piv], A[rank_]
            pv = A[rank_][col]
            A[rank_] = [x / pv for x in A[rank_]]
            for row in range(r):
                if row != rank_ and A[row][col] != 0:
                    f = A[row][col]
                    A[row] = [a - f * b for a, b in zip(A[row], A[rank_])]
            rank_ += 1
        return rank_

    for n in range(1, nmax + 1):
        lev = levels(n)
        info = []
        for t in sorted(lev):
            M, rows, cols = biadjacency(n, t)
            if M is None:
                continue
            info.append((t, len(rows), len(cols), rank(M)))
        print(f"n={n}: " + "  ".join(
            f"t={t}({r}x{c},rk={k})" for t, r, c, k in info))


if __name__ == "__main__":
    main()
