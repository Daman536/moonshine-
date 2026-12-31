"""
Step (1) of the continuant evaluation, corrected.

The previous script (gram_blocks.py) tested the WRONG Gram matrix: it formed
M^T M, which is singular whenever M is rectangular with more columns than rows
(e.g. A_k is k x (k+1), so A_k^T A_k is (k+1)x(k+1) of rank <= k and has
determinant 0).  The continuant recursion for a block-tridiagonal matrix with
ZERO diagonal blocks uses the OTHER product:

    D_t = -M_t M_t^T D_{t-2}      (M_t M_t^T is square of size = #rows of M_t)

This script therefore computes det(M_t M_t^T) for every block of B_n and
compares with the candidate closed forms

    det(A_k A_k^T) = det(C_k C_k^T) = det(Ct_k Ct_k^T) = det(D_k D_k^T) = 2^k

and then evaluates the continuant recursion exactly.

Conventions as in schur_correct.py: cells_of(n) = {(i,j): |2i+1|+|2j+1| <= 2n},
white = i+j even (rows), black = i+j odd (columns), entry +1 for horizontal
edges, -1 for a vertical edge whose lower endpoint is white.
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


def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]


def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]


def Ct_k(k):
    return [[(1 if (c == r or c == r + 1) else 0) for c in range(k + 1)]
            for r in range(k)]


def D_k(k):
    return [[(1 if c == r else (-1 if c == r - 1 else 0)) for c in range(k)]
            for r in range(k + 1)]


FAMILIES = [("A", A_k), ("C", C_k), ("Ct", Ct_k), ("D", D_k)]


def identify(M):
    for name, f in FAMILIES:
        for k in range(1, 14):
            if len(f(k)) == len(M) and len(f(k)[0]) == len(M[0]) and f(k) == M:
                return f"{name}_{k}"
    return "UNKNOWN"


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


def matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(len(Y)))
             for j in range(len(Y[0]))] for i in range(len(X))]


def transpose(X):
    return [list(r) for r in zip(*X)]


def blocks_of(n):
    """Return (levels, list of (t, M_t)) for the t = i+j grading of B_n."""
    B, white, black = biadjacency(n)
    levels = {}
    for c in white:
        levels.setdefault(c[0] + c[1], []).append(("W", c))
    for c in black:
        levels.setdefault(c[0] + c[1], []).append(("B", c))
    ts = sorted(levels)
    out = []
    for t in ts[:-1]:
        L, Ln = levels[t], levels[t + 1]
        M = [[0] * len(Ln) for _ in range(len(L))]
        for r, (cw, c) in enumerate(L):
            for cc, (cw2, c2) in enumerate(Ln):
                w, b = (c, c2) if cw == "W" else (c2, c)
                di, dj = b[0] - w[0], b[1] - w[1]
                if abs(di) + abs(dj) != 1:
                    continue
                s = 1
                if di == 0:
                    lower = w if w[1] < b[1] else b
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                M[r][cc] = s
        out.append((t, M))
    return B, ts, out


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    print("=== (B') det(M_t M_t^T) for every block, vs candidate 2^k ===")
    all_ok = True
    for n in range(1, nmax + 1):
        B, ts, bl = blocks_of(n)
        row = []
        for t, M in bl:
            fam = identify(M)
            k = int(fam.split("_")[1]) if fam != "UNKNOWN" else -1
            g = det(matmul(M, transpose(M)))
            ok = (g == 2 ** k)
            all_ok = all_ok and ok
            row.append(f"{fam}:det(MM^T)={g},2^k={2**k},ok={ok}")
        print(f"  n={n}: " + " | ".join(row))
    print(f"\n  ALL det(M_t M_t^T) = 2^k : {all_ok}")

    print("\n=== (C) continuant recursion D_t = -det(M_t M_t^T) D_(t-2) ===")
    all_match = True
    for n in range(1, nmax + 1):
        B, ts, bl = blocks_of(n)
        gs = [det(matmul(M, transpose(M))) for t, M in bl]
        D = {-1: 1, 0: 1}
        for idx, g in enumerate(gs):
            D[idx] = -g * D[idx - 2]
        last = len(gs) - 1
        d = det(B)
        target = 2 ** (n * (n + 1) // 2)
        ok = (abs(d) == target) and (abs(D[last]) == abs(d))
        all_match = all_match and ok
        print(f"  n={n}: g_t = {gs}")
        print(f"        D_{last} = {D[last]}   det B_n = {d}   "
              f"|det B_n| = {abs(d)}   2^(n(n+1)/2) = {target}   match={ok}")
    print(f"\n  CONTINUANT REPRODUCES |det B_n| for n=1..{nmax}: {all_match}")

    print("\n=== (D) product formula check: |det B_n| = prod_t 2^(k_t/2) ===")
    for n in range(1, nmax + 1):
        B, ts, bl = blocks_of(n)
        ks = [int(identify(M).split("_")[1]) for t, M in bl]
        prod = 1
        for k in ks:
            prod *= 2 ** k
        # each block contributes sqrt(2^k) to |det B_n|; product of all 2^k
        # over the 2n blocks equals (|det B_n|)^2
        d = det(B)
        print(f"  n={n}: k_t = {ks}   sum k_t = {sum(ks)}   "
              f"prod 2^k_t = {prod}   (det B_n)^2 = {d*d}   "
              f"equal={prod == d*d}   n(n+1) = {n*(n+1)}")


if __name__ == "__main__":
    main()
