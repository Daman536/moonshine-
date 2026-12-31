"""
lemma4_v14_probe.py

DIAGNOSTIC PROBE after the Gram route was refuted.

Established (real run of lemma4_v13_gram.py, n=1..8):
  * Lemma 4a tensor form  B_n = U(x)M + L(x)P  with M = Uc-Lc, P = Uc+Lc
    is CORRECT for n = 1..8 (panel B).
  * B_n^T B_n != 2I and B_n B_n^T != 2I for n >= 2 (panels A, D, E).
    => the naive Gram route is DEAD.

This script probes for the structure that actually governs det B_n:

  (A) leading principal minors of B_n under several cell orderings.
      If some ordering gives minors 1,1,...,1,2,4,8,... then an explicit
      LU / elimination proof is available.
  (B) the exact LU pivots (partial pivoting) under the (a,c) ordering.
  (C) B_n^T B_n - 2I : what is it?
  (D) the polynomial ("generating function in c") reformulation:
        Y_a(z) = (1+z) W_a(z) + (1-z) W_{a+1}(z),  a = 0..p-1
      with W_a of degree <= p-1 and Y_a of degree <= p.  Check it reproduces
      B_n exactly, and compute the determinant of that block-bidiagonal
      polynomial map.

All arithmetic exact (integers / Fractions).  No floating point.
"""

import sys
from fractions import Fraction


# ------------------------------------------------------------------ geometry
def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def sign_of(i, j, di, dj):
    if di != 0:
        return 1
    lower = (i, j) if j < j + dj else (i, j + dj)
    return -1 if (lower[0] + lower[1]) % 2 == 0 else 1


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
                B[widx[(i, j)]][bidx[nb]] = sign_of(i, j, di, dj)
    return B, white, black


