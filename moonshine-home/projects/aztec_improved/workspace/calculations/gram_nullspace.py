"""
Diagnose WHY every larger-side Gram determinant vanishes.

gram_blocks3.py (real run) showed det(gram_large(M)) = 0 for ALL four block
families and all k = 1..8.  This script exhibits the null vectors explicitly
and computes ranks, confirming the vanishing is structural (rank deficiency).

Key structural facts to confirm:
  A_k  (k x (k+1)): rows are e_{r+1} - e_r  =>  row sums 0  =>  (1,..,1) in kernel
  Ct_k (k x (k+1)): rows are e_r + e_{r+1}  =>  alternating sum 0
  C_k  ((k+1) x k): columns are e_r + e_{r+1} => column rank k, so C_k C_k^T
                    is (k+1)x(k+1) of rank k => singular
  D_k  ((k+1) x k): columns are e_r - e_{r+1} => same, rank k => singular
"""

from fractions import Fraction


def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]


def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]


def Ct_k(k):
    return [[(1 if (c == r or c == r + 1) else 0) for c in range(k + 1)]
            for r in range(k)]


def D_k(k):
    return [[(1 if c == r else (-1 if c == r - 1 else 0)) for c in range(k)]
            for r in range(k + 1)]


def rref(M):
    A = [[Fraction(x) for x in row] for row in M]
    r, c = len(A), len(A[0]) if A else 0
    piv_cols = []
    row = 0
    for col in range(c):
        piv = None
        for i in range(row, r):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[row], A[piv] = A[piv], A[row]
        pv = A[row][col]
        A[row] = [x / pv for x in A[row]]
        for i in range(r):
            if i != row and A[i][col] != 0:
                f = A[i][col]
                A[i] = [A[i][j] - f * A[row][j] for j in range(c)]
        piv_cols.append(col)
        row += 1
        if row == r:
            break
    return A, piv_cols


def rank(M):
    return len(rref(M)[1])


def null_vector(M):
    """Nonzero v with M v = 0, or None if kernel is trivial."""
    A, piv_cols = rref(M)
    c = len(M[0])
    free = [j for j in range(c) if j not in piv_cols]
    if not free:
        return None
    f = free[0]
    v = [Fraction(0)] * c
    v[f] = Fraction(1)
    for i, pc in enumerate(piv_cols):
        v[pc] = -A[i][f]
    return v


def main():
    print("=== (A) null vectors of the block rows (M v = 0) ===")
    for name, f in [("A", A_k), ("C", C_k), ("Ct", Ct_k), ("D", D_k)]:
        for k in (2, 3, 4):
            M = f(k)
            v = null_vector(M)
            if v is None:
                print(f"  {name}_{k}: rows={len(M)} cols={len(M[0])} "
                      f"kernel trivial (full column rank)")
            else:
                check = [sum(M[i][j] * v[j] for j in range(len(v)))
                         for i in range(len(M))]
                print(f"  {name}_{k}: rows={len(M)} cols={len(M[0])} "
                      f"null v={[str(x) for x in v]}  Mv={[str(x) for x in check]}")

    print("\n=== (B) rank of each block vs dimensions ===")
    for name, f in [("A", A_k), ("C", C_k), ("Ct", Ct_k), ("D", D_k)]:
        for k in (2, 3, 4, 5):
            M = f(k)
            r, c = len(M), len(M[0])
            rk = rank(M)
            print(f"  {name}_{k}: {r}x{c}  rank={rk}  min(r,c)={min(r,c)}  "
                  f"full_row_rank={rk == r}  full_col_rank={rk == c}")

    print("\n=== (C) rank of the larger-side Gram matrix ===")
    def matmul(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(len(Y)))
                 for j in range(len(Y[0]))] for i in range(len(X))]

    def transpose(X):
        return [list(r) for r in zip(*X)]

    for name, f in [("A", A_k), ("C", C_k), ("Ct", Ct_k), ("D", D_k)]:
        for k in (2, 3, 4, 5):
            M = f(k)
            r, c = len(M), len(M[0])
            G = matmul(transpose(M), M) if c > r else matmul(M, transpose(M))
            print(f"  {name}_{k}: gram size {len(G)}x{len(G[0])}  "
                  f"rank={rank(G)}  singular={rank(G) < len(G)}")


if __name__ == "__main__":
    main()
