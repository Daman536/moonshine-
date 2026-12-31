"""
Algebraic facts about the block families A_k, C_k, D_k that a proof of
Lemma 4 would need.  All exact integer arithmetic.

  A_k : k x (k+1),  A[r][r] = -1, A[r][r+1] = +1
  C_k : (k+1) x k,  C[r][r] = +1, C[r+1][r] = +1
  D_k : (k+1) x k,  D[r][r] = +1, D[r+1][r] = -1

Shapes:  A_k is k x (k+1);  C_k, D_k are (k+1) x k.
So the well-defined products are:
  A_k C_k   : k x k
  A_k D_k   : k x k
  C_k^T A_k : (k+1) x (k+1)   [C^T is k x (k+1), A is k x (k+1)]  -- NOT defined
Actually C^T is k x (k+1) and A is k x (k+1): inner dims (k+1) vs k -> undefined.
The defined ones are A C, A D (k x k), and C^T C, D^T D, C^T D, D^T C (k x k).
"""

from fractions import Fraction


def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]


def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]


def D_k(k):
    return [[(1 if c == r else (-1 if c == r - 1 else 0)) for c in range(k)]
            for r in range(k + 1)]


def T(M):
    return [list(r) for r in zip(*M)]


def mul(X, Y):
    n, m, p = len(X), len(Y), len(Y[0])
    assert len(X[0]) == m, f"inner dims {len(X[0])} vs {m}"
    return [[sum(X[i][t] * Y[t][j] for t in range(m)) for j in range(p)]
            for i in range(n)]


def rank(M):
    M = [[Fraction(x) for x in row] for row in M]
    rows, cols = len(M), len(M[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == rows:
            break
    return r


def det(M):
    M = [[Fraction(x) for x in row] for row in M]
    n = len(M)
    d = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        d *= M[c][c]
        pv = M[c][c]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return d


def show(name, M):
    print(f"  {name} = {M}")


print("=" * 70)
print("Block algebra: A_k, C_k, D_k")
print("=" * 70)

for k in range(1, 8):
    A, C, D = A_k(k), C_k(k), D_k(k)
    print(f"\n--- k = {k} ---")
    print(f"  shapes: A {len(A)}x{len(A[0])}, C {len(C)}x{len(C[0])}, "
          f"D {len(D)}x{len(D[0])}")
    print(f"  ranks:  rank A = {rank(A)}, rank C = {rank(C)}, rank D = {rank(D)}")

    AC = mul(A, C)
    AD = mul(A, D)
    CtC = mul(T(C), C)
    DtD = mul(T(D), D)
    CtD = mul(T(C), D)
    DtC = mul(T(D), C)

    show("A_k C_k", AC)
    show("A_k D_k", AD)
    show("C_k^T C_k", CtC)
    show("D_k^T D_k", DtD)
    show("C_k^T D_k", CtD)
    show("D_k^T C_k", DtC)

    print(f"  det(A C) = {det(AC)}, det(A D) = {det(AD)}")
    print(f"  det(C^T C) = {det(CtC)}, det(D^T D) = {det(DtD)}")
    print(f"  det(C^T D) = {det(CtD)}, det(D^T C) = {det(DtC)}")

    I = [[1 if i == j else 0 for j in range(k)] for i in range(k)]
    mI = [[-1 if i == j else 0 for j in range(k)] for i in range(k)]
    print(f"  A_k C_k == -I ? {AC == mI}")
    print(f"  A_k D_k == -I ? {AD == mI}")
    print(f"  A_k D_k == +I ? {AD == I}")
    print(f"  C_k^T C_k == 2I ? {CtC == [[2 if i == j else 0 for j in range(k)] for i in range(k)]}")
    print(f"  D_k^T D_k == 2I ? {DtD == [[2 if i == j else 0 for j in range(k)] for i in range(k)]}")
