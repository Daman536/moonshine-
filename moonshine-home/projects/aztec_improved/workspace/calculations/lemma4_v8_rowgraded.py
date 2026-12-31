"""
lemma4_v8_rowgraded.py -- Lemma 4 via the ROW grading (j,i).  REAL RUNS ONLY.

Structure claim (to be VERIFIED here, not assumed):
  Order cells by (j,i).  Row j of AZ(n) has width 2*s_j with
      s_j = 1,2,...,n,n,...,2,1   (2n rows, j = -n .. n-1).
  B_n (rows = white cells, cols = black cells) is block tridiagonal in j with
  SQUARE diagonal blocks D_j (s_j x s_j) and off-diagonal blocks
      U_j = block(W_j, B_{j+1})   (s_j x s_{j+1})
      L_j = block(W_{j+1}, B_j)   (s_{j+1} x s_j).
  In the gauge "horizontal edge in row j gets (-1)^j, vertical edge gets +1":
      D_j = (-1)^j * T_{s_j},  T = 0/1 staircase (1 on diag and subdiag),
      U_j, L_j are 0/1 partial identity matrices (all vertical edges are +1).
  Schur elimination row by row:
      S_{-n} = D_{-n},   S_{j+1} = D_{j+1} - L_j S_j^{-1} U_j,
      det B_n = prod_j det S_j.
"""
import sys
from fractions import Fraction


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def hsign(j):
    """(-1)^j for any integer j (Python % is non-negative)."""
    return -1 if (j % 2) else 1


def build(n):
    cs = cells(n)
    js = sorted({j for (i, j) in cs})
    W, Bl = {}, {}
    for j in js:
        I = sorted(i for (i, jj) in cs if jj == j)
        W[j] = [i for i in I if (i + j) % 2 == 0]
        Bl[j] = [i for i in I if (i + j) % 2 == 1]
    wcells = [(i, j) for j in js for i in W[j]]
    bcells = [(i, j) for j in js for i in Bl[j]]
    widx = {c: k for k, c in enumerate(wcells)}
    bidx = {c: k for k, c in enumerate(bcells)}
    B = [[0] * len(bcells) for _ in wcells]
    for (i, j) in wcells:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                B[widx[(i, j)]][bidx[nb]] = hsign(j) if di != 0 else 1
    return B, js, W, Bl, widx, bidx


def blk(B, widx, bidx, wl, bl):
    return [[B[widx[c]][bidx[d]] for d in bl] for c in wl]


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


def matmul(A, B):
    if not A or not B:
        return []
    m, k, nn = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(nn)]
            for i in range(m)]


def schur_chain(n):
    B, js, W, Bl, widx, bidx = build(n)
    D = {j: blk(B, widx, bidx, [(i, j) for i in W[j]], [(i, j) for i in Bl[j]])
         for j in js}
    S = [[Fraction(x) for x in row] for row in D[js[0]]]
    out = [(js[0], S)]
    for t in range(len(js) - 1):
        j, jn = js[t], js[t + 1]
        U = blk(B, widx, bidx, [(i, j) for i in W[j]], [(i, jn) for i in Bl[jn]])
        L = blk(B, widx, bidx, [(i, jn) for i in W[jn]], [(i, j) for i in Bl[j]])
        Sinv = inv_frac(S)
        corr = matmul(matmul([[Fraction(x) for x in r] for r in L], Sinv),
                      [[Fraction(x) for x in r] for r in U])
        S = [[Fraction(D[jn][a][c]) - corr[a][c] for c in range(len(D[jn][0]))]
             for a in range(len(D[jn]))]
        out.append((jn, S))
    return B, js, out


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=== A. row-grading structure ===")
    for n in range(1, min(nmax, 6) + 1):
        B, js, W, Bl, widx, bidx = build(n)
        sizes = [len(W[j]) for j in js]
        print(f"  n={n}: rows j={js[0]}..{js[-1]}  s_j={sizes}"
              f"  |W|={len(widx)} |B|={len(bidx)}")
        bad = []
        for j in js:
            for k in js:
                if abs(j - k) <= 1:
                    continue
                M = blk(B, widx, bidx, [(i, j) for i in W[j]],
                        [(i, k) for i in Bl[k]])
                if any(x != 0 for row in M for x in row):
                    bad.append((j, k))
        print(f"        nonzero blocks with |j-k|>1: {bad}"
              f"  -> block tridiagonal = {not bad}")
        okD = True
        for j in js:
            D = blk(B, widx, bidx, [(i, j) for i in W[j]], [(i, j) for i in Bl[j]])
            s = len(D)
            for a in range(s):
                for b in range(s):
                    want = hsign(j) if (b == a or b == a - 1) else 0
                    if D[a][b] != want:
                        okD = False
        print(f"        D_j == (-1)^j * staircase(diag+subdiag): {okD}")
        okU = True
        for t in range(len(js) - 1):
            j, jn = js[t], js[t + 1]
            U = blk(B, widx, bidx, [(i, j) for i in W[j]], [(i, jn) for i in Bl[jn]])
            L = blk(B, widx, bidx, [(i, jn) for i in W[jn]], [(i, j) for i in Bl[j]])
            for M in (U, L):
                for row in M:
                    if sum(1 for x in row if x != 0) > 1 or any(x not in (0, 1) for x in row):
                        okU = False
        print(f"        U_j, L_j are 0/1 partial identities: {okU}")
    print()

    print("=== B. det B_n (row grading) ===")
    prev = None
    for n in range(1, nmax + 1):
        B, js, W, Bl, widx, bidx = build(n)
        d = det_frac(B)
        r = "" if prev is None else f"  ratio={Fraction(d, prev)}"
        print(f"  n={n}: det B_n = {d}{r}"
              f"   |det|==2^(n(n+1)/2)={abs(d) == 2 ** (n * (n + 1) // 2)}")
        prev = d
    print()

    print("=== C. Schur complements S_j (row by row) ===")
    for n in range(1, min(nmax, 6) + 1):
        B, js, out = schur_chain(n)
        dets = [det_frac(S) for (_, S) in out]
        prod = Fraction(1)
        for d in dets:
            prod *= d
        dB = det_frac(B)
        print(f"  n={n}: det S_j = {[str(d) for d in dets]}")
        print(f"        product = {prod}   det B_n = {dB}   match={prod == dB}")
    print()

    print("=== D. S_j matrices (n=3) ===")
    B, js, out = schur_chain(3)
    for (j, S) in out:
        print(f"  j={j}: S = {[[str(x) for x in r] for r in S]}")


if __name__ == "__main__":
    main()
