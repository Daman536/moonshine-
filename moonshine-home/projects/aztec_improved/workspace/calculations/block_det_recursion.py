"""
Test whether the block-tridiagonal structure of K_n in the t-grading
yields a determinant recursion.

Verified block families (from print_blocks.py output):
  A_k : k x (k+1),  A[r][r] = -1, A[r][r+1] = +1
  C_k : (k+1) x k,  C[r][r] = +1, C[r+1][r] = +1
  D_k : (k+1) x k,  D[r][r] = +1, D[r+1][r] = -1

Odd  n: blocks  A_n, C_n, A_n, C_n, ...   (2n blocks, levels n,n+1,...,n)
Even n: blocks  C_n^T, D_n, C_n^T, D_n, ... (2n blocks, levels n,n+1,...,n)

We assemble the FULL square Kasteleyn matrix (both colour classes) and
compute |det| by exact Bareiss, comparing to 2^(n(n+1)/2).
Then we test candidate recursions for the determinant of the
block-tridiagonal matrix built from these families alone.
"""

import sys
from fractions import Fraction


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def kasteleyn_matrix(n):
    """Full signed bipartite adjacency matrix of AZ(n).
    White = cells with (i+j) even, Black = (i+j) odd.
    Sign: vertical edge whose lower endpoint is white gets -1."""
    cells = sorted(cells_of(n))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    M = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                s = 1
                if di == 0:  # vertical edge
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                M[widx[(i, j)]][bidx[nb]] = s
    return M, len(white), len(black)


def bareiss_det(M):
    """Exact integer determinant via Bareiss fraction-free elimination."""
    n = len(M)
    if n == 0:
        return 1
    A = [row[:] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    return sign * A[n - 1][n - 1]


def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]


def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]


def D_k(k):
    return [[(1 if c == r else (-1 if c == r - 1 else 0)) for c in range(k)]
            for r in range(k + 1)]


def transpose(M):
    return [list(r) for r in zip(*M)]


def assemble_blocks(n):
    """Build the block-tridiagonal matrix from the verified families."""
    if n % 2 == 1:
        fams = [A_k(n), C_k(n)]
    else:
        fams = [transpose(C_k(n)), D_k(n)]
    blocks = [fams[i % 2] for i in range(2 * n)]
    # level sizes: n, n+1, n, n+1, ..., n  (2n+1 levels)
    sizes = [n if i % 2 == 0 else n + 1 for i in range(2 * n + 1)]
    N = sum(sizes)
    M = [[0] * N for _ in range(N)]
    off = [0]
    for s in sizes:
        off.append(off[-1] + s)
    for b, B in enumerate(blocks):
        r0, c0 = off[b], off[b + 1]
        for i, row in enumerate(B):
            for j, v in enumerate(row):
                if v:
                    M[r0 + i][c0 + j] = v
    return M, sizes


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("=== Full Kasteleyn determinant vs 2^(n(n+1)/2) ===")
    print(f"{'n':>3} {'whites':>7} {'blacks':>7} {'|det K_n|':>22} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        M, nw, nb = kasteleyn_matrix(n)
        if nw != nb:
            print(f"{n:>3} {nw:>7} {nb:>7}   (non-square, det undefined)")
            continue
        d = abs(bareiss_det(M))
        target = 2 ** (n * (n + 1) // 2)
        print(f"{n:>3} {nw:>7} {nb:>7} {d:>22} {target:>22} {str(d == target):>6}")

    print()
    print("=== Block-tridiagonal assembly from families A/C or C^T/D ===")
    print(f"{'n':>3} {'N':>4} {'|det(assembly)|':>22} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        M, sizes = assemble_blocks(n)
        N = len(M)
        d = abs(bareiss_det(M))
        target = 2 ** (n * (n + 1) // 2)
        print(f"{n:>3} {N:>4} {d:>22} {target:>22} {str(d == target):>6}")


if __name__ == "__main__":
    main()