def ac_of(cell):
    """white cell (i,j) -> (a,c) with i=a+c, j=a-c."""
    i, j = cell
    return ((i + j) // 2, (i - j) // 2)


def bd_of(cell):
    """black cell (i,j) -> (b,d) with i=b+d+1, j=b-d."""
    i, j = cell
    return ((i + j - 1) // 2, (i - j - 1) // 2)


# ------------------------------------------------------- exact linear algebra
def bareiss_det(M):
    n = len(M)
    if n == 0:
        return 1
    if n != len(M[0]):
        raise ValueError(f"det of non-square {n}x{len(M[0])}")
    A = [[int(x) for x in row] for row in M]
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


def transpose(M):
    if not M:
        return []
    return [[M[i][j] for i in range(len(M))] for j in range(len(M[0]))]


def matmul(X, Y):
    if not X or not Y:
        return []
    r, k, c = len(X), len(Y), len(Y[0])
    out = [[0] * c for _ in range(r)]
    for i in range(r):
        for t in range(k):
            x = X[i][t]
            if x:
                for j in range(c):
                    if Y[t][j]:
                        out[i][j] += x * Y[t][j]
    return out


def reorder(B, white, black, key):
    """Return B with rows sorted by key(white cell), cols by key(black cell)."""
    wr = sorted(range(len(white)), key=lambda k: key(white[k]))
    bc = sorted(range(len(black)), key=lambda k: key(black[k]))
    return [[B[r][c] for c in bc] for r in wr]


# --------------------------------------------------------------------- main
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5

    print("=" * 78)
    print("PROBE: structure of B_n after the Gram route was refuted")
    print("=" * 78, flush=True)

    # ---------------------------------------------------------------- panel A
    print("\n--- (A) leading principal minors under several orderings ---")
    orderings = {
        "(a,c)": lambda cell: (ac_of(cell) if (cell[0] + cell[1]) % 2 == 0
                               else bd_of(cell)),
        "(c,a)": lambda cell: (ac_of(cell)[::-1] if (cell[0] + cell[1]) % 2 == 0
                               else bd_of(cell)[::-1]),
        "(i,j)": lambda cell: cell,
        "(j,i)": lambda cell: (cell[1], cell[0]),
        "(t,s)": lambda cell: (cell[0] + cell[1], cell[0] - cell[1]),
        "(s,t)": lambda cell: (cell[0] - cell[1], cell[0] + cell[1]),
    }
    for name, key in orderings.items():
        print(f"\n  ordering {name}:")
        for n in range(1, nmax + 1):
            B, w, b = biadjacency(n)
            M = reorder(B, w, b, key)
            N = len(M)
            minors = []
            for k in range(1, N + 1):
                sub = [row[:k] for row in M[:k]]
                minors.append(bareiss_det(sub))
            nz = all(x != 0 for x in minors)
            print(f"    n={n:>2} (N={N:>2}): all nonzero = {nz}")
            print(f"          minors = {minors}")

    # ---------------------------------------------------------------- panel B
    print("\n--- (B) exact LU pivots (partial pivoting), (a,c) ordering ---")
    for n in range(1, nmax + 1):
        B, w, b = biadjacency(n)
        key = orderings["(a,c)"]
        M = reorder(B, w, b, key)
        N = len(M)
        A = [[Fraction(x) for x in row] for row in M]
        piv = []
        sign = 1
        ok = True
        for k in range(N):
            p = None
            for r in range(k, N):
                if A[r][k] != 0:
                    p = r
                    break
            if p is None:
                ok = False
                break
            if p != k:
                A[k], A[p] = A[p], A[k]
                sign = -sign
            piv.append(A[k][k])
            for i in range(k + 1, N):
                f = A[i][k] / A[k][k]
                if f:
                    for j in range(k, N):
                        A[i][j] -= f * A[k][j]
        print(f"  n={n:>2}: pivots = {[str(x) for x in piv]}")
        print(f"        all integral = "
              f"{all(x.denominator == 1 for x in piv)}   "
              f"prod = {sign * __import__('math').prod(piv) if ok else 'n/a'}")

    # ---------------------------------------------------------------- panel C
    print("\n--- (C) B_n^T B_n - 2I : what is it? ---")
    for n in range(1, min(nmax, 4) + 1):
        B, _, _ = biadjacency(n)
        G = matmul(transpose(B), B)
        N = len(G)
        D = [[G[i][j] - (2 if i == j else 0) for j in range(N)]
             for i in range(N)]
        nz = sum(1 for i in range(N) for j in range(N) if D[i][j] != 0)
        vals = sorted({D[i][j] for i in range(N) for j in range(N)})
        print(f"  n={n:>2}: N={N:>2}  #nonzero(B^TB-2I) = {nz:>3}  "
              f"values = {vals}")
        if n <= 2:
            print("        matrix B^TB - 2I:")
            for row in D:
                print("          ", row)

    # ---------------------------------------------------------------- panel D
    print("\n--- (D) polynomial reformulation  Y_a(z) = (1+z)W_a + (1-z)W_{a+1} ---")
    print("        (a = 0..p-1 ; W_a has degree <= p-1 ; Y_a has degree <= p)")
    for n in range(1, nmax + 1):
        B, w, b = biadjacency(n)
        # index sets
        A = sorted({ac_of(c)[0] for c in w})
        C = sorted({ac_of(c)[1] for c in w})
        Bs = sorted({bd_of(c)[0] for c in b})
        D = sorted({bd_of(c)[1] for c in b})
        p, q = len(A), len(C)
        # build the polynomial map matrix: rows (a, i) with a=0..p-1, i=0..p
        # cols (a', j) with a'=0..p, j=0..p-1
        rows = [(a, i) for a in range(p) for i in range(p + 1)]
        cols = [(ap, j) for ap in range(p + 1) for j in range(p)]
        M = [[0] * len(cols) for _ in rows]
        cidx = {c: k for k, c in enumerate(cols)}
        for (a, i) in rows:
            # Y_a[i] = sum_j [ (1+z)W_a ]_i + [ (1-z)W_{a+1} ]_i
            # (1+z)W_a : coeff i = W_a[i] + W_a[i-1]
            for j, coef in ((i, 1), (i - 1, 1)):
                if 0 <= j <= p - 1:
                    M[rows.index((a, i))][cidx[(a, j)]] += coef
            # (1-z)W_{a+1} : coeff i = W_{a+1}[i] - W_{a+1}[i-1]
            for j, coef in ((i, 1), (i - 1, -1)):
                if 0 <= j <= p - 1:
                    M[rows.index((a, i))][cidx[(a + 1, j)]] += coef
        d = bareiss_det(M)
        # compare with the geometric B_n reordered to (a,c)x(b,d)
        key = orderings["(a,c)"]
        Bg = reorder(B, w, b, key)
        same = (M == Bg)
        print(f"  n={n:>2}: p={p} q={q}  poly-map == B_n(a,c)x(b,d): {same}"
              f"   det = {d}   |det| = {abs(d)}   2^(n(n+1)/2) = "
              f"{2**(n*(n+1)//2)}")

    print("\n" + "=" * 78)


if __name__ == "__main__":
    main()
