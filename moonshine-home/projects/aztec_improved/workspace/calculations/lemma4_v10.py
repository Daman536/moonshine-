"""
lemma4_v10.py -- Lemma 4: the PEELING decomposition.  REAL RUNS ONLY.

Gauge: horizontal edge in row j -> (-1)^j ; vertical edge -> +1.

Central structural claim to be TESTED here (not assumed):
  AZ(n-1) is obtained from AZ(n) by deleting, in every row j, the two extreme
  cells i = -s_j and i = s_j - 1.  Hence, ordering rows of B_n as
  (boundary white cells | interior white cells) and columns as
  (boundary black cells | interior black cells), with boundary = AZ(n) \\ AZ(n-1),

      B_n = [[ A , C ],
             [ D , B_{n-1} ]]

  with A of size 2n x 2n.  If additionally A = 0 (boundary cells are never
  adjacent to each other), then

      det B_n = det(B_{n-1}) * det( - C B_{n-1}^{-1} D ),

  and Lemma 4 reduces to the 2n x 2n determinant  det(-C B_{n-1}^{-1} D) = +-2^n.

Panels
  A  AZ(n-1) subset AZ(n) and the exact difference; boundary colour counts.
  B  block forms D_j, U_j, L_j in the row grading (correct test).
  C  the peeling decomposition: A == 0 ?  M == B_{n-1} ?  det(-C M^{-1} D) = ?
  D  the matrix -C M^{-1} D printed for small n.
  E  Smith normal form of B_n.
"""
import sys
from fractions import Fraction


def cells(n):
    if n <= 0:
        return set()
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def hsign(j):
    return -1 if (j % 2) else 1


ROWKEY = lambda c: (c[1], c[0])


def build(n, key=ROWKEY):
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


# ---------------------------------------------------------------- panel A
def panel_A(nmax):
    print("=== A. AZ(n-1) inside AZ(n); the peeled boundary ===")
    for n in range(1, nmax + 1):
        cn, cm = cells(n), cells(n - 1)
        sub = cm <= cn
        bd = cn - cm
        bw = [c for c in bd if (c[0] + c[1]) % 2 == 0]
        bb = [c for c in bd if (c[0] + c[1]) % 2 == 1]
        # per-row check: AZ(n-1) row j = AZ(n) row j minus the two extremes
        ok = True
        for j in range(-n, n):
            rn = sorted(i for (i, jj) in cn if jj == j)
            rm = sorted(i for (i, jj) in cm if jj == j)
            if rn:
                want = rn[1:-1]
            else:
                want = []
            if rm != want:
                ok = False
        print(f"  n={n}: AZ(n-1)<=AZ(n)={sub}  |AZ(n)|={len(cn)} |AZ(n-1)|={len(cm)}"
              f"  |boundary|={len(bd)} (white {len(bw)}, black {len(bb)})")
        print(f"        row-wise 'delete first and last cell' identity: {ok}")
    print()


# ---------------------------------------------------------------- panel B
def panel_B(nmax):
    print("=== B. row-graded block forms (correct test) ===")
    for n in range(1, nmax + 1):
        B, white, black = build(n)
        js = sorted({c[1] for c in white})
        Wj = {j: [k for k, c in enumerate(white) if c[1] == j] for j in js}
        Bj = {j: [k for k, c in enumerate(black) if c[1] == j] for j in js}
        rep = []
        for j in js:
            s = len(Wj[j])
            D = [[B[a][b] for b in Bj[j]] for a in Wj[j]]
            sub = all(D[a][b] == (hsign(j) if b == a else 0) for a in range(s) for b in range(s))
            sup = all(D[a][b] == (hsign(j) if b == a + 1 else 0) for a in range(s) for b in range(s))
            rep.append("I" if sub else ("I+sup" if sup else "?"))
        # U_j / L_j: partial permutation?
        urep = []
        for t in range(len(js) - 1):
            j, jn = js[t], js[t + 1]
            U = [[B[a][b] for b in Bj[jn]] for a in Wj[j]]
            L = [[B[a][b] for b in Bj[j]] for a in Wj[jn]]
            ru = [sum(1 for x in row if x != 0) for row in U]
            rl = [sum(1 for x in row if x != 0) for row in L]
            urep.append((j, sorted(set(ru)), sorted(set(rl))))
        print(f"  n={n}: s_j={[len(Wj[j]) for j in js]}")
        print(f"        D_j forms: {rep}")
        print(f"        (j, rowsums(U_j), rowsums(L_j)): {urep}")
    print()


