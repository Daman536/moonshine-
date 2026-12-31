"""
lemma4_v6.py -- Lemma 4, step 6.  REAL RUNS ONLY.

Panel A  u-grading: level sizes / parities, and an ALL-PAIRS check that
         B_n[level u, level v] = 0 unless |u - v| = 1  (bandedness).
Panel B  det B_n (u-grading ordering) for n = 1..8, ratios, sign pattern.
Panel C  transfer reduction, BOTH parities of n (B for n odd, B^T for n even).
         rows = the n+1 levels of size n, cols = the n levels of size n+1,
             y_r = Y_r x_{r-1} + X_r x_r   (r = 0..n-1),   y_n = Y_n x_{n-1}.
         X_r, Y_r are n x (n+1); X_r has rank n, kernel k_r, right inverse Z_r.
         x_r = Z_r(y_r - Y_r x_{r-1}) + t_r k_r;  y_0..y_{n-1} = 0  =>  y_n = N t.
         Print N_n, det N_n, det B_n, ratio.
Panel D  i-grading (column) block-tridiagonal structure + Schur complements.
Panel E  Smith normal form of B_n (sympy, guarded).
"""
import sys
from fractions import Fraction


# ---------------------------------------------------------------- geometry
def cells(n):
    if n <= 0:
        return []
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def sign_simple(i, j, di, dj):
    """Kasteleyn gauge: horizontal edge (di != 0) gets (-1)^j, vertical gets +1."""
    if di != 0:
        return -1 if (j % 2) else 1
    return 1


def build(n, key):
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
                B[widx[(i, j)]][bidx[nb]] = sign_simple(i, j, di, dj)
    return B, white, black


# ---------------------------------------------------------------- linear algebra
def det_bareiss(M):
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


def transpose(M):
    return [list(r) for r in zip(*M)]


def right_inv_kernel_canonical(X):
    """X: m x (m+1) of rank m.  Prefer the LAST free column.
    Return (Z, k, free) with X Z = I_m, X k = 0, k[free] = 1, Z[free] = 0."""
    m = len(X)
    nc = len(X[0])
    for free in range(nc - 1, -1, -1):
        cols = [c for c in range(nc) if c != free]
        sub = [[Fraction(X[i][c]) for c in cols] for i in range(m)]
        inv = inv_frac(sub)
        if inv is None:
            continue
        Z = [[Fraction(0)] * m for _ in range(nc)]
        for a, c in enumerate(cols):
            for i in range(m):
                Z[c][i] = inv[a][i]
        k = [Fraction(0)] * nc
        k[free] = Fraction(1)
        for a, c in enumerate(cols):
            s = Fraction(0)
            for i in range(m):
                s += inv[a][i] * X[i][free]
            k[c] = -s
        return Z, k, free
    return None, None, None


# ---------------------------------------------------------------- gradings
def ugroups(n):
    B, white, black = build(n, key=lambda c: (c[0] + c[1], c[0]))
    ru, cu = {}, {}
    for k, c in enumerate(white):
        ru.setdefault(c[0] + c[1], []).append(k)
    for k, c in enumerate(black):
        cu.setdefault(c[0] + c[1], []).append(k)
    return B, white, black, ru, cu


def blk(M, ru, cu, u, v):
    if u not in ru or v not in cu:
        return None
    return [[M[i][j] for j in cu[v]] for i in ru[u]]


def is_zero(M):
    return all(x == 0 for row in M for x in row)


# ---------------------------------------------------------------- panels
def panel_A(nmax):
    print("=== A. u-grading: level sizes/parities, ALL-PAIRS bandedness ===")
    for n in range(1, nmax + 1):
        B, white, black, ru, cu = ugroups(n)
        rlev = sorted(ru)
        clev = sorted(cu)
        print(f"  n={n}: row levels {rlev} sizes {[len(ru[u]) for u in rlev]}")
        print(f"        col levels {clev} sizes {[len(cu[v]) for v in clev]}")
        bad = []
        for u in rlev:
            for v in clev:
                if abs(u - v) == 1:
                    continue
                M = blk(B, ru, cu, u, v)
                if not is_zero(M):
                    bad.append((u, v))
        print(f"        nonzero blocks with |u-v| != 1: {bad}   -> banded = {not bad}")
    print()


