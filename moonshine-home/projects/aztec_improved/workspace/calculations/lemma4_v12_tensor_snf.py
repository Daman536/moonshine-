"""
lemma4_v12_tensor_snf.py

Two independent structural probes of B_n.

(A) TENSOR / DIAGONAL-COORDINATE STRUCTURE.
    Put t = i+j, s = i-j.  Then
        2i+1 = t+s+1,  2j+1 = t-s+1,
        |2i+1| + |2j+1| = |A+B| + |A-B| = 2 max(|A|,|B|)   with A=t+1, B=s,
    so   (i,j) in AZ(n)  <=>  max(|t+1|, |s|) <= n .
    White cells have t,s both even:  t=2a, s=2c  ->  (i,j) = (a+c, a-c).
    Black cells have t,s both odd :  t=2b+1, s=2d+1 -> (i,j) = (b+d+1, b-d).
    Index sets:
        A_n = {a : |2a+1| <= n},  C_n = {c : |2c|   <= n},
        B_n = {b : |2b+2| <= n},  D_n = {d : |2d+1| <= n}.
    Edge condition |i-i'| + |j-j'| = 1 becomes, with u=a-b, v=c-d,
        |u+v-1| + |u-v| = 1   <=>   (u,v) in {(0,0),(1,0),(0,1),(1,1)},
    i.e.  b in {a-1,a}  and  d in {c-1,c}   (a full 2x2 "corner" pattern).
    Signs (vertical +1; horizontal -1 iff lower cell white):
        (b,d)=(a,c)     -> (dt,ds)=(+1,+1) -> +1
        (b,d)=(a-1,c-1) -> (dt,ds)=(-1,-1) -> +1
        (b,d)=(a-1,c)   -> (dt,ds)=(-1,+1) -> +1
        (b,d)=(a,c-1)   -> (dt,ds)=(+1,-1) -> -1
    With U[a][b] = [b=a] and L[a][b] = [b=a-1] this says

        B_n = U (x) U  +  L (x) L  +  L (x) U  -  U (x) L .

    NOTE: the sign does NOT factor as sigma_A(a,b)*sigma_C(c,d) -- the -1
    condition is a CONJUNCTION, and a product of two +-1 factors detects
    XOR, not AND.  So B_n is NOT a plain Kronecker product (which would
    force det = 0 for rectangular factors).  It is a sum of four.

(B) SMITH NORMAL FORM of B_n.  If SNF(B_n) = (1 repeated n^2, 2,4,...,2^n)
    then |det B_n| = 2^(1+2+...+n) = 2^(n(n+1)/2) with NO recursion at all.

(C) The ring-ring block S (2n x 2n) and its determinant.

All arithmetic exact.
"""

import sys
from fractions import Fraction

try:
    from sympy import Matrix, ZZ
    from sympy.matrices.normalforms import smith_normal_form
    HAVE_SYMPY = True
except Exception:
    HAVE_SYMPY = False


# ---------------------------------------------------------------- geometry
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


def index_sets(n):
    A = [a for a in range(-n - 1, n + 2) if abs(2 * a + 1) <= n]
    C = [c for c in range(-n - 1, n + 2) if abs(2 * c) <= n]
    Bs = [b for b in range(-n - 1, n + 2) if abs(2 * b + 2) <= n]
    D = [d for d in range(-n - 1, n + 2) if abs(2 * d + 1) <= n]
    return A, C, Bs, D


# ---------------------------------------------------------------- exact det
def det_frac(M):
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
            if f:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    d = Fraction(sign)
    for k in range(n):
        d *= A[k][k]
    return d


