"""
lemma4_v13_gram.py

PROOF-CHECKING SCRIPT for the GRAM-IDENTITY proof of Lemma 4.

Claim (Lemma 4, Gram form).  For every n >= 1, with B_n the signed
biadjacency matrix of AZ(n) (rows = white cells, columns = black cells,
Kasteleyn signing: vertical +1, horizontal -1 iff the lower cell is white),
one has

        B_n B_n^T  =  B_n^T B_n  =  2 * I_{n(n+1)} ,

hence |det B_n| = 2^{n(n+1)/2} and therefore
|det B_n| = 2^n |det B_{n-1}|  (Lemma 4).

The proof runs through the diagonal-coordinate (tensor) form of Lemma 4a:

        B_n = U (x) M + L (x) P ,      P = Uc + Lc ,  M = Uc - Lc ,

with U, L of shape p x q and Uc, Lc of shape q x p, where
p = |A_n| = |D_n|, q = |C_n| = |Bs_n|, {p,q} = {n, n+1}.

The two parity cases give explicit matrices

  n even:  U = [0|I_n],  L = [I_n|0]      (n x (n+1))
           Uc = [I_n;0], Lc = [0;I_n]     ((n+1) x n)
           P = [I_n;I_n], M = [I_n;-I_n]
  n odd :  U = [I_n;0],  L = [0;I_n]      ((n+1) x n)
           Uc = [0|I_n], Lc = [I_n|0]     (n x (n+1))
           P = [I_n|I_n], M = [-I_n|I_n]

and the Gram identities

  n even: P^T P = 2I_n, M^T M = 2I_n, P^T M = 0,  L^T L + U^T U = I_{n+1}
  n odd : P P^T = 2I_n, M M^T = 2I_n, P M^T = 0,  U U^T + L L^T = I_{n+1}

give the result by bilinearity of the Kronecker product.

This script checks EVERY ingredient independently, exactly, for n = 1..8.
All arithmetic is exact integer / rational.  No floating point.
"""

import sys
from fractions import Fraction


# ------------------------------------------------------------------ geometry
def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def sign_of(i, j, di, dj):
    """Vertical edges +1; horizontal edges -1 iff the lower cell is white."""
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


def index_sets(n):
    A = [a for a in range(-n - 2, n + 3) if abs(2 * a + 1) <= n]
    C = [c for c in range(-n - 2, n + 3) if abs(2 * c) <= n]
    Bs = [b for b in range(-n - 2, n + 3) if abs(2 * b + 2) <= n]
    D = [d for d in range(-n - 2, n + 3) if abs(2 * d + 1) <= n]
    return A, C, Bs, D


# ------------------------------------------------------- exact linear algebra
def zeros(r, c):
    return [[0] * c for _ in range(r)]


def ident(k):
    return [[1 if i == j else 0 for j in range(k)] for i in range(k)]


def transpose(M):
    if not M:
        return []
    return [[M[i][j] for i in range(len(M))] for j in range(len(M[0]))]


def matmul(X, Y):
    if not X or not Y:
        return []
    r, k, c = len(X), len(Y), len(Y[0])
    assert len(X[0]) == k, f"matmul shape {len(X)}x{len(X[0])} * {k}x{c}"
    out = zeros(r, c)
    for i in range(r):
        Xi = X[i]
        for t in range(k):
            x = Xi[t]
            if x:
                Yt = Y[t]
                for j in range(c):
                    if Yt[j]:
                        out[i][j] += x * Yt[j]
    return out


def kron(X, Y):
    """Kronecker product, row index (i,j) with i outer, j inner."""
    rx, cx = len(X), len(X[0])
    ry, cy = len(Y), len(Y[0])
    out = zeros(rx * ry, cx * cy)
    for i in range(rx):
        for j in range(cx):
            x = X[i][j]
            if x:
                for a in range(ry):
                    for b in range(cy):
                        if Y[a][b]:
                            out[i * ry + a][j * cy + b] = x * Y[a][b]
    return out


def add(X, Y):
    return [[X[i][j] + Y[i][j] for j in range(len(X[0]))] for i in range(len(X))]


def scale(X, s):
    return [[s * X[i][j] for j in range(len(X[0]))] for i in range(len(X))]


def det_bareiss(M):
    """Exact determinant, fraction-free (Bareiss)."""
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


def is_eq(X, Y):
    if len(X) != len(Y):
        return False
    if X and len(X[0]) != len(Y[0]):
        return False
    return all(X[i][j] == Y[i][j] for i in range(len(X)) for j in range(len(X[0])))


# --------------------------------------------------------------- the blocks
def build_blocks(n):
    """U, L (p x q) and Uc, Lc (q x p) from the index sets, plus P, M."""
    A, C, Bs, D = index_sets(n)
    p, q = len(A), len(C)
    U = [[1 if b == a else 0 for b in Bs] for a in A]
    L = [[1 if b == a - 1 else 0 for b in Bs] for a in A]
    Uc = [[1 if d == c else 0 for d in D] for c in C]
    Lc = [[1 if d == c - 1 else 0 for d in D] for c in C]
    P = add(Uc, Lc)
    M = [[Uc[i][j] - Lc[i][j] for j in range(len(D))] for i in range(len(C))]
    return A, C, Bs, D, U, L, Uc, Lc, P, M