def panel_B(nmax):
    print("=== B. det B_n (u-grading ordering) ===")
    prev = None
    for n in range(1, nmax + 1):
        B, white, black, ru, cu = ugroups(n)
        d = det_bareiss(B)
        if n <= 4:
            assert d == det_frac(B), (n, d, det_frac(B))
        r = "" if prev is None else f"  ratio={Fraction(d, prev)}"
        tgt = 2 ** (n * (n + 1) // 2)
        print(f"  n={n}: |W|={len(white)} |B|={len(black)}  det B_n = {d}{r}"
              f"   |det|==2^(n(n+1)/2)={abs(d) == tgt}")
        prev = d
    print()


def panel_C(nmax):
    print("=== C. transfer reduction (both parities) ===")
    for n in range(1, nmax + 1):
        B, white, black, ru, cu = ugroups(n)
        M = B
        ruM, cuM = ru, cu
        used_T = False
        rlev = sorted(ruM)
        clev = sorted(cuM)
        if not (len(rlev) == n + 1 and len(clev) == n):
            M = transpose(B)
            ruM, cuM = cu, ru
            used_T = True
            rlev = sorted(ruM)
            clev = sorted(cuM)
        sizes_r = [len(ruM[u]) for u in rlev]
        sizes_c = [len(cuM[v]) for v in clev]
        if not (len(rlev) == n + 1 and len(clev) == n
                and all(s == n for s in sizes_r) and all(s == n + 1 for s in sizes_c)):
            print(f"  n={n}: UNEXPECTED structure  rlev={rlev} sizes={sizes_r}"
                  f"  clev={clev} sizes={sizes_c}")
            continue
        Xs = [blk(M, ruM, cuM, rlev[r], rlev[r] + 1) for r in range(n)]
        Ys = [blk(M, ruM, cuM, rlev[r], rlev[r] - 1) for r in range(n + 1)]
        Zs, ks, frees = [], [], []
        ok = True
        for r in range(n):
            Z, k, free = right_inv_kernel_canonical(Xs[r])
            if Z is None:
                ok = False
                break
            Zs.append(Z)
            ks.append(k)
            frees.append(free)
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
        print(f"  n={n}: used B^T={used_T}  free cols={frees}"
              f"  det N = {dN}   det B_n = {dB}   ratio detB/detN = {Fraction(dB, 1) / dN}")
        for row in N:
            print("        ", [str(x) for x in row])
    print()


def panel_D(nmax):
    print("=== D. i-grading (column) block tridiagonal + Schur complements ===")
    for n in range(1, nmax + 1):
        B, white, black = build(n, key=lambda c: (c[0], c[1]))
        ri, ci = {}, {}
        for k, c in enumerate(white):
            ri.setdefault(c[0], []).append(k)
        for k, c in enumerate(black):
            ci.setdefault(c[0], []).append(k)
        cols = sorted(ri)
        sizes = [len(ri[i]) for i in cols]
        print(f"  n={n}: column sizes {sizes}  (black sizes {[len(ci[i]) for i in cols]})")
        # blocks
        D = [blk(B, ri, ci, i, i) for i in cols]
        U = [blk(B, ri, ci, i, i + 1) if (i + 1) in ci else None for i in cols]
        L = [blk(B, ri, ci, i, i - 1) if (i - 1) in ci else None for i in cols]
        if n <= 3:
            for t, i in enumerate(cols):
                print(f"        i={i}: D={D[t]}  U={U[t]}  L={L[t]}")
        # Schur elimination left to right
        S = None
        dets = []
        for t in range(len(cols)):
            if t == 0:
                S = [[Fraction(x) for x in row] for row in D[t]]
            else:
                Sinv = inv_frac(S)
                if Sinv is None:
                    print("        singular Schur complement, abort")
                    break
                # L[t] is (size_t) x (size_{t-1}); U[t-1] is (size_{t-1}) x (size_t)
                Lt = [[Fraction(x) for x in row] for row in L[t]]
                Ut = [[Fraction(x) for x in row] for row in U[t - 1]]
                # corr = Lt * Sinv * Ut
                tmp = [[sum(Lt[a][b] * Sinv[b][c] for b in range(len(Sinv)))
                        for c in range(len(Sinv[0]))] for a in range(len(Lt))]
                corr = [[sum(tmp[a][b] * Ut[b][c] for b in range(len(Ut)))
                         for c in range(len(Ut[0]))] for a in range(len(tmp))]
                S = [[Fraction(D[t][a][c]) - corr[a][c] for c in range(len(D[t][0]))]
                     for a in range(len(D[t]))]
            dets.append(det_frac(S))
        prod = Fraction(1)
        for d in dets:
            prod *= d
        print(f"        Schur dets = {[str(d) for d in dets]}   product = {prod}"
              f"   det B_n = {det_bareiss(B)}")
    print()


def panel_E(nmax):
    print("=== E. Smith normal form of B_n ===")
    try:
        from sympy import Matrix, ZZ
        from sympy.matrices.normalforms import smith_normal_form
    except Exception as e:
        print("  sympy unavailable:", e)
        return
    for n in range(1, nmax + 1):
        B, white, black, ru, cu = ugroups(n)
        S = smith_normal_form(Matrix(B), domain=ZZ)
        diag = [abs(int(S[i, i])) for i in range(min(S.shape))]
        nz = [d for d in diag if d != 1]
        print(f"  n={n}: size {S.shape}  #1's = {diag.count(1)}  nontrivial = {nz}")
    print()


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    panel_A(min(nmax, 5))
    panel_B(min(nmax, 8))
    panel_C(min(nmax, 6))
    panel_D(min(nmax, 4))
    panel_E(min(nmax, 5))


if __name__ == "__main__":
    main()
