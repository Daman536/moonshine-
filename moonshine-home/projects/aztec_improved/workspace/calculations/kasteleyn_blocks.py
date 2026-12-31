"""
Kasteleyn matrix structure in the t = i+j grading.

Cells (i,j) with |2i+1|+|2j+1| <= 2n.  t = i+j.
Every grid edge changes t by exactly 1 (verified earlier), so K_n is
block tridiagonal in t.

Here we do NOT look for n-stability (that failed).  Instead we look for
an exact algebraic identity: the block structure of K_n, and whether the
Schur complement eliminating one level produces a matrix of the SAME
FORM as K_{n-1} (possibly with modified weights).  If it does, we get a
recursion det K_n = c_n * det K_{n-1} with c_n explicit.

We compute, for each n:
  - the level sizes and the block shapes
  - the actual integer blocks B_t (biadjacency between level t and t+1)
  - the Schur complement of K_n eliminating the top level, and compare
    its shape to K_{n-1}'s shape
"""

import sys
from fractions import Fraction

def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}

def levels(n):
    c = cells_of(n)
    d = {}
    for (i, j) in c:
        d.setdefault(i + j, []).append((i, j))
    return {t: sorted(v) for t, v in sorted(d.items())}

def kasteleyn_blocks(n):
    """Return levels dict and the biadjacency blocks B_t : level t -> level t+1.
    Sign convention: vertical edge whose lower endpoint is white gets -1.
    White = (i+j) even."""
    lv = levels(n)
    ts = sorted(lv)
    blocks = {}
    for t in ts[:-1]:
        A = lv[t]; B = lv[t + 1]
        idxB = {c: k for k, c in enumerate(B)}
        M = [[0] * len(B) for _ in A]
        for r, (i, j) in enumerate(A):
            for di, dj in ((1, 0), (0, 1)):
                nb = (i + di, j + dj)
                if nb in idxB:
                    s = 1
                    if di == 0:  # vertical edge
                        lower = (i, j) if j < nb[1] else nb
                        if (lower[0] + lower[1]) % 2 == 0:
                            s = -1
                    M[r][idxB[nb]] = s
        blocks[t] = M
    return lv, blocks

def show(n):
    lv, blocks = kasteleyn_blocks(n)
    ts = sorted(lv)
    print(f"\n=== n={n} ===")
    print("  levels t:", ts)
    print("  sizes   :", [len(lv[t]) for t in ts])
    for t in ts[:-1]:
        M = blocks[t]
        print(f"  B_{t:+d}: {len(M)}x{len(M[0]) if M else 0}")
        for row in M:
            print("      ", row)

def schur_shape_compare(n):
    """Eliminate the lowest level of K_n and compare the resulting
    block-tridiagonal shape with that of K_{n-1}."""
    lv, blocks = kasteleyn_blocks(n)
    ts = sorted(lv)
    print(f"\n--- n={n}: eliminate level t={ts[0]} ---")
    print("  K_n level sizes      :", [len(lv[t]) for t in ts])
    lv2, blocks2 = kasteleyn_blocks(n - 1)
    ts2 = sorted(lv2)
    print("  K_{n-1} level sizes  :", [len(lv2[t]) for t in ts2])
    print("  K_n sizes minus K_{n-1} sizes:",
          [len(lv[t]) - (len(lv2[t]) if t in lv2 else 0) for t in ts])

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for n in range(1, nmax + 1):
        show(n)
    for n in range(2, nmax + 1):
        schur_shape_compare(n)

if __name__ == "__main__":
    main()
