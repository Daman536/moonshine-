"""
lemma4_v3.py -- Lemma 4, step 3: gauge change + row-graded block elimination.

GAUGE.  Use the flat signing
    sigma(edge) = (-1)^j   for horizontal (i-direction) edges lying in row j
    sigma(edge) = +1       for vertical   (j-direction) edges
Flatness: a unit square has bottom horizontal in row j and top horizontal in
row j+1, so the face product is (-1)^j * (-1)^{j+1} * 1 * 1 = -1 = (-1)^{k+1}
with k = 2.  This signing is a gauge transform (row/column sign changes) of the
project signing, hence |det B_n| is unchanged.

NOTE: (-1)**j is a FLOAT for negative j in Python -- always use sgn(j).
"""
import sys
from fractions import Fraction


def sgn(j):
    return -1 if (j % 2) else 1


# ---------------- region ----------------
def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


# ---------------- signings ----------------
def sign_of(i, j, di, dj, gauge):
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


def flatness(n, gauge):
    cs = set(cells(n))
    tot = bad = 0
    for (i, j) in cs:
        if all(c in cs for c in [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]):
            tot += 1
            p = (sign_of(i, j, 1, 0, gauge) * sign_of(i, j + 1, 1, 0, gauge)
                 * sign_of(i, j, 0, 1, gauge) * sign_of(i + 1, j, 0, 1, gauge))
            if p != -1:
                bad += 1
    return tot, bad


# ---------------- linear algebra ----------------
def det(M):
    n = len(M)
    if n == 0:
        return 1
    A = [[Fraction(x) for x in row] for row in M]
    s = 1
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
            s = -s
        for i in range(k + 1, n):
            if A[i][k] != 0:
                f = A[i][k] / A[k][k]
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    v = Fraction(s)
    for k in range(n):
        v *= A[k][k]
    assert v.denominator == 1, f"non-integer det {v}"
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
                A[i] = [a - f * b for a, b in zip(A[i], A[k])]
    return [row[n:] for row in A]


def matmul(A, B):
    m, k, nn = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(nn)]
            for i in range(m)]


def msub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


# ---------------- row-graded blocks ----------------
def rowblocks(n, gauge="simple"):
    B, white, black = build(n, key=lambda c: (c[1], c[0]), gauge=gauge)
    rj, cj = {}, {}
    for k, c in enumerate(white):
        rj.setdefault(c[1], []).append(k)
    for k, c in enumerate(black):
        cj.setdefault(c[1], []).append(k)
    js = sorted(set(rj) | set(cj))
    return B, white, black, rj, cj, js


def schur(n, gauge="simple"):
    B, white, black, rj, cj, js = rowblocks(n, gauge)
    S = {}
    for idx, j in enumerate(js):
        D = [[B[r][c] for c in cj[j]] for r in rj[j]]
        if idx == 0:
            S[j] = D
        else:
            jp = js[idx - 1]
            L = [[B[r][c] for c in cj[jp]] for r in rj[j]]
            U = [[B[r][c] for c in cj[j]] for r in rj[jp]]
            Spi = inv(S[jp])
            if Spi is None:
                return None, js
            S[j] = msub(D, matmul(matmul(L, Spi), U))
    return S, js


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8

    print("=== A. flatness of the two signings ===")
    for g in ("simple", "project"):
        for n in (2, 3, 4):
            tot, bad = flatness(n, g)
            print(f"  gauge={g:8s} n={n}: squares={tot:3d}  non-flat={bad}")

    print()
    print("=== B. det B_n with the simple gauge (row-graded ordering) ===")
    ds = {0: 1}
    for n in range(1, nmax + 1):
        B, w, b = build(n, key=lambda c: (c[1], c[0]), gauge="simple")
        ds[n] = det(B)
    print("  det :", " ".join(f"{ds[n]:>16d}" for n in range(1, nmax + 1)))
    print("  rat :", " ".join(f"{str(Fraction(ds[n], ds[n - 1])):>16s}"
                              for n in range(1, nmax + 1)))
    print("  |det| == 2^(n(n+1)/2):",
          all(abs(ds[n]) == 2 ** (n * (n + 1) // 2) for n in range(1, nmax + 1)))

    print()
    print("=== C. row-graded block structure (simple gauge) ===")
    for n in (2, 3, 4):
        B, white, black, rj, cj, js = rowblocks(n)
        print(f"  n={n}: js={js}  m_j={[len(rj[j]) for j in js]}")
        for j in js:
            D = [[B[r][c] for c in cj[j]] for r in rj[j]]
            print(f"     D_{j} = {D}")
        for idx in range(1, len(js)):
            j, jp = js[idx], js[idx - 1]
            L = [[B[r][c] for c in cj[jp]] for r in rj[j]]
            U = [[B[r][c] for c in cj[j]] for r in rj[jp]]
            print(f"     L_{j} = {L}   U_{jp} = {U}")

    print()
    print("=== D. Schur complements S_j (simple gauge) ===")
    for n in range(1, min(nmax, 5) + 1):
        S, js = schur(n)
        if S is None:
            print(f"  n={n}: singular")
            continue
        dsj = [det(S[j]) for j in js]
        prod = 1
        for d in dsj:
            prod *= d
        B, w, b = build(n, key=lambda c: (c[1], c[0]), gauge="simple")
        integral = all(all(Fraction(x).denominator == 1 for x in row)
                       for j in js for row in S[j])
        print(f"  n={n}: m_j={[len(S[j]) for j in js]}")
        print(f"        det S_j = {dsj}   prod={prod}   det B_n={det(B)}   "
              f"match={prod == det(B)}   integral={integral}")
        if n <= 3:
            for j in js:
                print(f"        S_{j} = {[[str(x) for x in row] for row in S[j]]}")

    print()
    print("=== E. u-grading blocks, simple gauge, n=3 ===")
    B, white, black = build(3, key=lambda c: (c[0] + c[1], c[0] - c[1]), gauge="simple")
    ridx, cidx = {}, {}
    for k, c in enumerate(white):
        ridx.setdefault(c[0] + c[1], []).append(k)
    for k, c in enumerate(black):
        cidx.setdefault(c[0] + c[1], []).append(k)
    print("  row levels:", {u: len(v) for u, v in sorted(ridx.items())})
    print("  col levels:", {u: len(v) for u, v in sorted(cidx.items())})
    for a in sorted(ridx):
        for b in sorted(cidx):
            blk = [[B[i][j] for j in cidx[b]] for i in ridx[a]]
            if any(any(x != 0 for x in row) for row in blk):
                print(f"  block (row u={a}, col u={b}) {len(blk)}x{len(blk[0])}:")
                for row in blk:
                    print("     ", row)


if __name__ == "__main__":
    main()
