"""
lemma4_v2.py -- Lemma 4, step 2.

Row-grading (cells ordered by (j,i)) makes B_n block tridiagonal with SQUARE
diagonal blocks D_j (path biadjacency: triangular, det = +-1) and off-diagonal
blocks U_j, L_j that are partial identity matrices.

Block-LU:  S_{-n} = D_{-n},  S_j = D_j - L_j S_{j-1}^{-1} U_{j-1},
so det B_n = prod_j det S_j.  We print the S_j and look for closed form.
"""
import sys
from fractions import Fraction


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2*i+1) + abs(2*j+1) <= 2*n]


def build(n, key):
    cs = cells(n)
    white = sorted([c for c in cs if (c[0]+c[1]) % 2 == 0], key=key)
    black = sorted([c for c in cs if (c[0]+c[1]) % 2 == 1], key=key)
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0]*len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i+di, j+dj)
            if nb in bidx:
                s = 1
                if di == 0:
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0]+lower[1]) % 2 == 0:
                        s = -1
                B[widx[(i, j)]][bidx[nb]] = s
    return B, white, black


def det(M):
    n = len(M)
    if n == 0:
        return 1
    A = [[Fraction(x) for x in row] for row in M]
    sign = 1
    for k in range(n):
        piv = None
        for r in range(k, n):
            if A[r][k] != 0:
                piv = r
                break
        if piv is None:
            return 0
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k+1, n):
            if A[i][k] != 0:
                f = A[i][k] / A[k][k]
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    v = Fraction(sign)
    for k in range(n):
        v *= A[k][k]
    assert v.denominator == 1
    return int(v)


def inv(M):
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
                A[i] = [a - f*b for a, b in zip(A[i], A[k])]
    return [row[n:] for row in A]


def matmul(A, B):
    m, k, nn = len(A), len(B), len(B[0])
    return [[sum(A[i][t]*B[t][j] for t in range(k)) for j in range(nn)]
            for i in range(m)]


def msub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def rowblocks(n):
    B, white, black = build(n, key=lambda c: (c[1], c[0]))
    rj, cj = {}, {}
    for k, c in enumerate(white):
        rj.setdefault(c[1], []).append(k)
    for k, c in enumerate(black):
        cj.setdefault(c[1], []).append(k)
    js = sorted(set(rj) | set(cj))
    return B, white, black, rj, cj, js


def schur(n):
    B, white, black, rj, cj, js = rowblocks(n)
    S = {}
    for idx, j in enumerate(js):
        D = [[B[r][c] for c in cj[j]] for r in rj[j]]
        if idx == 0:
            S[j] = D
        else:
            jp = js[idx-1]
            L = [[B[r][c] for c in cj[jp]] for r in rj[j]]
            U = [[B[r][c] for c in cj[j]] for r in rj[jp]]
            Spi = inv(S[jp])
            if Spi is None:
                return None, js
            S[j] = msub(D, matmul(matmul(L, Spi), U))
    return S, js


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 7

    print("=== A. det B_n, three orderings ===")
    for name, key in [("lex(i,j)", lambda c: (c[0], c[1])),
                      ("row(j,i)", lambda c: (c[1], c[0])),
                      ("uv", lambda c: (c[0]+c[1], c[0]-c[1]))]:
        ds = {0: 1}
        for n in range(1, nmax+1):
            B, w, b = build(n, key)
            ds[n] = det(B)
        print(f"  {name:9s} det: " + " ".join(f"{ds[n]:>14d}" for n in range(1, nmax+1)))
        print(f"  {name:9s} rat: " + " ".join(f"{str(Fraction(ds[n], ds[n-1])):>14s}"
                                               for n in range(1, nmax+1)))
        print(f"  {name:9s} |det|=2^N: "
              f"{all(abs(ds[n]) == 2**(n*(n+1)//2) for n in range(1, nmax+1))}")

    print()
    print("=== B. row-graded blocks, n=3 ===")
    B, white, black, rj, cj, js = rowblocks(3)
    print("  white i's per row:", {j: [white[k][0] for k in rj[j]] for j in js})
    print("  black i's per row:", {j: [black[k][0] for k in cj[j]] for j in js})
    for j in js:
        D = [[B[r][c] for c in cj[j]] for r in rj[j]]
        print(f"  D_{j} = {D}")
    for idx in range(1, len(js)):
        j, jp = js[idx], js[idx-1]
        L = [[B[r][c] for c in cj[jp]] for r in rj[j]]
        U = [[B[r][c] for c in cj[j]] for r in rj[jp]]
        print(f"  L_{j} (row {j} x col {jp}) = {L}")
        print(f"  U_{jp} (row {jp} x col {j}) = {U}")

    print()
    print("=== C. Schur complements S_j ===")
    for n in range(1, nmax+1):
        S, js = schur(n)
        if S is None:
            print(f"  n={n}: SINGULAR Schur complement")
            continue
        ds = [det(S[j]) for j in js]
        prod = 1
        for d in ds:
            prod *= d
        B, w, b = build(n, key=lambda c: (c[1], c[0]))
        print(f"  n={n}: det S_j = {ds}  prod={prod}  det B_n={det(B)}  "
              f"match={prod == det(B)}")
        if n <= 4:
            for j in js:
                print(f"      S_{j} = {[[str(x) for x in row] for row in S[j]]}")


if __name__ == "__main__":
    main()
