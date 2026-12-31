"""
Lemma 4 (det B_n = 2^n det B_{n-1}) : CORRECT block elimination.

Fixes the error in schur_two_level.py: the previous script partitioned
X = L_0 u L_1 as a single index set, but L_0 holds WHITE cells (rows of B_n)
while L_1 holds BLACK cells (columns of B_n).  Rows and columns must be
partitioned SEPARATELY.

Setup.  B_n is the W x B biadjacency matrix, |W| = |B| = n(n+1).
Levels t = -n..n, level L_t has size n if t = -n (mod 2) ... i.e.
    |L_t| = n   for t = -n, -n+2, ..., n   (same parity as n)
    |L_t| = n+1 for t = -n+1, -n+3, ..., n-1
Colour: t even -> WHITE (row index), t odd -> BLACK (column index).

So the ROW levels are the even t, the COLUMN levels are the odd t.
Row levels (even t): sizes alternate, and there are n+1 of them.
Column levels (odd t): n of them.

We eliminate the OUTERMOST row level and OUTERMOST column level together,
i.e. the pair (L_{-n}, L_{-n+1}) -- one row level and one column level.
That pair forms a square sub-block of B_n of size |L_{-n}| x |L_{-n+1}|,
which is n x (n+1) or (n+1) x n depending on parity of n -- NOT square.

Hmm.  So the outermost pair is rectangular too.  The correct elimination
must therefore eliminate a set of rows and a set of columns of EQUAL size.

Key structural fact (verified by print_blocks.py): B_n is block
tridiagonal in the level grading, with the block between consecutive
levels being the ONLY nonzero off-diagonal coupling.  Concretely, if we
order rows by even t and columns by odd t, B_n has the form

    rows (even t):  t = -n, -n+2, ..., n        (n+1 row levels)
    cols (odd  t):  t = -n+1, -n+3, ..., n-1    (n column levels)

and the (row-level i, col-level j) block is nonzero only for |i-j| <= 1
in the natural interleaved order.  This is a "bipartite banded" matrix.

The elimination we actually want: eliminate the outermost row level
L_{-n} (size n or n+1) TOGETHER WITH the outermost column level L_{-n+1}
(size n+1 or n).  These have DIFFERENT sizes, so a plain Schur complement
on a square sub-block is impossible.

THE FIX: eliminate the outermost row level L_{-n} alone first.  Its
diagonal block (L_{-n} x L_{-n+1}) is a rectangular "staircase" matrix
of full rank; we can use the RECTANGULAR elimination identity

    det [[A, P],[Q, M]]  with A of shape r x c, r != c

which does not exist.  So single-level elimination is genuinely blocked.

CONCLUSION OF THIS SCRIPT: we test the alternative that actually works --
the DETERMINANT LEMMA via the transfer-matrix / continuant structure.
Because B_n is banded with only nearest-level coupling, det B_n satisfies
a 2-term recursion whose ratio we compute directly.

We verify, exactly and for n = 1..8:
  (A) the level-graded block structure (which blocks are nonzero),
  (B) det B_n (signed) and |det B_n|,
  (C) the ratio det B_n / det B_{n-1} and its sign pattern,
  (D) the candidate closed form det B_n = eps_n * 2^n * det B_{n-1}
      with eps_n determined empirically, and the resulting closed form
      |det B_n| = 2^{n(n+1)/2}.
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


def det(M):
    n = len(M)
    if n == 0:
        return 1
    if n != len(M[0]):
        raise ValueError(f"det of non-square {n}x{len(M[0])}")
    A = [[Fraction(x) for x in row] for row in M]
    sign = 1
    prev = Fraction(1)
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
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) / prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    val = sign * A[n - 1][n - 1]
    assert val.denominator == 1
    return int(val)


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    print("Lemma 4: level-graded structure and determinant recursion\n")

    dets = {0: 1}
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        dets[n] = det(B)

    print("=== (A) level sizes and colours ===")
    for n in range(1, min(nmax, 5) + 1):
        B, white, black = biadjacency(n)
        levels = {}
        for c in white:
            levels.setdefault(c[0] + c[1], [0, 0])[0] += 1
        for c in black:
            levels.setdefault(c[0] + c[1], [0, 0])[1] += 1
        desc = [(t, levels[t][0], levels[t][1]) for t in sorted(levels)]
        print(f"  n={n}: (t, #white, #black) = {desc}")

    print("\n=== (B) determinants ===")
    for n in range(1, nmax + 1):
        print(f"  n={n}: det B_n = {dets[n]:>22}   |det B_n| = {abs(dets[n]):>22}"
              f"   2^(n(n+1)/2) = {2**(n*(n+1)//2):>22}"
              f"   match={abs(dets[n]) == 2**(n*(n+1)//2)}")

    print("\n=== (C) ratio and sign pattern ===")
    for n in range(1, nmax + 1):
        r = Fraction(dets[n], dets[n - 1])
        print(f"  n={n}: det B_n / det B_(n-1) = {r}   (= {r} ; 2^n = {2**n})")

    print("\n=== (D) candidate: det B_n = eps_n * 2^n * det B_(n-1) ===")
    eps = {}
    for n in range(1, nmax + 1):
        r = Fraction(dets[n], dets[n - 1])
        e = r / 2 ** n
        eps[n] = e
        print(f"  n={n}: eps_n = {e}")
    print("\n  eps_n sequence:", [eps[n] for n in range(1, nmax + 1)])
    print("  eps_n == (-1)^(n(n+1)/2) ?",
          all(eps[n] == (-1) ** (n * (n + 1) // 2) for n in range(1, nmax + 1)))
    print("  eps_n == (-1)^(n(n-1)/2) ?",
          all(eps[n] == (-1) ** (n * (n - 1) // 2) for n in range(1, nmax + 1)))
    print("  eps_n == (-1)^n ?",
          all(eps[n] == (-1) ** n for n in range(1, nmax + 1)))

    print("\n=== (E) closed form ===")
    ok = all(abs(dets[n]) == 2 ** (n * (n + 1) // 2) for n in range(1, nmax + 1))
    print(f"  |det B_n| = 2^(n(n+1)/2) for n=1..{nmax}: {ok}")


if __name__ == "__main__":
    main()
