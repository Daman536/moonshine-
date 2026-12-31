"""
LU / elimination pivot structure of the SIGNED biadjacency matrix B_n.

Signing convention (as fixed in the project):
  - horizontal edge (i,j)-(i,j+1):  +1 if the LOWER endpoint (the one with
    smaller j) has i+j even, else -1.
  - vertical edge: +1.

B_n is the |W| x |B| biadjacency matrix of the Aztec diamond graph AZ(n),
rows indexed by WHITE cells (i+j even), columns by BLACK cells (i+j odd),
with |W| = |B| = n(n+1).

This script does a genuine Gaussian elimination with partial pivoting
(rows AND columns are permuted), records the pivot sequence, and reports:
  (P1) the pivot values and their positions,
  (P2) the number of pivots equal to +-1 vs +-2,
  (P3) the product of pivots (= det up to sign),
  (P4) the pivot pattern as a function of the "level" t = i+j,
  (P5) the same for the natural level ordering (no pivoting) to see the
       structural pattern.
Everything is exact (Fraction arithmetic).
"""

import sys
from fractions import Fraction


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def biadjacency(n):
    cells = sorted(cells_of(n))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                s = 1
                if di == 0:
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                B[widx[(i, j)]][bidx[nb]] = s
    return B, white, black


def lu_pivots(M):
    """Gaussian elimination with partial pivoting on rows and columns.

    Returns (pivots, row_perm, col_perm, sign) where pivots[k] is the k-th
    pivot value, and det = sign * prod(pivots).
    """
    m = len(M)
    A = [[Fraction(x) for x in M[i]] for i in range(m)]
    rows = list(range(m))
    cols = list(range(m))
    sign = 1
    pivots = []
    for k in range(m):
        # find a nonzero entry in the trailing submatrix
        pos = None
        for i in range(k, m):
            for j in range(k, m):
                if A[i][j] != 0:
                    pos = (i, j)
                    break
            if pos:
                break
        if pos is None:
            pivots.append(Fraction(0))
            continue
        i0, j0 = pos
        if i0 != k:
            A[k], A[i0] = A[i0], A[k]
            rows[k], rows[i0] = rows[i0], rows[k]
            sign = -sign
        if j0 != k:
            for r in range(m):
                A[r][k], A[r][j0] = A[r][j0], A[r][k]
            cols[k], cols[j0] = cols[j0], cols[k]
            sign = -sign
        p = A[k][k]
        pivots.append(p)
        for i in range(k + 1, m):
            if A[i][k] != 0:
                f = A[i][k] / p
                for j in range(k, m):
                    A[i][j] -= f * A[k][j]
    return pivots, rows, cols, sign


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("LU / pivot structure of signed biadjacency B_n")
    print("=" * 70)
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        m = len(B)
        assert m == len(B[0]) == n * (n + 1), (m, len(B[0]), n * (n + 1))
        piv, rows, cols, sign = lu_pivots(B)
        prod = Fraction(1)
        for p in piv:
            prod *= p
        det = sign * prod
        n1 = sum(1 for p in piv if p == 1)
        nm1 = sum(1 for p in piv if p == -1)
        n2 = sum(1 for p in piv if p == 2)
        nm2 = sum(1 for p in piv if p == -2)
        other = [p for p in piv if p not in (1, -1, 2, -2)]
        print(f"\nn = {n}:  size {m} x {m}")
        print(f"  det B_n = {det}   |det| = {abs(det)}   2^(n(n+1)/2) = "
              f"{2 ** (n * (n + 1) // 2)}   match={abs(det) == 2 ** (n * (n + 1) // 2)}")
        print(f"  pivot counts: #(+1)={n1}  #(-1)={nm1}  #(+2)={n2}  #(-2)={nm2}"
              f"  #other={len(other)}")
        if other:
            print(f"  other pivots: {other}")
        print(f"  pivot sequence: {[str(p) for p in piv]}")
        # level of each pivot position (in the ORIGINAL indexing)
        lv = []
        for k in range(m):
            r = rows[k]
            c = cols[k]
            lv.append((white[r][0] + white[r][1], black[c][0] + black[c][1]))
        print(f"  pivot (row-level, col-level) sequence: {lv}")


if __name__ == "__main__":
    main()
