"""
lemma4_v9.py -- Lemma 4: exact structural re-establishment.  REAL RUNS ONLY.

Gauge used throughout (the "row gauge"):
    horizontal edge in row j  ->  sign (-1)^j
    vertical edge             ->  sign +1

Panels
  A  row-graded block structure of B_n: block tridiagonal in j, form of D_j,
     form of the off-diagonal blocks U_j / L_j.
  B  det B_n (row grading), ratios det B_n / det B_{n-1}, |det| vs 2^(n(n+1)/2).
  C  row-graded Schur chain S_j: determinants, and the matrices for small n.
  D  u-graded (level) structure: level sizes, block sizes, block patterns.
  E  u-graded determinant vs row-graded determinant (permutation sign).
  F  Kasteleyn face-parity check for the row gauge (Lemma 2 support).
"""
import sys
from fractions import Fraction


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def hsign(j):
    return -1 if (j % 2) else 1


def build(n, key):
    cs = cells(n)
    white = sorted([c for c in cs if (c[0] + c[1]) % 2 == 0], key=key)
    black = sorted([c for c in cs if (c[0] + c[1]) % 2 == 1], key=key)
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                B[widx[(i, j)]][bidx[nb]] = hsign(j) if di != 0 else 1
    return B, white, black


ROWKEY = lambda c: (c[1], c[0])
UKEY = lambda c: (c[0] + c[1], c[0])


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


def mm(A, B):
    if not A or not B:
        return []
    m, k, nn = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(nn)]
            for i in range(m)]


def sub(M, rows, cols):
    return [[M[a][b] for b in cols] for a in rows]


# ---------------------------------------------------------------- panel A
def panel_A(nmax):
    print("=== A. row-graded block structure ===")
    for n in range(1, nmax + 1):
        B, white, black = build(n, ROWKEY)
        js = sorted({c[1] for c in white})
        Wj = {j: [k for k, c in enumerate(white) if c[1] == j] for j in js}
        Bj = {j: [k for k, c in enumerate(black) if c[1] == j] for j in js}
        sizes = [len(Wj[j]) for j in js]
        # block tridiagonal?
        bad = []
        for j in js:
            for k in js:
                if abs(j - k) <= 1:
                    continue
                if any(x != 0 for row in sub(B, Wj[j], Bj[k]) for x in row):
                    bad.append((j, k))
        # D_j form
        dform = []
        for j in js:
            D = sub(B, Wj[j], Bj[j])
            s = len(D)
            sub_d = all(D[a][b] == (hsign(j) if b == a else 0)
                        for a in range(s) for b in range(s))
            sup_d = all(D[a][b] == (hsign(j) if b == a + 1 else 0)
                        for a in range(s) for b in range(s))
            dform.append("sub" if sub_d else ("sup" if sup_d else "OTHER"))
        # U/L form: each row at most one nonzero, entries in {0,1}
        okU = True
        for t in range(len(js) - 1):
            for M in (sub(B, Wj[js[t]], Bj[js[t + 1]]),
                      sub(B, Wj[js[t + 1]], Bj[js[t]])):
                for row in M:
                    if sum(1 for x in row if x != 0) > 1 or any(x not in (0, 1) for x in row):
                        okU = False
        print(f"  n={n}: j={js[0]}..{js[-1]} s_j={sizes} |W|={len(white)} |B|={len(black)}")
        print(f"        block-tridiagonal={not bad}  D_j form={dform}  U/L 0-1 partial-id={okU}")
    print()


# ---------------------------------------------------------------- panel B
def panel_B(nmax):
    print("=== B. det B_n (row grading) ===")
    prev = None
    for n in range(1, nmax + 1):
        B, _, _ = build(n, ROWKEY)
        d = det_frac(B)
        r = "" if prev is None else f"  ratio={Fraction(d, prev)}"
        print(f"  n={n}: det B_n = {d}{r}"
              f"   |det|==2^(n(n+1)/2)={abs(d) == 2 ** (n * (n + 1) // 2)}")
        prev = d
    print()


