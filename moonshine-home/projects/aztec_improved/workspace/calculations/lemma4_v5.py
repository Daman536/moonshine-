"""
lemma4_v5.py -- Lemma 4, step 5.  REAL RUNS ONLY.

Panel A: u-graded (diagonal) block structure of the signed biadjacency B_n.
         Levels u = i+j.  Sizes alternate n, n+1, ..., n  (2n+1 levels).
         Print level sizes and every nonzero block for n = 1..3.

Panel B: det B_n in the u-grading for n = 1..8, plus ratios.

Panel C: ring block A = B_n[ring, ring] determinant (singularity check), n = 2..6.

Panel D: the 1-D transfer reduction.
         In the u-grading, row blocks r = 0..n (white levels, size n each),
         col blocks c = 0..n-1 (black levels, size n+1 each), and
             y_r = X_r x_r + Y_r x_{r-1},   x_{-1} = x_n = 0,
         with X_r, Y_r of shape n x (n+1).
         X_r has rank n, kernel spanned by k_r; let Z_r be a right inverse.
         Then x_r = Z_r (y_r - Y_r x_{r-1}) + t_r k_r, with n free scalars t_r.
         Setting y_0..y_{n-1} = 0 gives y_n = N t with N an n x n matrix, and
             det B_n = det N.
         Print N and check det N == det B_n.  Look for triangularity / diagonal.
"""
import sys
import itertools
from fractions import Fraction


# ---------------------------------------------------------------- geometry
def sgn(j):
    return -1 if (j % 2) else 1


def cells(n):
    if n <= 0:
        return []
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def sign_of(i, j, di, dj, gauge="simple"):
    if gauge == "simple":
        return sgn(j) if di != 0 else 1
    if di != 0:
        return 1
    lower = (i, j) if dj > 0 else (i, j + dj)
    return -1 if (lower[0] + lower[1]) % 2 == 0 else 1


def build(n, key, gauge="simple"):
    cs = cells(n)
    white = sorted([c for c in cs if (c[0] + c[1]) % 2 == 0], key=key)
    black = sorted([c for c in cs if (c[0] + c[1]) % 2 == 1], key=key)
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                B[widx[(i, j)]][bidx[nb]] = sign_of(i, j, di, dj, gauge)
    return B, white, black


# ---------------------------------------------------------------- linear algebra
def det_bareiss(M):
    """Fraction-free determinant of an integer matrix."""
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


def det_frac(M):
    n = len(M)
    if n == 0:
        return Fraction(1)
    A = [[Fraction(x) for x in row] for row in M]
    s = 1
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
            s = -s
        for i in range(k + 1, n):
            if A[i][k] != 0:
                f = A[i][k] / A[k][k]
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    v = Fraction(s)
    for k in range(n):
        v *= A[k][k]
    return v


