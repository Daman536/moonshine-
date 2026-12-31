"""
lemma4_v16_blockform.py

Supersedes lemma4_v15_levels.py (which crashed on a sympy Matrix/iter bug and
whose SNF panel reported spurious -1 entries: sympy's smith_normal_form does
NOT normalize diagonal entries to be non-negative, so abs() is required).

NEW STRUCTURAL RESULT tested here (Lemma 4d candidate).

From Lemma 4a, B_n[(a,c),(b,d)] = [b=a][d=c] + [b=a-1][d=c-1]
                                + [b=a-1][d=c] - [b=a][d=c-1].
Put beta = b+1 (so beta in C_n) and delta = d (so delta in A_n).  Then the
entry from (a,c) to (beta,delta) is nonzero exactly when delta in {c-1,c} and
beta in {a,a+1}, with signs

    (beta,delta) = (a,c-1) -> +1
    (beta,delta) = (a,c)   -> +1
    (beta,delta) = (a+1,c) -> +1
    (beta,delta) = (a+1,c-1) -> -1

Group rows by c and columns by delta.  Then B_n is BLOCK BIDIAGONAL:

    block (c, delta) = R  if delta = c
                     = S  if delta = c-1
                     = 0  otherwise

with, writing E = [beta=a] and F = [beta=a+1],

    R = E + F,   S = E - F.

For n even (p=n, q=n+1):  R[i][j] = [j=i] + [j=i+1],  S[i][j] = [j=i] - [j=i+1]
                          block grid (n+1) x n, blocks n x (n+1).
For n odd  (p=n+1, q=n):  R[i][j] = [j=i-1] + [j=i],  S[i][j] = [j=i-1] - [j=i]
                          block grid n x (n+1), blocks (n+1) x n.

Equivalently, with X the n x (n+1) array X[i][k] = x_i[k] and Y the
(n+1) x n array of outputs,

    Y[i][k] = X[i][k] + X[i][k+1] + X[i-1][k] - X[i-1][k+1],

i.e. Y = (1 + tau + sigma - sigma*tau) X where sigma shifts i and tau shifts k.
Note ker R = span(1,-1,1,...) and ker S = span(1,1,...,1).

Panels
  (A) block-bidiagonal form == geometrically built B_n (reordered)   n=1..8
  (B) det of block form == 2^(n(n+1)/2)                              n=1..8
  (C) SNF of block form and of B_n                                   n=1..6
  (D) ker R and ker S                                                n=1..8
  (E) ring Schur complement: det and SNF of the cleared matrix       n=2..7
  (F) SNF decomposition U B V = D, if sympy provides it              n=1..4

All arithmetic exact.  No floating point.
"""

import sys
import time

