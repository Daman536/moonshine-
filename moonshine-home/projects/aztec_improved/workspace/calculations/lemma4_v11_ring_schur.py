"""
lemma4_v11_ring_schur.py

Route under test: RING / SCHUR-COMPLEMENT proof of Lemma 4,
    |det B_n| = 2^n |det B_{n-1}| .

Cells of AZ(n):  (i,j) with |2i+1| + |2j+1| <= 2n .
Inner diamond:   AZ(n-1) = { |2i+1|+|2j+1| <= 2n-2 }.
Outer ring:      R = AZ(n) \\ AZ(n-1) = { |2i+1|+|2j+1| = 2n }.

|R| = 4n, and since |2i+1|+|2j+1| is always even, the ring is exactly the
outermost layer.  Colours alternate around the ring, so R contains 2n white
and 2n black cells.  This is the crucial point that the earlier scripts
(schur_two_level.py, schur_correct.py) missed: a single *level* is
rectangular, but the *ring* is square.

Splitting rows (white) and columns (black) accordingly,

    B_n = [[ A , P ],
           [ Q , S ]]

with A = B_n[W_inner, B_inner], P: W_inner x B_R, Q: W_R x B_inner,
S: W_R x B_R.

If A == B_{n-1} (i.e. the Kasteleyn signing restricts to the inner diamond
-- CHECKED below, not assumed) and A is invertible, then

    det B_n = det B_{n-1} * det( S - Q A^{-1} P ),

so Lemma 4 is EQUIVALENT to

    det( S - Q B_{n-1}^{-1} P ) = +- 2^n .

This script computes that 2n x 2n Schur complement in exact rational
arithmetic for n = 2..8, reports its determinant and sign, and prints the
matrix itself for small n so its structure can be inspected.

Everything is exact (fractions.Fraction); no floating point anywhere.
"""

import sys
from fractions import Fraction


# ----------------------------------------------------------------------
# geometry
# ----------------------------------------------------------------------

def cells_of(n):
    """Cells of AZ(n)."""
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def ring_of(n):
    """Outer ring AZ(n) \\ AZ(n-1)."""
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) == 2 * n}


# ----------------------------------------------------------------------
# Kasteleyn signing (the one used throughout the project)
# ----------------------------------------------------------------------

def sign_of(i, j, di, dj):
    """Vertical edges +1; horizontal edges -1 iff the lower cell is white."""
    if di != 0:
        return 1
    lower = (i, j) if j < j + dj else (i, j + dj)
    return -1 if (lower[0] + lower[1]) % 2 == 0 else 1


def biadjacency(n, cells=None):
    if cells is None:
        cells = cells_of(n)
    cells = sorted(cells)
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


# ----------------------------------------------------------------------
# exact linear algebra
# ----------------------------------------------------------------------

def det_frac(M):
    """Exact determinant by Gaussian elimination over Q."""
    n = len(M)
    if n == 0:
        return Fraction(1)
    A = [[Fraction(x) for x in row] for row in M]
    sign = 1
    for k in range(n):
        piv = None
        for r in range(k, n):
            if A[r][k] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        pv = A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] / pv
            if f:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    d = Fraction(sign)
    for k in range(n):
        d *= A[k][k]
    return d


def solve_frac(A, B):
    """Solve A X = B exactly (A square, invertible).  B is m x k."""
    m = len(A)
    k = len(B[0]) if B and B[0] is not None else 0
    M = [[Fraction(A[i][j]) for j in range(m)] +
         [Fraction(B[i][j]) for j in range(k)] for i in range(m)]
    for c in range(m):
        piv = None
        for r in range(c, m):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular matrix in solve_frac")
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        for j in range(c, m + k):
            M[c][j] /= pv
        for r in range(m):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                for j in range(c, m + k):
                    M[r][j] -= f * M[c][j]
    return [[M[i][m + j] for j in range(k)] for i in range(m)]


def mat_str(M, width=8):
    out = []
    for row in M:
        cells = []
        for x in row:
            f = Fraction(x)
            s = str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"
            cells.append(s.rjust(width))
        out.append("  [" + " ".join(cells) + "]")
    return "\n".join(out)


