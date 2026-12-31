"""
lemma4_v15_levels.py

Diagnostics after v13 (Gram route refuted) and v14 (probe, real run).

v14 real-run findings:
  * (j,i) ordering: ALL leading principal minors nonzero; the first n(n+1)/2
    of them are +-1.  So LU without pivoting exists there, but the pivots are
    not integral.
  * (a,c) ordering LU pivots are not integral either.
  * B^T B - 2I is dense-ish (14 nonzeros at n=2), so no Gram identity.

This script probes the LEVEL structure, which is the only structure that is
uniform in n:

  white levels a in A_n  (p of them, q cells each, indexed by c in C_n)
  black levels b in Bs_n (q of them, p cells each, indexed by d in D_n)
  block (a,b) != 0 iff b in {a-1, a};  block (a,a) = M, block (a,a-1) = P
  M[c][d] = [d=c]-[d=c-1],  P[c][d] = [d=c]+[d=c-1]

Panels
  (A) SNF(B_n) for n = 1..6            (extends the n<=5 evidence)
  (B) ring Schur complement: det, and SNF after clearing denominators
  (C) SNF of M, P, [M;P] (stacked), [M|P] (side by side)
  (D) level-block pattern check: every block is M, P, or 0
  (E) det(B_n) and the ratio det(B_n)/det(B_{n-1})

All arithmetic exact (integers / sympy Rational).  No floating point.
"""

import sys
import time

from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form


# ------------------------------------------------------------------ geometry
def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def sign_of(i, j, di, dj):
    """vertical -> +1 ; horizontal -> -1 iff the lower cell is white."""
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
    """white cell (i,j) -> (a,c) with i=a+c, j=a-c."""
    return ((cell[0] + cell[1]) // 2, (cell[0] - cell[1]) // 2)


def bd_of(cell):
    """black cell (i,j) -> (b,d) with i=b+d+1, j=b-d."""
    return ((cell[0] + cell[1] - 1) // 2, (cell[0] - cell[1] - 1) // 2)


# ------------------------------------------------------- exact linear algebra
def snf_diag(M):
    m = Matrix(M)
    S = smith_normal_form(m, domain=ZZ)
    k = min(S.rows, S.cols)
    return [int(S[i, i]) for i in range(k)]


def snf_summary(M):
    d = snf_diag(M)
    ones = sum(1 for x in d if x == 1)
    rest = [x for x in d if x != 1]
    return ones, rest, d


def to_int(M):
    return [[int(x) for x in row] for row in M]


def blocks_M_P(n):
    """Return (A,C,Bs,D,p,q,M,P) for order n."""
    B, w, b = biadjacency(n)
    A = sorted({ac_of(c)[0] for c in w})
    C = sorted({ac_of(c)[1] for c in w})
    Bs = sorted({bd_of(c)[0] for c in b})
    D = sorted({bd_of(c)[1] for c in b})
    M = [[(1 if d == c else 0) - (1 if d == c - 1 else 0) for d in D] for c in C]
    P = [[(1 if d == c else 0) + (1 if d == c - 1 else 0) for d in D] for c in C]
    return A, C, Bs, D, len(A), len(C), M, P


# --------------------------------------------------------------------- main
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=" * 78)
    print("LEVEL-STRUCTURE DIAGNOSTICS for B_n")
    print("=" * 78, flush=True)

    # ---------------------------------------------------------------- panel A
    print("\n--- (A) SNF(B_n) ---")
    for n in range(1, nmax + 1):
        B, w, b = biadjacency(n)
        t0 = time.time()
        ones, rest, d = snf_summary(B)
        pred_ones = n * n
        pred_rest = [2 ** k for k in range(1, n + 1)]
        ok = (ones == pred_ones and rest == pred_rest)
        print(f"  n={n}: size={len(B)}x{len(B[0])}  #1s={ones} (n^2={pred_ones})"
              f"  rest={rest}")
        print(f"        predicted rest = {pred_rest}   MATCH = {ok}"
              f"   [{time.time() - t0:.1f}s]", flush=True)

    # ---------------------------------------------------------------- panel B
    print("\n--- (B) ring Schur complement  S - Q A^{-1} P ---")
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
        ones, rest, d = snf_summary(to_int(Mn))
        print(f"  n={n}: ring {len(wr)}x{len(br)}  det(Schur)={detS}"
              f"   (-1)^n 2^n={pred}   MATCH={detS == pred}")
        print(f"        {scale}*Schur integral = {integral}"
              f"   SNF: #1s={ones}  rest={rest}", flush=True)
        if n <= 3:
            print(f"        {scale}*Schur =")
            for row in to_int(Mn):
                print("          ", row)

    # ---------------------------------------------------------------- panel C
    print("\n--- (C) SNF of the level blocks ---")
    for n in range(1, nmax + 1):
        A, C, Bs, D, p, q, M, P = blocks_M_P(n)
        oM, rM, _ = snf_summary(M)
        oP, rP, _ = snf_summary(P)
        stacked = [row[:] for row in M] + [row[:] for row in P]
        side = [M[i] + P[i] for i in range(len(M))]
        oS, rS, _ = snf_summary(stacked)
        oW, rW, _ = snf_summary(side)
        print(f"  n={n}: p={p} q={q}")
        print(f"        SNF(M)      #1s={oM:>2} rest={rM}")
        print(f"        SNF(P)      #1s={oP:>2} rest={rP}")
        print(f"        SNF([M;P])  #1s={oS:>2} rest={rS}")
        print(f"        SNF([M|P])  #1s={oW:>2} rest={rW}", flush=True)

    # ---------------------------------------------------------------- panel D
    print("\n--- (D) level-block pattern: every block is M, P, or 0 ---")
    for n in range(1, nmax + 1):
        B, w, b = biadjacency(n)
        A, C, Bs, D, p, q, M, P = blocks_M_P(n)
        wr = sorted(range(len(w)), key=lambda k: ac_of(w[k]))
        bc = sorted(range(len(b)), key=lambda k: bd_of(b[k]))
        Br = [[B[r][c] for c in bc] for r in wr]
        ok = True
        pattern = []
        for ai, a in enumerate(A):
            rowpat = []
            for bj, bb in enumerate(Bs):
                blk = [[Br[ai * q + ci][bj * p + dj] for dj in range(p)]
                       for ci in range(q)]
                if bb == a:
                    exp, tag = M, "M"
                elif bb == a - 1:
                    exp, tag = P, "P"
                else:
                    exp, tag = [[0] * p for _ in range(q)], "."
                if blk != exp:
                    ok = False
                    tag = "!"
                rowpat.append(tag)
            pattern.append("".join(rowpat))
        print(f"  n={n}: p={p} q={q}  all blocks in {{M,P,0}}: {ok}")
        for a, rowpat in zip(A, pattern):
            print(f"        a={a:>3}: {rowpat}", flush=True)

    # ---------------------------------------------------------------- panel E
    print("\n--- (E) det(B_n) and ratio ---")
    prev = 1
    for n in range(1, nmax + 1):
        B, w, b = biadjacency(n)
        d = int(Matrix(B).det())
        print(f"  n={n}: det={d}   |det|={abs(d)}   2^(n(n+1)/2)="
              f"{2 ** (n * (n + 1) // 2)}   ratio/2^n={d / (2 ** n * prev)}")
        prev = d

    print("\n" + "=" * 78)


if __name__ == "__main__":
    main()