def explicit_blocks(n):
    """The claimed closed forms of U, L, Uc, Lc in terms of I_n."""
    In = ident(n)
    z_col = [[0] for _ in range(n)]          # n x 1
    z_row = [[0] * n]                        # 1 x n
    if n % 2 == 0:
        U = [row + [0] for row in In]                    # [I_n | 0]  n x (n+1)
        L = [[0] + row for row in In]                    # [0 | I_n]  n x (n+1)
        Uc = [row[:] for row in In] + [z_row]            # [I_n ; 0]  (n+1) x n
        Lc = [z_row[:]] + [row[:] for row in In]         # [0 ; I_n]  (n+1) x n
    else:
        U = [row[:] for row in In] + [z_row]             # [I_n ; 0]  (n+1) x n
        L = [z_row[:]] + [row[:] for row in In]          # [0 ; I_n]  (n+1) x n
        Uc = [row + [0] for row in In]                   # [I_n | 0]  n x (n+1)
        Lc = [[0] + row for row in In]                   # [0 | I_n]  n x (n+1)
    return U, L, Uc, Lc


# --------------------------------------------------------------------- main
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8

    print("=" * 78)
    print("LEMMA 4 via the GRAM IDENTITY   B_n B_n^T = B_n^T B_n = 2 I")
    print("=" * 78, flush=True)

    # ---------------------------------------------------------------- panel A
    print("\n--- (A) B_n^T B_n and B_n B_n^T  (must both equal 2*I) ---")
    print(f"  {'n':>3} {'size':>7} {'B^T B == 2I':>13} {'B B^T == 2I':>13} "
          f"{'|det B_n|':>14} {'2^(n(n+1)/2)':>14} {'match':>6}")
    allA = True
    for n in range(1, nmax + 1):
        B, _, _ = biadjacency(n)
        N = len(B)
        Bt = transpose(B)
        G1 = matmul(Bt, B)
        G2 = matmul(B, Bt)
        tgt = scale(ident(N), 2)
        ok1, ok2 = is_eq(G1, tgt), is_eq(G2, tgt)
        d = det_bareiss(B)
        pred = 2 ** (n * (n + 1) // 2)
        okd = abs(d) == pred
        allA = allA and ok1 and ok2 and okd
        print(f"  {n:>3} {N:>3}x{N:<3} {str(ok1):>13} {str(ok2):>13} "
              f"{abs(d):>14} {pred:>14} {str(okd):>6}")
    print(f"  ALL of panel (A) holds for n=1..{nmax}: {allA}")

    # ---------------------------------------------------------------- panel B
    print("\n--- (B) tensor decomposition  B_n = U (x) M + L (x) P ---")
    print("        (in the (a,c) x (b,d) ordering of Lemma 4a)")
    allB = True
    for n in range(1, nmax + 1):
        A, C, Bs, D, U, L, Uc, Lc, P, M = build_blocks(n)
        rows = [(a, c) for a in A for c in C]
        cols = [(b, d) for b in Bs for d in D]
        # geometric B_n reindexed
        B, white, black = biadjacency(n)
        wcell = {((i + j) // 2, (i - j) // 2): k for k, (i, j) in enumerate(white)}
        bcell = {((i + j - 1) // 2, (i - j - 1) // 2): k
                 for k, (i, j) in enumerate(black)}
        okmap = (set(wcell) == set(rows)) and (set(bcell) == set(cols))
        actual = [[B[wcell[rc]][bcell[cc]] for cc in cols] for rc in rows]
        pred = add(kron(U, M), kron(L, P))
        ok = okmap and is_eq(actual, pred)
        allB = allB and ok
        print(f"  n={n:>2}: index-map ok={okmap}  B_n == U(x)M + L(x)P : {ok}"
              f"   (shape {len(rows)}x{len(cols)})")
    print(f"  ALL of panel (B) holds for n=1..{nmax}: {allB}")

    # ---------------------------------------------------------------- panel C
    print("\n--- (C) explicit closed forms of U, L, Uc, Lc ---")
    allC = True
    for n in range(1, nmax + 1):
        A, C, Bs, D, U, L, Uc, Lc, P, M = build_blocks(n)
        eU, eL, eUc, eLc = explicit_blocks(n)
        ok = (is_eq(U, eU) and is_eq(L, eL) and is_eq(Uc, eUc) and is_eq(Lc, eLc))
        allC = allC and ok
        tag = "even" if n % 2 == 0 else "odd "
        print(f"  n={n:>2} ({tag}): p=|A|={len(A)} q=|C|={len(C)}  "
              f"U,L are {len(U)}x{len(U[0])}, Uc,Lc are {len(Uc)}x{len(Uc[0])}  "
              f"closed forms match: {ok}")
    print(f"  ALL of panel (C) holds for n=1..{nmax}: {allC}")

    # ---------------------------------------------------------------- panel D
    print("\n--- (D) the four Gram identities ---")
    allD = True
    for n in range(1, nmax + 1):
        A, C, Bs, D, U, L, Uc, Lc, P, M = build_blocks(n)
        In = ident(n)
        twoIn = scale(In, 2)
        Pt, Mt, Ut, Lt = transpose(P), transpose(M), transpose(U), transpose(L)
        if n % 2 == 0:
            # P, M are (n+1) x n ; U, L are n x (n+1)
            g1 = is_eq(matmul(Pt, P), twoIn)
            g2 = is_eq(matmul(Mt, M), twoIn)
            g3 = is_eq(matmul(Pt, M), zeros(n, n))
            g4 = is_eq(add(matmul(Lt, L), matmul(Ut, U)), ident(n + 1))
            names = "P^TP=2I, M^TM=2I, P^TM=0, L^TL+U^TU=I"
        else:
            # P, M are n x (n+1) ; U, L are (n+1) x n
            g1 = is_eq(matmul(P, Pt), twoIn)
            g2 = is_eq(matmul(M, Mt), twoIn)
            g3 = is_eq(matmul(P, Mt), zeros(n, n))
            g4 = is_eq(add(matmul(U, Ut), matmul(L, Lt)), ident(n + 1))
            names = "PP^T=2I, MM^T=2I, PM^T=0, UU^T+LL^T=I"
        ok = g1 and g2 and g3 and g4
        allD = allD and ok
        print(f"  n={n:>2}: {names}")
        print(f"        -> {g1}, {g2}, {g3}, {g4}   ALL={ok}")
    print(f"  ALL of panel (D) holds for n=1..{nmax}: {allD}")

    # ---------------------------------------------------------------- panel E
    print("\n--- (E) the Kronecker algebra, done numerically end to end ---")
    allE = True
    for n in range(1, nmax + 1):
        A, C, Bs, D, U, L, Uc, Lc, P, M = build_blocks(n)
        B = add(kron(U, M), kron(L, P))
        Bt = transpose(B)
        N = len(B)
        if n % 2 == 0:
            G = matmul(Bt, B)
            side = "B^T B"
        else:
            G = matmul(B, Bt)
            side = "B B^T"
        ok = is_eq(G, scale(ident(N), 2))
        allE = allE and ok
        print(f"  n={n:>2}: {side} == 2*I_{N} : {ok}")
    print(f"  ALL of panel (E) holds for n=1..{nmax}: {allE}")

    # ---------------------------------------------------------------- panel F
    print("\n--- (F) consequence: |det B_n| = 2^(n(n+1)/2) and Lemma 4 ---")
    dets = {0: 1}
    for n in range(1, nmax + 1):
        B, _, _ = biadjacency(n)
        dets[n] = det_bareiss(B)
    okF = True
    for n in range(1, nmax + 1):
        pred = 2 ** (n * (n + 1) // 2)
        r = Fraction(dets[n], dets[n - 1])
        ok4 = abs(r) == 2 ** n
        okF = okF and abs(dets[n]) == pred and ok4
        print(f"  n={n:>2}: det B_n = {dets[n]:>24}  |det| = {abs(dets[n]):>22}"
              f"  2^(n(n+1)/2) = {pred:>22}  ok={abs(dets[n]) == pred}")
        print(f"        |det B_n / det B_(n-1)| = {abs(r)}   2^n = {2**n}"
              f"   Lemma4 ok={ok4}")
    print(f"  ALL of panel (F) holds for n=1..{nmax}: {okF}")

    # ---------------------------------------------------------------- panel G
    print("\n--- (G) Smith normal form (independent cross-check, n<=5) ---")
    try:
        from sympy import Matrix, ZZ
        from sympy.matrices.normalforms import smith_normal_form
        for n in range(1, min(nmax, 5) + 1):
            B, _, _ = biadjacency(n)
            S = smith_normal_form(Matrix(B), domain=ZZ)
            diag = [abs(int(S[i, i])) for i in range(min(S.shape))]
            diag = [d for d in diag if d != 0]
            ones = sum(1 for d in diag if d == 1)
            rest = [d for d in diag if d != 1]
            print(f"  n={n}: #1's={ones} (n^2={n*n})  rest={rest}  "
                  f"predicted={[2**k for k in range(1, n+1)]}  "
                  f"MATCH={rest == [2**k for k in range(1, n+1)]}")
    except Exception as e:
        print(f"  sympy unavailable / failed: {e}")

    print("\n" + "=" * 78)
    verdict = all([allA, allB, allC, allD, allE, okF])
    print(f"VERDICT: every ingredient of the Gram proof checks out for "
          f"n=1..{nmax}: {verdict}")
    print("=" * 78)


if __name__ == "__main__":
    main()
