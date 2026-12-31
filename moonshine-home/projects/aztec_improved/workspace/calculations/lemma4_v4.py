"""
lemma4_v4.py -- Lemma 4, step 4.

Panel A: ring / inner Schur decomposition of B_n.
         Ring R_n = AZ(n) \\ AZ(n-1) has 4n cells (2n white, 2n black).
         Order B_n = [[A, C], [E, M]] with A = ring block, M = inner block.
         det B_n = det(A) * det(M - E A^{-1} C).
         Question: what is S := M - E A^{-1} C ?  Is it (a gauge transform of)
         B_{n-1}, or a scaled version?

Panel B: exact rational Schur complements S_j in the row-graded ordering
         (no integrality assumption) -- to read off the denominator pattern.

Panel C: leading principal minors of the row-graded B_n.

Panel D: ring subgraph degrees (is the ring a cycle C_{4n}?).
"""
import sys
from fractions import Fraction


def sgn(j):
    return -1 if (j % 2) else 1


def cells(n):
    if n <= 0:
        return []
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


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


# ---------------- exact linear algebra ----------------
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
    m, k, nn = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(nn)]
            for i in range(m)]


def msub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def submat(B, rows, cols):
    return [[B[r][c] for c in cols] for r in rows]


def diag_gauge_check(S, T):
    """Is S = diag(r) T diag(c) with r, c rational?  Returns (r, c) or None."""
    if len(S) != len(T):
        return None
    m = len(S)
    k = len(S[0]) if m else 0
    if k != (len(T[0]) if T else 0):
        return None
    r = [None] * m
    c = [None] * k
    for a in range(m):
        for b in range(k):
            if T[a][b] != 0:
                q = Fraction(S[a][b], T[a][b])
                if r[a] is None and c[b] is None:
                    r[a], c[b] = q, Fraction(1)
                elif r[a] is None:
                    r[a] = q / c[b]
                elif c[b] is None:
                    c[b] = q / r[a]
                elif r[a] * c[b] != q:
                    return None
    for a in range(m):
        if r[a] is None:
            r[a] = Fraction(1)
    for b in range(k):
        if c[b] is None:
            c[b] = Fraction(1)
    for a in range(m):
        for b in range(k):
            if S[a][b] != r[a] * T[a][b] * c[b]:
                return None
    return (r, c)


def rowblocks(n, gauge="simple"):
    B, white, black = build(n, key=lambda c: (c[1], c[0]), gauge=gauge)
    rj, cj = {}, {}
    for k, c in enumerate(white):
        rj.setdefault(c[1], []).append(k)
    for k, c in enumerate(black):
        cj.setdefault(c[1], []).append(k)
    js = sorted(set(rj) | set(cj))
    return B, white, black, rj, cj, js


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=== A. ring / inner Schur decomposition (row-graded, simple gauge) ===")
    for n in range(2, nmax + 1):
        B, white, black = build(n, key=lambda c: (c[1], c[0]), gauge="simple")
        inner = set(cells(n - 1))
        rr = [k for k, c in enumerate(white) if c not in inner]
        ri = [k for k, c in enumerate(white) if c in inner]
        cr = [k for k, c in enumerate(black) if c not in inner]
        ci = [k for k, c in enumerate(black) if c in inner]
        A = submat(B, rr, cr)
        C = submat(B, rr, ci)
        E = submat(B, ri, cr)
        M = submat(B, ri, ci)
        dA = det_frac(A)
        dM = det_frac(M)
        Ai = inv_frac(A)
        S = msub(M, matmul(matmul(E, Ai), C))
        dS = det_frac(S)
        Bp, wp, bp = build(n - 1, key=lambda c: (c[1], c[0]), gauge="simple")
        dBp = det_frac(Bp)
        dBn = det_frac(B)
        print(f"  n={n}: ring {len(rr)}x{len(cr)}  detA={dA}  detM={dM}  detS={dS}")
        print(f"        detB_{n-1}={dBp}  detB_n={dBn}  detS/detBprev={dS / dBp}"
              f"   detA*detS/detB_n={dA * dS / dBn}")
        eq = (len(S) == len(Bp) and
              all(S[a][b] == Bp[a][b] for a in range(len(S)) for b in range(len(S))))
        print(f"        S == B_{n-1} exactly: {eq}")
        g = diag_gauge_check(S, Bp)
        if g is None:
            print("        S == diag(r) B_{n-1} diag(c): NO")
        else:
            r, c = g
            print(f"        S == diag(r) B_{{n-1}} diag(c): YES  r={[str(x) for x in r]}")
            print(f"                                        c={[str(x) for x in c]}")

    print()
    print("=== B. exact rational Schur complements S_j (row-graded) ===")
    for n in range(1, min(nmax, 4) + 1):
        B, white, black, rj, cj, js = rowblocks(n)
        S = {}
        ok = True
        for idx, j in enumerate(js):
            D = submat(B, rj[j], cj[j])
            if idx == 0:
                S[j] = [[Fraction(x) for x in row] for row in D]
            else:
                jp = js[idx - 1]
                L = submat(B, rj[j], cj[jp])
                U = submat(B, rj[jp], cj[j])
                Spi = inv_frac(S[jp])
                if Spi is None:
                    ok = False
                    break
                S[j] = msub(D, matmul(matmul(L, Spi), U))
        if not ok:
            print(f"  n={n}: singular")
            continue
        dsj = [det_frac(S[j]) for j in js]
        prod = Fraction(1)
        for d in dsj:
            prod *= d
        print(f"  n={n}: m_j={[len(S[j]) for j in js]}  det S_j={[str(d) for d in dsj]}"
              f"  prod={prod}  detB_n={det_frac(B)}")
        if n <= 3:
            for j in js:
                print(f"      S_{j} = {[[str(x) for x in row] for row in S[j]]}")

    print()
    print("=== C. leading principal minors, row-graded ===")
    for n in (4, 5):
        B, white, black, rj, cj, js = rowblocks(n)
        cum = 0
        out = []
        for j in js:
            cum += len(rj[j])
            out.append((j, cum, det_frac(submat(B, list(range(cum)), list(range(cum))))))
        print(f"  n={n}: " + "   ".join(f"(j={j},k={k}):{d}" for j, k, d in out))

    print()
    print("=== D. ring subgraph degrees (cycle check) ===")
    for n in range(2, min(nmax, 5) + 1):
        cs = set(cells(n))
        ring = cs - set(cells(n - 1))
        degs = {}
        for (i, j) in ring:
            d = sum(1 for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1))
                    if (i + di, j + dj) in ring)
            degs[d] = degs.get(d, 0) + 1
        print(f"  n={n}: |ring|={len(ring)}  degree histogram={degs}")


if __name__ == "__main__":
    main()
