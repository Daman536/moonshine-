"""
lemma4_v7.py -- Lemma 4, step 7.  REAL RUNS ONLY.

Goal: find the induction mechanism for |det B_n| = 2^n |det B_{n-1}|.

Panel 1  u-grading: explicit X_r, Y_r blocks with cell labels (n = 3,4,5).
Panel 2  transfer with the CORRECT free column per block (the one whose removal
         leaves a unit-triangular square block).  det N vs det B_n, n = 1..6.
Panel 3  bordered structure: is N_n[1:,1:] == N_{n-1}?  Schur scalars.
Panel 4  greedy unimodular (integer) diagonalisation of B_n:
         repeatedly pivot on a +-1 entry, eliminate its row and column.
         Record pivot values and positions.  Compare with Smith normal form.
Panel 5  i-grading: explicit D_i, U_i, L_i blocks (n = 3,4).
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


def is_unit_triangular(A):
    """True if A is square, unit lower or unit upper triangular."""
    m = len(A)
    if m == 0:
        return True
    if any(len(r) != m for r in A):
        return False
    if any(A[i][i] != 1 for i in range(m)):
        return False
    lower = all(A[i][j] == 0 for i in range(m) for j in range(i + 1, m))
    upper = all(A[i][j] == 0 for i in range(m) for j in range(i))
    return lower or upper


def right_inv_kernel_smart(X):
    """X: m x (m+1) of rank m.  Choose the free column so that the remaining
    m columns form a unit-triangular square block (det 1).  Fall back to any
    invertible choice.  Return (Z, k, free, detA)."""
    m = len(X)
    nc = len(X[0])
    cands = []
    for free in range(nc):
        cols = [c for c in range(nc) if c != free]
        sub = [[X[i][c] for c in cols] for i in range(m)]
        if is_unit_triangular(sub):
            cands.append((0, free, cols, sub))
        else:
            cands.append((1, free, cols, sub))
    cands.sort(key=lambda t: t[0])
    for _, free, cols, sub in cands:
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
        return Z, k, free, det_frac(sub)
    return None, None, None, None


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


def transfer(n, verbose=False):
    """Return (N, detB, info) for the u-grading transfer, both parities."""
    B, white, black, ru, cu = ugroups(n)
    M, ruM, cuM, used_T = B, ru, cu, False
    rlev, clev = sorted(ruM), sorted(cuM)
    if not (len(rlev) == n + 1 and len(clev) == n):
        M, ruM, cuM = transpose(B), cu, ru
        used_T = True
        rlev, clev = sorted(ruM), sorted(cuM)
    sizes_r = [len(ruM[u]) for u in rlev]
    sizes_c = [len(cuM[v]) for v in clev]
    if not (len(rlev) == n + 1 and len(clev) == n
            and all(s == n for s in sizes_r) and all(s == n + 1 for s in sizes_c)):
        return None, det_bareiss(B), {"error": "unexpected structure",
                                      "rlev": rlev, "sizes_r": sizes_r,
                                      "clev": clev, "sizes_c": sizes_c}
    Xs = [blk(M, ruM, cuM, rlev[r], rlev[r] + 1) for r in range(n)]
    Ys = [blk(M, ruM, cuM, rlev[r], rlev[r] - 1) for r in range(n + 1)]
    Zs, ks, frees, detAs = [], [], [], []
    for r in range(n):
        Z, k, free, dA = right_inv_kernel_smart(Xs[r])
        if Z is None:
            return None, det_bareiss(B), {"error": "rank deficient X_%d" % r}
        Zs.append(Z)
        ks.append(k)
        frees.append(free)
        detAs.append(dA)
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
    info = {"used_T": used_T, "frees": frees, "detAs": detAs,
            "Xs": Xs, "Ys": Ys, "rlev": rlev, "clev": clev}
    return N, det_bareiss(B), info


# ---------------------------------------------------------------- panels
def panel1(nmax):
    print("=== 1. u-grading blocks X_r, Y_r (explicit) ===")
    for n in range(3, min(nmax, 5) + 1):
        B, white, black, ru, cu = ugroups(n)
        rlev, clev = sorted(ru), sorted(cu)
        print(f"  n={n}: row levels {rlev} sizes {[len(ru[u]) for u in rlev]}")
        print(f"        col levels {clev} sizes {[len(cu[v]) for v in clev]}")
        for r in range(len(rlev)):
            X = blk(B, ru, cu, rlev[r], rlev[r] + 1)
            Y = blk(B, ru, cu, rlev[r], rlev[r] - 1)
            if X is not None:
                print(f"        X_{r} = block({rlev[r]},{rlev[r]+1}) {len(X)}x{len(X[0])}: {X}")
            if Y is not None:
                print(f"        Y_{r} = block({rlev[r]},{rlev[r]-1}) {len(Y)}x{len(Y[0])}: {Y}")
    print()


def panel2(nmax):
    print("=== 2. transfer with unit-triangular free column ===")
    for n in range(1, nmax + 1):
        N, dB, info = transfer(n)
        if N is None:
            print(f"  n={n}: FAILED {info}")
            continue
        dN = det_frac(N)
        print(f"  n={n}: used B^T={info['used_T']} free={info['frees']}"
              f" detA={[str(d) for d in info['detAs']]}")
        print(f"        det N = {dN}   det B_n = {dB}   equal = {dN == dB}"
              f"   ratio = {Fraction(dB, 1) / dN}")
    print()


def panel3(nmax):
    print("=== 3. bordered structure of N_n ===")
    Ns = {}
    for n in range(1, nmax + 1):
        N, dB, info = transfer(n)
        if N is None:
            continue
        Ns[n] = N
    for n in range(2, nmax + 1):
        if n not in Ns or (n - 1) not in Ns:
            continue
        N, Np = Ns[n], Ns[n - 1]
        sub = [row[1:] for row in N[1:]]
        print(f"  n={n}: N_n[1:,1:] == N_(n-1) ? {sub == Np}")
        if sub == Np:
            a = N[0][0]
            b = N[0][1:]
            c = [N[i][0] for i in range(1, n)]
            Ninv = inv_frac(Np)
            if Ninv is not None:
                bc = sum(b[i] * sum(Ninv[i][j] * c[j] for j in range(n - 1))
                         for i in range(n - 1))
                schur = a - bc
                print(f"        Schur scalar = {schur}   2^n = {2**n}"
                      f"   ratio = {schur / 2**n}")
    print()


def greedy_diagonalise(M, label=""):
    """Unimodular row/col ops: pivot on +-1 entries, eliminate.  Return
    (pivot list [(value, row_label, col_label)], remaining matrix)."""
    m = len(M)
    if m == 0:
        return [], []
    A = [row[:] for row in M]
    rows = list(range(m))
    cols = list(range(len(A[0])))
    pivots = []
    while True:
        found = None
        for i in range(len(A)):
            for j in range(len(A[0])):
                if A[i][j] in (1, -1):
                    found = (i, j)
                    break
            if found:
                break
        if not found:
            break
        i, j = found
        A[0], A[i] = A[i], A[0]
        rows[0], rows[i] = rows[i], rows[0]
        for r in range(len(A)):
            A[r][0], A[r][j] = A[r][j], A[r][0]
        cols[0], cols[j] = cols[j], cols[0]
        pv = A[0][0]
        pivots.append((pv, rows[0], cols[0]))
        for r in range(1, len(A)):
            if A[r][0] != 0:
                f = A[r][0] * pv  # pv = +-1 so f = +-A[r][0]
                A[r] = [A[r][c] - f * A[0][c] for c in range(len(A[0]))]
        for c in range(1, len(A[0])):
            if A[0][c] != 0:
                f = A[0][c] * pv
                for r in range(len(A)):
                    A[r][c] -= f * A[r][0]
        A = [row[1:] for row in A[1:]]
        rows = rows[1:]
        cols = cols[1:]
        if not A or not A[0]:
            break
    return pivots, A


def panel4(nmax):
    print("=== 4. greedy unimodular diagonalisation of B_n ===")
    for n in range(1, nmax + 1):
        B, white, black, ru, cu = ugroups(n)
        piv, rest = greedy_diagonalise(B)
        vals = [p[0] for p in piv]
        print(f"  n={n}: size {len(B)}x{len(B[0])}  #pivots={len(piv)}"
              f"  all +-1 = {all(abs(v) == 1 for v in vals)}")
        if rest and rest[0]:
            print(f"        remaining {len(rest)}x{len(rest[0])}:")
            for row in rest:
                print("          ", row)
        else:
            print("        fully diagonalised")
    print()


def panel5(nmax):
    print("=== 5. i-grading blocks D_i, U_i, L_i ===")
    for n in range(3, min(nmax, 4) + 1):
        B, white, black = build(n, key=lambda c: (c[0], c[1]))
        ri, ci = {}, {}
        for k, c in enumerate(white):
            ri.setdefault(c[0], []).append(k)
        for k, c in enumerate(black):
            ci.setdefault(c[0], []).append(k)
        cols = sorted(ri)
        print(f"  n={n}: i-levels {cols} white sizes {[len(ri[i]) for i in cols]}"
              f" black sizes {[len(ci[i]) for i in cols]}")
        for i in cols:
            D = blk(B, ri, ci, i, i)
            U = blk(B, ri, ci, i, i + 1)
            L = blk(B, ri, ci, i, i - 1)
            print(f"        i={i}: D={D}  U={U}  L={L}")
    print()


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    panel1(min(nmax, 5))
    panel2(min(nmax, 6))
    panel3(min(nmax, 6))
    panel4(min(nmax, 5))
    panel5(min(nmax, 4))


if __name__ == "__main__":
    main()
