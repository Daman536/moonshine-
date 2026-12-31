"""
Lemma 4 mechanism search: RING grading of the Aztec diamond.  (v2)

Fixes: Fraction has no '>24' format spec -> use str().

Established by ring_mechanism.py v1 (real run):
  (R1) AZ(n) = disjoint union of Ring_1..Ring_n,  Ring_k = {|2i+1|+|2j+1| = 2k}
  (R2) |Ring_k| = 4k with exactly 2k WHITE and 2k BLACK cells   [CONFIRMED]
  (R3) no edge joins Ring_j to Ring_k with |j-k| >= 2            [CONFIRMED]
  (R3') there ARE 4n intra-ring edges (4 per ring, at the 4 corners)
        -> B_n is block tridiagonal in the ring grading WITH nonzero
           square diagonal blocks F_k of size 2k x 2k.

Because the diagonal blocks are SQUARE, the "strip the outer boundary"
elimination is legal in this grading (it was illegal in the level grading).

    B_n = [[ M , P ],
           [ Q , F ]]      M = B_n[rings 1..n-1]  (should equal B_{n-1})
                           F = F_n = B_n[ring n, ring n]   (2n x 2n)

    det B_n = det M * det S_n ,   S_n = F - Q M^{-1} P.

Lemma 4  <=>  det S_n = +- 2^n.

This script computes S_n exactly over Q for n = 2..6, prints it, and reports
det S_n.  It also tests whether S_n has a recognisable shape (triangular?
constant diagonal? banded?).
"""

import sys
from fractions import Fraction


# ------------------------------------------------------------------ region --
def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def ring_of(c):
    i, j = c
    return (abs(2 * i + 1) + abs(2 * j + 1)) // 2


def biadjacency(n):
    """B_n: rows = white cells (i+j even), cols = black cells (i+j odd)."""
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
                if di == 0:                      # horizontal edge
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                B[widx[(i, j)]][bidx[nb]] = s
    return B, white, black


# ------------------------------------------------------------- linear alg ---
def det(M):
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
            if f != 0:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    d = Fraction(sign)
    for k in range(n):
        d *= A[k][k]
    return d


def inverse(M):
    n = len(M)
    A = [[Fraction(x) for x in row] +
         [Fraction(1) if i == j else Fraction(0) for j in range(n)]
         for i, row in enumerate(M)]
    for k in range(n):
        piv = None
        for r in range(k, n):
            if A[r][k] != 0:
                piv = r
                break
        if piv is None:
            return None
        A[k], A[piv] = A[piv], A[k]
        pv = A[k][k]
        A[k] = [x / pv for x in A[k]]
        for i in range(n):
            if i != k and A[i][k] != 0:
                f = A[i][k]
                A[i] = [a - f * b for a, b in zip(A[i], A[k])]
    return [row[n:] for row in A]


def matmul(A, B):
    if not A or not B:
        return []
    m, k, nn = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(nn)]
            for i in range(m)]


def sub(M, rows, cols):
    return [[M[r][c] for c in cols] for r in rows]


def show(M, label, maxn=14):
    print(f"        {label} ({len(M)}x{len(M[0]) if M else 0}) =")
    for row in M:
        print("           ", " ".join(f"{str(x):>5}" for x in row[:maxn]))


# -------------------------------------------------------------------- main --
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("RING grading of AZ(n): mechanism for det B_n / det B_{n-1}")
    print("=" * 72)

    data = {n: biadjacency(n) for n in range(1, nmax + 1)}

    # ---------------------------------------------------------------- (C) --
    print("\n=== (C) determinants of the signed biadjacency matrix ===")
    dets = {0: Fraction(1)}
    for n in range(1, nmax + 1):
        dets[n] = det(data[n][0])
    for n in range(1, nmax + 1):
        d = dets[n]
        tgt = 2 ** (n * (n + 1) // 2)
        print(f"  n={n}: det B_n = {str(d):>26}   |det B_n| = {str(abs(d)):>26}"
              f"   2^(n(n+1)/2) = {tgt:>26}   match={abs(d) == tgt}")
    print("\n  ratio det B_n / det B_(n-1):")
    for n in range(1, nmax + 1):
        r = dets[n] / dets[n - 1]
        print(f"    n={n}: {str(r):>8}   2^n = {2**n:>6}   ratio/2^n = {r / 2**n}")

    # ---------------------------------------------------------------- (D) --
    print("\n=== (D) Schur complement of the inner diamond ===")
    print("    S_n = F_n - Q_n B_(n-1)^{-1} P_n ;   det B_n = det B_(n-1) * det S_n")
    for n in range(2, nmax + 1):
        B, white, black = data[n]
        rw = [ring_of(c) for c in white]
        rb = [ring_of(c) for c in black]
        iw = [k for k in range(len(white)) if rw[k] <= n - 1]
        ib = [k for k in range(len(black)) if rb[k] <= n - 1]
        ow = [k for k in range(len(white)) if rw[k] == n]
        ob = [k for k in range(len(black)) if rb[k] == n]

        M = sub(B, iw, ib)
        P = sub(B, iw, ob)
        Q = sub(B, ow, ib)
        F = sub(B, ow, ob)

        same = (M == data[n - 1][0])
        Minv = inverse(M)
        S = [[Fraction(F[i][j]) - matmul(matmul(Q, Minv), P)[i][j]
              for j in range(len(F[0]))] for i in range(len(F))]
        dS, dF, dB, dM = det(S), det(F), det(B), det(M)

        print(f"\n  n={n}:  inner {len(iw)}x{len(ib)},  ring n {len(ow)}x{len(ob)}")
        print(f"        (D1) M == B_(n-1) exactly: {same}")
        print(f"        det M = {dM},  det B_n = {dB},  det F_n = {dF}")
        print(f"        det S_n = {dS}    |det S_n| == 2^n = {2**n}: "
              f"{abs(dS) == 2**n}")
        print(f"        det B_n == det M * det S_n: {dB == dM * dS}")
        if n <= 4:
            show(S, "S_n")
            # shape diagnostics
            diag = [S[i][i] for i in range(len(S))]
            print(f"        diagonal of S_n: {[str(x) for x in diag]}")
            upper = all(S[i][j] == 0 for i in range(len(S))
                        for j in range(len(S)) if i > j)
            lower = all(S[i][j] == 0 for i in range(len(S))
                        for j in range(len(S)) if i < j)
            print(f"        upper triangular: {upper}   lower triangular: {lower}")

    # ---------------------------------------------------------------- (E) --
    print("\n=== (E) summary ===")
    print(f"  det B_n == 2^n det B_(n-1) for n=1..{nmax}: "
          f"{all(dets[n] == 2**n * dets[n-1] for n in range(1, nmax+1))}")
    print(f"  |det B_n| == 2^(n(n+1)/2) for n=1..{nmax}: "
          f"{all(abs(dets[n]) == 2**(n*(n+1)//2) for n in range(1, nmax+1))}")


if __name__ == "__main__":
    main()