def inv_frac(M):
    n = len(M)
    A = [[Fraction(x) for x in row] + [Fraction(1 if i == j else 0) for j in range(n)]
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


# ---------------------------------------------------------------- u-grading
def ugroups(n, gauge="simple"):
    B, white, black = build(n, key=lambda c: (c[0] + c[1], c[0]), gauge=gauge)
    ru, cu = {}, {}
    for k, c in enumerate(white):
        ru.setdefault(c[0] + c[1], []).append(k)
    for k, c in enumerate(black):
        cu.setdefault(c[0] + c[1], []).append(k)
    return B, white, black, ru, cu


def blk(B, ru, cu, u, v):
    if u not in ru or v not in cu:
        return None
    return [[B[i][j] for j in cu[v]] for i in ru[u]]


def right_inv_kernel(X):
    """X: m x (m+1) integer matrix of rank m.  Return (Z, k): X Z = I_m, X k = 0."""
    m = len(X)
    nc = len(X[0])
    for cols in itertools.combinations(range(nc), m):
        sub = [[Fraction(X[i][c]) for c in cols] for i in range(m)]
        inv = inv_frac(sub)
        if inv is None:
            continue
        Z = [[Fraction(0)] * m for _ in range(nc)]
        for a, c in enumerate(cols):
            for i in range(m):
                Z[c][i] = inv[a][i]
        free = [c for c in range(nc) if c not in cols][0]
        k = [Fraction(0)] * nc
        k[free] = Fraction(1)
        for a, c in enumerate(cols):
            s = Fraction(0)
            for i in range(m):
                s += inv[a][i] * X[i][free]
            k[c] = -s
        return Z, k
    return None, None


# ---------------------------------------------------------------- panels
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=== A. u-graded level sizes and blocks ===")
    for n in range(1, min(nmax, 3) + 1):
        B, white, black, ru, cu = ugroups(n)
        rlev = sorted(ru)
        clev = sorted(cu)
        print(f"  n={n}: row levels {rlev} sizes {[len(ru[u]) for u in rlev]}")
        print(f"        col levels {clev} sizes {[len(cu[v]) for v in clev]}")
        for u in rlev:
            for v in clev:
                if abs(u - v) == 1:
                    M = blk(B, ru, cu, u, v)
                    print(f"        block(u={u},v={v}) {len(M)}x{len(M[0])}: {M}")

    print()
    print("=== B. det B_n in the u-grading ===")
    prev = None
    for n in range(1, min(nmax, 8) + 1):
        B, white, black, ru, cu = ugroups(n)
        d = det_bareiss(B)
        r = "" if prev is None else f"  ratio={d // prev if prev and d % prev == 0 else Fraction(d, prev)}"
        print(f"  n={n}: |W|={len(white)} |B|={len(black)}  det B_n = {d}{r}")
        prev = d

    print()
    print("=== C. ring block determinant (row-graded) ===")
    for n in range(2, min(nmax, 6) + 1):
        B, white, black = build(n, key=lambda c: (c[1], c[0]))
        inner = set(cells(n - 1))
        rr = [k for k, c in enumerate(white) if c not in inner]
        cr = [k for k, c in enumerate(black) if c not in inner]
        A = [[B[i][j] for j in cr] for i in rr]
        print(f"  n={n}: ring {len(rr)}x{len(cr)}  det A = {det_bareiss(A)}")

    print()
    print("=== D. 1-D transfer N (n x n);  det N vs det B_n ===")
    for n in range(1, min(nmax, 6) + 1):
        B, white, black, ru, cu = ugroups(n)
        rlev = sorted(ru)
        clev = sorted(cu)
        if len(rlev) != n + 1 or len(clev) != n:
            print(f"  n={n}: unexpected level counts {len(rlev)},{len(clev)}")
            continue
        Xs = [blk(B, ru, cu, rlev[r], rlev[r] + 1) for r in range(n)]
        Ys = [blk(B, ru, cu, rlev[r], rlev[r] - 1) for r in range(n + 1)]
        Zs, ks = [], []
        ok = True
        for r in range(n):
            Z, k = right_inv_kernel(Xs[r])
            if Z is None:
                ok = False
                break
            Zs.append(Z)
            ks.append(k)
        if not ok:
            print(f"  n={n}: some X_r is not of full rank")
            continue
        N = [[Fraction(0)] * n for _ in range(n)]
        for s in range(n):
            x = [Fraction(0)] * (n + 1)
            for r in range(n):
                if r > 0:
                    yv = [sum(Fraction(Ys[r][i][j]) * x[j] for j in range(n + 1))
                          for i in range(n)]
                    x = [-sum(Zs[r][i][j] * yv[j] for j in range(n))
                         for i in range(n + 1)]
                if r == s:
                    x = [x[i] + ks[r][i] for i in range(n + 1)]
            yn = [sum(Fraction(Ys[n][i][j]) * x[j] for j in range(n + 1))
                  for i in range(n)]
            for i in range(n):
                N[i][s] = yn[i]
        dN = det_frac(N)
        dB = det_bareiss(B)
        print(f"  n={n}: det N = {dN}   det B_n = {dB}   match = {dN == dB}")
        if n <= 4:
            for row in N:
                print("        ", [str(x) for x in row])


if __name__ == "__main__":
    main()