# ---------------------------------------------------------------- main
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=" * 78)
    print("(A) TENSOR STRUCTURE  B_n = U(x)U + L(x)L + L(x)U - U(x)L")
    print("=" * 78, flush=True)

    for n in range(1, nmax + 1):
        A, C, Bs, D = index_sets(n)
        # sanity: sizes
        ok_sizes = (len(A) * len(C) == n * (n + 1) == len(Bs) * len(D))
        # build the predicted matrix in (a,c) x (b,d) order
        rows = [(a, c) for a in A for c in C]
        cols = [(b, d) for b in Bs for d in D]
        U = {(a, b): (1 if b == a else 0) for a in A for b in Bs}
        L = {(a, b): (1 if b == a - 1 else 0) for a in A for b in Bs}
        Uc = {(c, d): (1 if d == c else 0) for c in C for d in D}
        Lc = {(c, d): (1 if d == c - 1 else 0) for c in C for d in D}
        pred = []
        for (a, c) in rows:
            r = []
            for (b, d) in cols:
                v = (U[(a, b)] * Uc[(c, d)] + L[(a, b)] * Lc[(c, d)]
                     + L[(a, b)] * Uc[(c, d)] - U[(a, b)] * Lc[(c, d)])
                r.append(v)
            pred.append(r)

        # build the actual B_n and reorder into (a,c) x (b,d)
        B, white, black = biadjacency(n)
        wmap = {(i + j) // 2: None for (i, j) in white}  # placeholder
        wcell = {((i + j) // 2, (i - j) // 2): k for k, (i, j) in enumerate(white)}
        bcell = {((i + j - 1) // 2, (i - j - 1) // 2): k
                 for k, (i, j) in enumerate(black)}
        ok_map = (set(wcell) == set(rows)) and (set(bcell) == set(cols))
        actual = [[B[wcell[rc]][bcell[cc]] for cc in cols] for rc in rows]

        print(f"  n={n:>2}: sizes ok={ok_sizes}  index-map ok={ok_map}  "
              f"B_n == U(x)U+L(x)L+L(x)U-U(x)L : {actual == pred}")

    print()
    print("=" * 78)
    print("(B) SMITH NORMAL FORM of B_n")
    print("=" * 78, flush=True)
    if not HAVE_SYMPY:
        print("  sympy unavailable -- skipped")
    else:
        for n in range(1, min(nmax, 5) + 1):
            B, _, _ = biadjacency(n)
            M = Matrix(B)
            S = smith_normal_form(M, domain=ZZ)
            diag = [abs(int(S[i, i])) for i in range(min(S.shape))]
            diag = [d for d in diag if d != 0]
            ones = sum(1 for d in diag if d == 1)
            rest = [d for d in diag if d != 1]
            target = [2 ** k for k in range(1, n + 1)]
            prod = 1
            for d in diag:
                prod *= d
            print(f"  n={n:>2}: #1's = {ones} (n^2={n*n})  rest = {rest}")
            print(f"        predicted rest = {target}   MATCH = {rest == target}")
            print(f"        prod(SNF) = {prod}   2^(n(n+1)/2) = "
                  f"{2**(n*(n+1)//2)}   MATCH = {prod == 2**(n*(n+1)//2)}")

    print()
    print("=" * 78)
    print("(C) RING-RING BLOCK S (2n x 2n) and det S")
    print("=" * 78, flush=True)
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        inner = cells_of(n - 1)
        rw = [k for k, c in enumerate(white) if c not in inner]
        rb = [k for k, c in enumerate(black) if c not in inner]
        S = [[B[r][c] for c in rb] for r in rw]
        dS = det_frac(S)
        print(f"  n={n:>2}: |R|={len(rw)}x{len(rb)}  det S = {str(dS):>12}  "
              f"|det S| = {abs(dS)}")

    print()
    print("=" * 78)
    print("(D) RECAP of the ring/Schur reduction")
    print("=" * 78)
    print("  det B_n = det B_(n-1) * det(Schur_n),  det(Schur_n) = (-1)^n 2^n")
    print("  (verified exactly for n=2..7 in lemma4_v11_ring_schur.py)")
    print("  => Lemma 4 reduces to a statement about a 2n x 2n matrix.")


if __name__ == "__main__":
    main()