# ---------------------------------------------------------------- panel C
def peel(n):
    """Return A, C, D, M for the peeling decomposition of B_n."""
    cn, cm = cells(n), cells(n - 1)
    bd = cn - cm
    bw = sorted([c for c in bd if (c[0] + c[1]) % 2 == 0], key=ROWKEY)
    bb = sorted([c for c in bd if (c[0] + c[1]) % 2 == 1], key=ROWKEY)
    iw = sorted([c for c in cm if (c[0] + c[1]) % 2 == 0], key=ROWKEY)
    ib = sorted([c for c in cm if (c[0] + c[1]) % 2 == 1], key=ROWKEY)
    white = bw + iw
    black = bb + ib
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                B[widx[(i, j)]][bidx[nb]] = hsign(j) if di != 0 else 1
    p = len(bw)
    A = [[B[a][b] for b in range(p)] for a in range(p)]
    C = [[B[a][b] for b in range(p, len(black))] for a in range(p)]
    D = [[B[a][b] for b in range(p)] for a in range(p, len(white))]
    M = [[B[a][b] for b in range(p, len(black))] for a in range(p, len(white))]
    return A, C, D, M, p, white, black


def panel_C(nmax):
    print("=== C. peeling decomposition B_n = [[A,C],[D,B_{n-1}]] ===")
    for n in range(1, nmax + 1):
        A, C, D, M, p, white, black = peel(n)
        Azero = all(x == 0 for row in A for x in row)
        # M must equal B_{n-1} built with the same key
        Bm, wm, bm = build(n - 1)
        same = (M == Bm)
        dM = det_frac(M)
        if Azero and dM != 0:
            Minv = inv_frac(M)
            X = mm(mm(C, Minv), D)
            K = [[-x for x in row] for row in X]
            dK = det_frac(K)
            print(f"  n={n}: p={p}  A==0:{Azero}  M==B_(n-1):{same}"
                  f"  det M={dM}  det(-C M^-1 D)={dK}"
                  f"  |.|==2^n:{abs(dK) == 2 ** n}")
        else:
            print(f"  n={n}: p={p}  A==0:{Azero}  M==B_(n-1):{same}  det M={dM}  (skip)")
    print()


# ---------------------------------------------------------------- panel D
def panel_D(nmax):
    print("=== D. the 2n x 2n matrix K = -C M^{-1} D ===")
    for n in range(2, min(nmax, 5) + 1):
        A, C, D, M, p, white, black = peel(n)
        Minv = inv_frac(M)
        X = mm(mm(C, Minv), D)
        K = [[-x for x in row] for row in X]
        print(f"  n={n} (p={p}):")
        for row in K:
            print("     ", [str(x) for x in row])
        print(f"     det = {det_frac(K)}")
    print()


# ---------------------------------------------------------------- panel E
def snf(M):
    """Smith normal form over Z via elementary row/column operations."""
    A = [row[:] for row in M]
    m = len(A)
    nn = len(A[0]) if m else 0
    res = []
    t = 0
    while t < min(m, nn):
        # find a nonzero pivot
        piv = None
        for i in range(t, m):
            for j in range(t, nn):
                if A[i][j] != 0:
                    piv = (i, j)
                    break
            if piv:
                break
        if piv is None:
            break
        i0, j0 = piv
        A[t], A[i0] = A[i0], A[t]
        for r in range(m):
            A[r][t], A[r][j0] = A[r][j0], A[r][t]
        changed = True
        while changed:
            changed = False
            for i in range(t + 1, m):
                if A[i][t] != 0:
                    q = A[i][t] // A[t][t]
                    for j in range(t, nn):
                        A[i][j] -= q * A[t][j]
                    if A[i][t] != 0:
                        A[t], A[i] = A[i], A[t]
                        changed = True
            for j in range(t + 1, nn):
                if A[t][j] != 0:
                    q = A[t][j] // A[t][t]
                    for i in range(t, m):
                        A[i][j] -= q * A[i][t]
                    if A[t][j] != 0:
                        for i in range(m):
                            A[i][t], A[i][j] = A[i][j], A[i][t]
                        changed = True
        if A[t][t] < 0:
            for j in range(t, nn):
                A[t][j] = -A[t][j]
        res.append(A[t][t])
        t += 1
    return res


def panel_E(nmax):
    print("=== E. Smith normal form of B_n ===")
    for n in range(1, nmax + 1):
        B, _, _ = build(n)
        d = snf(B)
        pred = [1] * (n * n) + [2 ** k for k in range(1, n + 1)]
        print(f"  n={n}: SNF = {d}")
        print(f"        predicted 1^(n^2) + 2,4,...,2^n = {pred}   match={d == pred}")
    print()


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    panel_A(min(nmax, 7))
    panel_B(min(nmax, 6))
    panel_C(min(nmax, 7))
    panel_D(min(nmax, 5))
    panel_E(min(nmax, 6))


if __name__ == "__main__":
    main()
