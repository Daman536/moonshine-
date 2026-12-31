"""
Step (1) of the continuant evaluation: closed form of det(B_k^T B_k) for the
actual off-diagonal blocks of the Kasteleyn biadjacency matrix B_n of AZ(n).

Conventions (identical to schur_correct.py / print_blocks.py):
  cells_of(n) = {(i,j) : |2i+1| + |2j+1| <= 2n}
  white = cells with i+j even  (rows of B_n)
  black = cells with i+j odd   (columns of B_n)
  entry of B_n at (white w, black b) = +1 if w,b are grid neighbours and the
  edge is horizontal, -1 if the edge is vertical and its lower endpoint is
  white, 0 otherwise.

Grading t = i+j.  Every grid edge changes t by exactly 1, so B_n is block
tridiagonal in t: the only nonzero blocks are between consecutive levels.
Level L_t is monochromatic (t even -> white, t odd -> black).

This script:
  (A) prints, for n = 1..6, the level sizes and the verbatim blocks
      M_t = B_n[L_t, L_{t+1}], and identifies each block with one of the
      four families
        A_k  (k x (k+1)):  -1 on the diagonal, +1 on the superdiagonal
        C_k  ((k+1) x k):  +1 on the diagonal, +1 on the subdiagonal
        Ct_k (k x (k+1)):  +1 on the diagonal, +1 on the superdiagonal
        D_k  ((k+1) x k):  +1 on the diagonal, -1 on the subdiagonal
  (B) computes det(M_t^T M_t) exactly for every block and every n, and
      compares with the candidate closed forms
        det(A_k^T A_k) = det(C_k^T C_k) = det(Ct_k^T Ct_k) = det(D_k^T D_k)
                      = 2^k
  (C) verifies the continuant recursion
        D_{-1} = 1, D_0 = 1, D_t = -det(M_t^T M_t) * D_{t-2}
      reproduces |det B_n| for n = 1..8, and prints the resulting closed form.
"""

import sys
from fractions import Fraction


# ---------------------------------------------------------------- region ----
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
                if di == 0:                      # vertical edge
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                B[widx[(i, j)]][bidx[nb]] = s
    return B, white, black


# ------------------------------------------------------------- families ----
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
        for k in range(1, 12):
            if len(f(k)) == len(M) and len(f(k)[0]) == len(M[0]) and f(k) == M:
                return f"{name}_{k}"
    return "UNKNOWN"


# ------------------------------------------------------------ linear alg ----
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


# ------------------------------------------------------------------ main ----
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("=== (A) level sizes and verbatim blocks M_t = B_n[L_t, L_(t+1)] ===")
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        levels = {}
        for c in white:
            levels.setdefault(c[0] + c[1], []).append(("W", c))
        for c in black:
            levels.setdefault(c[0] + c[1], []).append(("B", c))
        ts = sorted(levels)
        sizes = [(t, len(levels[t])) for t in ts]
        print(f"  n={n}: levels (t,size) = {sizes}")
        for t in ts[:-1]:
            L, Ln = levels[t], levels[t + 1]
            M = [[0] * len(Ln) for _ in range(len(L))]
            for r, (cw, c) in enumerate(L):
                for cc, (cw2, c2) in enumerate(Ln):
                    if cw == "W":
                        w, b = c, c2
                    else:
                        w, b = c2, c
                    di, dj = b[0] - w[0], b[1] - w[1]
                    if abs(di) + abs(dj) != 1:
                        continue
                    s = 1
                    if di == 0:
                        lower = w if w[1] < b[1] else b
                        if (lower[0] + lower[1]) % 2 == 0:
                            s = -1
                    M[r][cc] = s
            print(f"      t={t:+d}  shape {len(M)}x{len(M[0])}  "
                  f"family {identify(M)}  M = {M}")

    print("\n=== (B) det(M^T M) for every block, vs candidate 2^k ===")
    all_ok = True
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        levels = {}
        for c in white:
            levels.setdefault(c[0] + c[1], []).append(("W", c))
        for c in black:
            levels.setdefault(c[0] + c[1], []).append(("B", c))
        ts = sorted(levels)
        row = []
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
            fam = identify(M)
            k = int(fam.split("_")[1]) if fam != "UNKNOWN" else -1
            g = det(matmul(transpose(M), M))
            ok = (g == 2 ** k)
            all_ok = all_ok and ok
            row.append(f"{fam}:det(M^T M)={g},2^k={2**k},ok={ok}")
        print(f"  n={n}: " + " | ".join(row))
    print(f"\n  ALL det(M^T M) = 2^k : {all_ok}")

    print("\n=== (C) continuant recursion D_t = -det(M_t^T M_t) D_(t-2) ===")
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        levels = {}
        for c in white:
            levels.setdefault(c[0] + c[1], []).append(("W", c))
        for c in black:
            levels.setdefault(c[0] + c[1], []).append(("B", c))
        ts = sorted(levels)
        gs = []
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
            gs.append(det(matmul(transpose(M), M)))
        # continuant: D_{-1}=1, D_0=1, D_t = -g_t D_{t-2}
        Dm1, D0 = 1, 1
        D = {(-1): Dm1, 0: D0}
        for idx, g in enumerate(gs):
            t = idx
            D[t] = -g * D[t - 2]
        last = len(gs) - 1
        d = det(B)
        print(f"  n={n}: g_t = {gs}  ->  D_{last} = {D[last]}   "
              f"det B_n = {d}   |det B_n| = {abs(d)}   "
              f"2^(n(n+1)/2) = {2**(n*(n+1)//2)}   "
              f"match={abs(d) == 2**(n*(n+1)//2) and abs(D[last]) == abs(d)}")


if __name__ == "__main__":
    main()
