"""
block_transfer.py

Goal: exploit the verified block-tridiagonal structure of the Kasteleyn matrix K_n
in the t = i+j grading, and test whether det K_n satisfies a transfer recursion
whose transfer matrices depend only on the block index k (not on n).

Verified block families (from print_blocks.py output):
  A_k  in Z^{k x (k+1)}:  -1 on diagonal, +1 on superdiagonal
  C_k  in Z^{(k+1) x k}:  +1 on diagonal, +1 on subdiagonal
  C_k^T in Z^{k x (k+1)}: +1 on diagonal, +1 on superdiagonal
  D_k  in Z^{(k+1) x k}:  +1 on diagonal, -1 on subdiagonal

Pattern:
  odd  n: levels n, n+1, n, ..., n  with blocks A_n, C_n, A_n, C_n, ...
  even n: levels n, n+1, n, ..., n  with blocks C_n^T, D_n, C_n^T, D_n, ...

We (1) rebuild K_n from these blocks, (2) check det equals the full Kasteleyn det,
(3) test candidate transfer recursions.
"""
import sys
from fractions import Fraction


def A(k):
    """k x (k+1): -1 diag, +1 superdiag."""
    M = [[0] * (k + 1) for _ in range(k)]
    for i in range(k):
        M[i][i] = -1
        M[i][i + 1] = 1
    return M


def C(k):
    """(k+1) x k: +1 diag, +1 subdiag."""
    M = [[0] * k for _ in range(k + 1)]
    for i in range(k):
        M[i][i] = 1
        M[i + 1][i] = 1
    return M


def Ct(k):
    """k x (k+1): +1 diag, +1 superdiag."""
    M = [[0] * (k + 1) for _ in range(k)]
    for i in range(k):
        M[i][i] = 1
        M[i][i + 1] = 1
    return M


def D(k):
    """(k+1) x k: +1 diag, -1 subdiag."""
    M = [[0] * k for _ in range(k + 1)]
    for i in range(k):
        M[i][i] = 1
        M[i + 1][i] = -1
    return M


def transpose(M):
    return [list(r) for r in zip(*M)]


def build_block_matrix(n):
    """Assemble the block-tridiagonal matrix from the verified families."""
    sizes = []
    for t in range(-n, n + 1):
        sizes.append(n if (t + n) % 2 == 0 else n + 1)
    # blocks between level j and j+1
    blocks = []
    for j in range(len(sizes) - 1):
        k = min(sizes[j], sizes[j + 1])
        if n % 2 == 1:
            blocks.append(A(k) if j % 2 == 0 else C(k))
        else:
            blocks.append(Ct(k) if j % 2 == 0 else D(k))
    # assemble
    N = sum(sizes)
    M = [[0] * N for _ in range(N)]
    off = [0]
    for s in sizes:
        off.append(off[-1] + s)
    for j, B in enumerate(blocks):
        r0, c0 = off[j], off[j + 1]
        for a in range(len(B)):
            for b in range(len(B[0])):
                M[r0 + a][c0 + b] = B[a][b]
    return M, sizes


def det_bareiss(M):
    """Exact integer determinant via fraction-free Bareiss elimination."""
    n = len(M)
    if n == 0:
        return 1
    A_ = [[Fraction(x) for x in row] for row in M]
    sign = 1
    prev = Fraction(1)
    for k in range(n - 1):
        if A_[k][k] == 0:
            piv = None
            for i in range(k + 1, n):
                if A_[i][k] != 0:
                    piv = i
                    break
            if piv is None:
                return 0
            A_[k], A_[piv] = A_[piv], A_[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A_[i][j] = (A_[i][j] * A_[k][k] - A_[i][k] * A_[k][j]) / prev
        prev = A_[k][k]
        for i in range(k + 1, n):
            A_[i][k] = Fraction(0)
        for j in range(k + 1, n):
            A_[k][j] = A_[k][j]
    return sign * A_[n - 1][n - 1]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("n  |det K_n(blocks)|   2^(n(n+1)/2)   match")
    for n in range(1, nmax + 1):
        M, sizes = build_block_matrix(n)
        d = det_bareiss(M)
        target = 2 ** (n * (n + 1) // 2)
        print(f"{n:2d} {abs(d):20d} {target:15d}   {abs(d) == target}")


if __name__ == "__main__":
    main()