from sympy import Matrix, ZZ, eye, zeros
from sympy.matrices.normalforms import smith_normal_form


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
    return ((cell[0] + cell[1]) // 2, (cell[0] - cell[1]) // 2)


def bd_of(cell):
    return ((cell[0] + cell[1] - 1) // 2, (cell[0] - cell[1] - 1) // 2)


def index_sets(n):
    A = sorted({ac_of(c)[0] for c in cells_of(n) if (c[0] + c[1]) % 2 == 0})
    C = sorted({ac_of(c)[1] for c in cells_of(n) if (c[0] + c[1]) % 2 == 0})
    Bs = sorted({bd_of(c)[0] for c in cells_of(n) if (c[0] + c[1]) % 2 == 1})
    D = sorted({bd_of(c)[1] for c in cells_of(n) if (c[0] + c[1]) % 2 == 1})
    return A, C, Bs, D


# ------------------------------------------------------- exact linear algebra
def snf_abs(M):
    """Smith normal form diagonal, with entries made non-negative."""
    S = smith_normal_form(Matrix(M), domain=ZZ)
    k = min(S.rows, S.cols)
    return [abs(int(S[i, i])) for i in range(k)]


def snf_summary(M):
    d = snf_abs(M)
    return sum(1 for x in d if x == 1), [x for x in d if x != 1]


def det_int(M):
    return int(Matrix(M).det())


# --------------------------------------------------- block-bidiagonal form
def block_form(n):
    """Build B_n in the block-bidiagonal (c,delta) form of Lemma 4d."""
    if n % 2 == 0:
        p, q = n, n + 1
        R = [[1 if (j == i or j == i + 1) else 0 for j in range(q)]
             for i in range(p)]
        S = [[1 if j == i else (-1 if j == i + 1 else 0) for j in range(q)]
             for i in range(p)]
        nrb, ncb = n + 1, n

        def blk(i, j):
            if j == i:
                return R
            if j == i - 1:
                return S
            return None
    else:
        p, q = n + 1, n
        R = [[1 if (j == i - 1 or j == i) else 0 for j in range(q)]
             for i in range(p)]
        S = [[1 if j == i - 1 else (-1 if j == i else 0) for j in range(q)]
             for i in range(p)]
        nrb, ncb = n, n + 1

        def blk(i, j):
            if j == i + 1:
                return R
            if j == i:
                return S
            return None

    M = [[0] * (ncb * q) for _ in range(nrb * p)]
    for i in range(nrb):
        for j in range(ncb):
            B = blk(i, j)
            if B is None:
                continue
            for r in range(p):
                for c in range(q):
                    M[i * p + r][j * q + c] = B[r][c]
    return M, p, q, nrb, ncb


def geometric_reordered(n):
    """B_n reordered: rows grouped by c then a, cols grouped by delta then beta."""
    B, w, b = biadjacency(n)
    A, C, Bs, D = index_sets(n)
    widx = {c: k for k, c in enumerate(w)}
    bidx = {c: k for k, c in enumerate(b)}
    rows = [(a, c) for c in C for a in A]
    cols = [(bb, d) for d in D for bb in Bs]
    M = [[0] * len(cols) for _ in range(len(rows))]
    for ri, (a, c) in enumerate(rows):
        wc = (a + c, a - c)
        for ci, (bb, d) in enumerate(cols):
            bc = (bb + d + 1, bb - d)
            M[ri][ci] = B[widx[wc]][bidx[bc]]
    return M


# --------------------------------------------------------------------- main
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=" * 78)
    print("BLOCK-BIDIAGONAL FORM OF B_n  (Lemma 4d candidate)")
    print("=" * 78, flush=True)

    # ---------------------------------------------------------------- panel A
    print("\n--- (A) block form == geometric B_n (reordered) ---")
    for n in range(1, nmax + 1):
        M, p, q, nrb, ncb = block_form(n)
        G = geometric_reordered(n)
        same = (M == G)
        print(f"  n={n}: p={p} q={q} blockgrid={nrb}x{ncb} "
              f"size={len(M)}x{len(M[0])}  EQUAL={same}", flush=True)

    # ---------------------------------------------------------------- panel B
    print("\n--- (B) det of block form ---")
    for n in range(1, nmax + 1):
        M, _, _, _, _ = block_form(n)
        d = det_int(M)
        tgt = 2 ** (n * (n + 1) // 2)
        print(f"  n={n}: det={d}  2^(n(n+1)/2)={tgt}  MATCH={abs(d) == tgt}",
              flush=True)

    # ---------------------------------------------------------------- panel C
    print("\n--- (C) SNF of block form and of B_n ---")
    for n in range(1, nmax + 1):
        M, _, _, _, _ = block_form(n)
        B, _, _ = biadjacency(n)
        t0 = time.time()
        o1, r1 = snf_summary(M)
        o2, r2 = snf_summary(B)
        pred_rest = [2 ** k for k in range(1, n + 1)]
        print(f"  n={n}: blockform #1s={o1} rest={r1}")
        print(f"        B_n       #1s={o2} rest={r2}")
        print(f"        predicted #1s={n*n} rest={pred_rest}   "
              f"MATCH={o1 == n * n and r1 == pred_rest and o2 == n * n and r2 == pred_rest}"
              f"   [{time.time() - t0:.1f}s]", flush=True)

    # ---------------------------------------------------------------- panel D
    print("\n--- (D) kernels of R and S ---")
    for n in range(1, nmax + 1):
        if n % 2 == 0:
            p, q = n, n + 1
            R = [[1 if (j == i or j == i + 1) else 0 for j in range(q)]
                 for i in range(p)]
            S = [[1 if j == i else (-1 if j == i + 1 else 0) for j in range(q)]
                 for i in range(p)]
        else:
            p, q = n + 1, n
            R = [[1 if (j == i - 1 or j == i) else 0 for j in range(q)]
                 for i in range(p)]
            S = [[1 if j == i - 1 else (-1 if j == i else 0) for j in range(q)]
                 for i in range(p)]
        nR = Matrix(R).nullspace()
        nS = Matrix(S).nullspace()
        alt = [(-1) ** k for k in range(q)]
        ones = [1] * q
        def same_dir(v, w):
            v = [int(x) for x in v]
            if len(v) != len(w):
                return False
            # proportional?
            k = None
            for a, b in zip(v, w):
                if b != 0:
                    if k is None:
                        k = a / b
                    elif a / b != k:
                        return False
                elif a != 0:
                    return False
            return k is not None
        okR = len(nR) == 1 and same_dir(nR[0], alt)
        okS = len(nS) == 1 and same_dir(nS[0], ones)
        print(f"  n={n}: dim ker R={len(nR)} (alternating: {okR})   "
              f"dim ker S={len(nS)} (all-ones: {okS})", flush=True)

    # ---------------------------------------------------------------- panel E
    print("\n--- (E) ring Schur complement ---")
    for n in range(2, nmax + 1):
        B, w, b = biadjacency(n)
        inner = cells_of(n - 1)
        wi = [k for k, c in enumerate(w) if c in inner]
        wr = [k for k, c in enumerate(w) if c not in inner]
        bi = [k for k, c in enumerate(b) if c in inner]
        br = [k for k, c in enumerate(b) if c not in inner]

        def sub(rows, cols):
            return [[B[r][c] for c in cols] for r in rows]

        Am = Matrix(sub(wi, bi))
        Pm = Matrix(sub(wi, br))
        Qm = Matrix(sub(wr, bi))
        Sm = Matrix(sub(wr, br))
        Schur = Sm - Qm * Am.inv() * Pm
        detS = Schur.det()
        pred = (-1) ** n * 2 ** n
        scale = 2 ** (n - 1)
        Mn = Schur * scale
        integral = all(x.is_integer for x in Mn)
        o, r = snf_summary(Mn.tolist())
        print(f"  n={n}: ring {len(wr)}x{len(br)}  det(Schur)={detS}  "
              f"(-1)^n 2^n={pred}  MATCH={detS == pred}")
        print(f"        {scale}*Schur integral={integral}  SNF #1s={o} rest={r}",
              flush=True)

    # ---------------------------------------------------------------- panel F
    print("\n--- (F) SNF decomposition U B V = D (if available) ---")
    try:
        from sympy.matrices.normalforms import smith_normal_decomp
        have = True
    except Exception:
        have = False
    print(f"  smith_normal_decomp available: {have}")
    if have:
        for n in range(1, min(nmax, 4) + 1):
            B, _, _ = biadjacency(n)
            try:
                U, S, V = smith_normal_decomp(Matrix(B), domain=ZZ)
                ok = (U * Matrix(B) * V == S)
                du = int(U.det())
                dv = int(V.det())
                print(f"  n={n}: U B V == S: {ok}   det U={du}  det V={dv}  "
                      f"(both +-1: {abs(du) == 1 and abs(dv) == 1})", flush=True)
            except Exception as e:
                print(f"  n={n}: decomposition failed: {e}", flush=True)

    print("\n" + "=" * 78)


if __name__ == "__main__":
    main()