# ---------------------------------------------------------------- panel C
def schur_chain(n):
    B, white, black = build(n, ROWKEY)
    js = sorted({c[1] for c in white})
    Wj = {j: [k for k, c in enumerate(white) if c[1] == j] for j in js}
    Bj = {j: [k for k, c in enumerate(black) if c[1] == j] for j in js}
    S = [[Fraction(x) for x in row] for row in sub(B, Wj[js[0]], Bj[js[0]])]
    out = [(js[0], S)]
    for t in range(len(js) - 1):
        j, jn = js[t], js[t + 1]
        U = [[Fraction(x) for x in row] for row in sub(B, Wj[j], Bj[jn])]
        L = [[Fraction(x) for x in row] for row in sub(B, Wj[jn], Bj[j])]
        D = [[Fraction(x) for x in row] for row in sub(B, Wj[jn], Bj[jn])]
        Sinv = inv_frac(S)
        if Sinv is None:
            out.append((jn, None))
            break
        corr = mm(mm(L, Sinv), U)
        S = [[D[a][c] - corr[a][c] for c in range(len(D[0]))] for a in range(len(D))]
        out.append((jn, S))
    return B, js, out


def panel_C(nmax):
    print("=== C. row-graded Schur chain S_j ===")
    for n in range(1, nmax + 1):
        B, js, out = schur_chain(n)
        dets = [det_frac(S) if S is not None else None for (_, S) in out]
        prod = Fraction(1)
        for d in dets:
            if d is None:
                prod = None
                break
            prod *= d
        dB = det_frac(B)
        print(f"  n={n}: det S_j = {[str(d) for d in dets]}")
        print(f"        product={prod}  det B_n={dB}  match={prod == dB}")
    print("  --- S_j matrices, n=3 ---")
    B, js, out = schur_chain(3)
    for (j, S) in out:
        print(f"    j={j}: {[[str(x) for x in r] for r in S]}")
    print()


# ---------------------------------------------------------------- panel D
def panel_D(nmax):
    print("=== D. u-graded (level) structure ===")
    for n in range(1, nmax + 1):
        B, white, black = build(n, UKEY)
        tw = sorted({c[0] + c[1] for c in white})
        tb = sorted({c[0] + c[1] for c in black})
        mw = {t: sum(1 for c in white if c[0] + c[1] == t) for t in tw}
        mb = {t: sum(1 for c in black if c[0] + c[1] == t) for t in tb}
        allt = sorted(set(tw) | set(tb))
        sizes = [(t, mw.get(t, 0) + mb.get(t, 0)) for t in allt]
        print(f"  n={n}: levels t={allt[0]}..{allt[-1]}  sizes={[s for (_, s) in sizes]}")
        print(f"        white levels {tw} sizes {[mw[t] for t in tw]}")
        print(f"        black levels {tb} sizes {[mb[t] for t in tb]}")
        # block pattern: which (white level, black level) blocks are nonzero
        Wt = {t: [k for k, c in enumerate(white) if c[0] + c[1] == t] for t in tw}
        Bt = {t: [k for k, c in enumerate(black) if c[0] + c[1] == t] for t in tb}
        pat = []
        for t in tw:
            for u in tb:
                M = sub(B, Wt[t], Bt[u])
                if any(x != 0 for row in M for x in row):
                    pat.append((t, u))
        print(f"        nonzero (white t, black u) blocks: {pat}")
    print()


# ---------------------------------------------------------------- panel E
def panel_E(nmax):
    print("=== E. u-graded vs row-graded determinant ===")
    for n in range(1, nmax + 1):
        Br, _, _ = build(n, ROWKEY)
        Bu, _, _ = build(n, UKEY)
        dr, du = det_frac(Br), det_frac(Bu)
        print(f"  n={n}: det(row)={dr}  det(u)={du}  ratio={Fraction(du, dr)}")
    print()


# ---------------------------------------------------------------- panel F
def panel_F(nmax):
    print("=== F. Kasteleyn face parity (row gauge) ===")
    for n in range(1, nmax + 1):
        cs = set(cells(n))
        faces = 0
        bad = 0
        for (i, j) in cs:
            if (i + 1, j) in cs and (i, j + 1) in cs and (i + 1, j + 1) in cs:
                faces += 1
                neg = 0
                if hsign(j) == -1:
                    neg += 1
                if hsign(j + 1) == -1:
                    neg += 1
                if neg % 2 != 1:
                    bad += 1
        print(f"  n={n}: bounded faces={faces}  faces with even #(-1 edges)={bad}"
              f"  -> good signing={bad == 0}")
    print()


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    panel_A(min(nmax, 7))
    panel_B(min(nmax, 8))
    panel_C(min(nmax, 5))
    panel_D(min(nmax, 5))
    panel_E(min(nmax, 6))
    panel_F(min(nmax, 6))


if __name__ == "__main__":
    main()