# ----------------------------------------------------------------------
# main
# ----------------------------------------------------------------------

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8

    print("=" * 78)
    print("LEMMA 4 via RING / SCHUR COMPLEMENT   (exact rational arithmetic)")
    print("=" * 78, flush=True)

    # ---- determinants of B_n -------------------------------------------
    dets = {0: 1}
    for n in range(1, nmax + 1):
        B, w, b = biadjacency(n)
        dets[n] = det_frac(B)

    print("\n--- (0) determinants and ratios ---")
    for n in range(1, nmax + 1):
        r = Fraction(dets[n], dets[n - 1])
        ok = abs(dets[n]) == 2 ** (n * (n + 1) // 2)
        print(f"  n={n:>2}  det B_n = {str(dets[n]):>26}   "
              f"ratio = {str(r):>8}   |det|==2^(n(n+1)/2): {ok}")

    # ---- ring sizes ----------------------------------------------------
    print("\n--- (1) ring sizes (must be 2n white / 2n black) ---")
    for n in range(1, nmax + 1):
        R = ring_of(n)
        wR = sum(1 for c in R if (c[0] + c[1]) % 2 == 0)
        bR = len(R) - wR
        print(f"  n={n:>2}: |R| = {len(R):>3}  white = {wR:>3}  black = {bR:>3}  "
              f"square = {wR == bR == 2 * n}")

    # ---- restriction hypothesis ---------------------------------------
    print("\n--- (2) restriction hypothesis: B_n[inner,inner] == B_{n-1} ---")
    for n in range(2, nmax + 1):
        Bn, wn, bn = biadjacency(n)
        Bm, wm, bm = biadjacency(n - 1)
        sw, sb = set(wm), set(bm)
        iw = [k for k, c in enumerate(wn) if c in sw]
        ib = [k for k, c in enumerate(bn) if c in sb]
        sub = [[Bn[r][c] for c in ib] for r in iw]
        print(f"  n={n:>2}: block {len(iw)}x{len(ib)} vs B_(n-1) "
              f"{len(wm)}x{len(bm)}   EQUAL = {sub == Bm}")

    # ---- the Schur complement -----------------------------------------
    print("\n--- (3) ring Schur complement  det(S - Q B_(n-1)^-1 P) ---")
    print(f"  {'n':>3} {'ring':>7} {'det(Schur)':>14} {'|.|==2^n':>9} "
          f"{'sign':>6} {'detBn/detBn-1':>16}")
    schur_data = {}
    for n in range(2, nmax + 1):
        Bn, wn, bn = biadjacency(n)
        inner = cells_of(n - 1)
        iw = [k for k, c in enumerate(wn) if c in inner]
        rw = [k for k, c in enumerate(wn) if c not in inner]
        ib = [k for k, c in enumerate(bn) if c in inner]
        rb = [k for k, c in enumerate(bn) if c not in inner]

        A = [[Bn[r][c] for c in ib] for r in iw]
        P = [[Bn[r][c] for c in rb] for r in iw]
        Q = [[Bn[r][c] for c in ib] for r in rw]
        S = [[Bn[r][c] for c in rb] for r in rw]

        X = solve_frac(A, P)                       # X = A^{-1} P
        QX = [[sum(Fraction(Q[i][k]) * X[k][j] for k in range(len(X)))
               for j in range(len(X[0]))] for i in range(len(Q))]
        Sch = [[Fraction(S[i][j]) - QX[i][j] for j in range(len(S[0]))]
               for i in range(len(S))]
        d = det_frac(Sch)
        schur_data[n] = Sch
        ratio = Fraction(dets[n], dets[n - 1])
        print(f"  {n:>3} {len(rw):>3}x{len(rb):<3} {str(d):>14} "
              f"{str(abs(d) == 2 ** n):>9} {str(d > 0):>6} {str(ratio):>16}")

    # ---- structure of the Schur complement for small n -----------------
    for n in (2, 3, 4):
        if n in schur_data:
            print(f"\n--- (4) Schur complement matrix, n={n} "
                  f"({len(schur_data[n])}x{len(schur_data[n][0])}) ---")
            print(mat_str(schur_data[n]))

    # ---- is the Schur complement integral? -----------------------------
    print("\n--- (5) integrality of the Schur complement ---")
    for n in sorted(schur_data):
        allint = all(Fraction(x).denominator == 1
                     for row in schur_data[n] for x in row)
        dens = sorted({Fraction(x).denominator for row in schur_data[n]
                       for x in row})
        print(f"  n={n:>2}: all integer entries = {allint}   denominators seen = {dens}")

    print("\n" + "=" * 78)
    print("SUMMARY")
    print("=" * 78)
    ok_all = all(abs(dets[n]) == 2 ** (n * (n + 1) // 2)
                 for n in range(1, nmax + 1))
    print(f"  |det B_n| = 2^(n(n+1)/2) for n=1..{nmax}: {ok_all}")
    print("  If column (3) shows |det(Schur)| == 2^n for every n, then the")
    print("  ring/Schur route is a valid reduction of Lemma 4 to a statement")
    print("  about a 2n x 2n matrix -- and that statement is the thing to prove.")


if __name__ == "__main__":
    main()
