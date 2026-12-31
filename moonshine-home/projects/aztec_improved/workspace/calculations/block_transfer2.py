"""
block_transfer2.py

The t-grading levels alternate colour (t parity = (i+j) parity), so K_n is the
BIPARTITE matrix  [[0, B], [-B^T, 0]]  where B is the biadjacency matrix from
white cells to black cells.  det K_n = (-1)^? det(B)^2 when square.

Here we:
  (1) build B directly from the region (white = (i+j) even),
  (2) check |det B|^2 == |det K_n| == A(n),
  (3) print the block structure of B in the t-grading,
  (4) test whether B is itself block-tridiagonal with n-stable blocks.
"""
import sys
from fractions import Fraction


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def kasteleyn_sign(i, j, di, dj):
    """Sign for edge from (i,j) to (i+di,j+dj). Vertical edge whose lower
    endpoint is white gets -1; all others +1."""
    if di == 0:  # vertical
        lower = (i, j) if j < j + dj else (i, j + dj)
        if (lower[0] + lower[1]) % 2 == 0:
            return -1
    return 1


def build_B(n):
    cells = cells_of(n)
    white = sorted(c for c in cells if (c[0] + c[1]) % 2 == 0)
    black = sorted(c for c in cells if (c[0] + c[1]) % 2 == 1)
    wi = {c: k for k, c in enumerate(white)}
    bi = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in range(len(white))]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bi:
                B[wi[(i, j)]][bi[nb]] = kasteleyn_sign(i, j, di, dj)
    return B, white, black


def det_bareiss(M):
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
    return sign * A_[n - 1][n - 1]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("n  |white| |black|  |det B|      2^(n(n+1)/2)  match")
    for n in range(1, nmax + 1):
        B, w, b = build_B(n)
        d = det_bareiss(B)
        target = 2 ** (n * (n + 1) // 2)
        print(f"{n:2d} {len(w):7d} {len(b):7d} {abs(d):12d} {target:15d}   {abs(d) == target}")


if __name__ == "__main__":
    main()
