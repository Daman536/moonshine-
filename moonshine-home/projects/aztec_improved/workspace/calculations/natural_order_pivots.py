"""
Pivot structure of B_n under the NATURAL level ordering (no pivoting).

Rows ordered by level t = i+j ascending (white cells, t even),
columns ordered by level t = i+j ascending (black cells, t odd).
Within a level, cells ordered by i ascending.

We run plain Gaussian elimination (no row/column swaps) and record:
  - the pivot value at each step,
  - whether a zero pivot occurs (which would force a swap),
  - the level of the pivot row and pivot column,
  - the product of pivots vs det B_n.

Also we print the block structure of B_n in the level grading:
block (row-level t, col-level s) = the submatrix, and we report which
blocks are nonzero and their ranks.
"""

import sys
from fractions import Fraction


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def signed_biadjacency(n):
    cells = cells_of(n)
    white = sorted([c for c in cells if (c[0] + c[1]) % 2 == 0],
                   key=lambda c: (c[0] + c[1], c[0]))
    black = sorted([c for c in cells if (c[0] + c[1]) % 2 == 1],
                   key=lambda c: (c[0] + c[1], c[0]))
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


def plain_elimination(M):
    """Gaussian elimination with NO pivoting. Returns (pivots, ok, zero_at)."""
    m = len(M)
    A = [[Fraction(x) for x in M[i]] for i in range(m)]
    pivots = []
    for k in range(m):
        p = A[k][k]
        pivots.append(p)
        if p == 0:
            return pivots, False, k
        for i in range(k + 1, m):
            if A[i][k] != 0:
                f = A[i][k] / p
                for j in range(k, m):
                    A[i][j] -= f * A[k][j]
    return pivots, True, None


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("Natural level ordering: block structure and no-pivot elimination")
    print("=" * 72)
    for n in range(1, nmax + 1):
        B, white, black = signed_biadjacency(n)
        m = len(B)
        print(f"\n--- n = {n}  (size {m}) ---")
        # level decomposition
        rlev = {}
        for k, c in enumerate(white):
            rlev.setdefault(c[0] + c[1], []).append(k)
        clev = {}
        for k, c in enumerate(black):
            clev.setdefault(c[0] + c[1], []).append(k)
        rt = sorted(rlev)
        ct = sorted(clev)
        print(f"  row levels (white, t even): {[(t, len(rlev[t])) for t in rt]}")
        print(f"  col levels (black, t odd):  {[(t, len(clev[t])) for t in ct]}")
        # nonzero blocks
        nz = []
        for t in rt:
            for s in ct:
                cnt = 0
                for i in rlev[t]:
                    for j in clev[s]:
                        if B[i][j] != 0:
                            cnt += 1
                if cnt:
                    nz.append((t, s, cnt))
        print(f"  nonzero blocks (row-level, col-level, #entries): {nz}")
        piv, ok, zero_at = plain_elimination(B)
        prod = Fraction(1)
        for p in piv:
            prod *= p
        print(f"  no-pivot elimination completed: {ok}"
              + ("" if ok else f"  (zero pivot at step {zero_at})"))
        print(f"  pivots: {[str(p) for p in piv]}")
        print(f"  prod(pivots) = {prod}")
        if ok:
            print(f"  |prod| = {abs(prod)}   2^(n(n+1)/2) = {2 ** (n * (n + 1) // 2)}"
                  f"   match={abs(prod) == 2 ** (n * (n + 1) // 2)}")


if __name__ == "__main__":
    main()
