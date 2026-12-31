"""Pivot-pattern experiment for the Kasteleyn determinant of AZ(n).

Reuses the matrix construction of workspace/kasteleyn_check.py verbatim
(black = cells with i+j even, white = i+j odd, sign -1 on vertical edges whose
lower cell is white), then runs fraction-free Bareiss elimination and records
the pivots p_k = A^{(k)}_{kk}.

Goal: determine the multiset of |pivot| values.  Since K_n is
n(n+1) x n(n+1) and |det K_n| = 2^{n(n+1)/2}, if all pivots are +-1 or +-2
then exactly n(n+1)/2 of them must equal +-2 and the rest +-1.

We also try several natural orderings of the black/white cells, because the
pivot pattern (and even whether Bareiss needs pivoting) depends on the order.
"""
import sys
from itertools import count


def cells_of(n):
    out = set()
    for i in range(-n, n):
        for j in range(-n, n):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.add((i, j))
    return out


def kasteleyn_matrix(n, order="lex"):
    cells = cells_of(n)
    black = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    white = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    assert len(black) == len(white), (len(black), len(white))

    def key(c):
        i, j = c
        if order == "lex":
            return (i, j)
        if order == "t":            # diagonal coordinate t = i+j+1, then d = i-j
            return (i + j + 1, i - j)
        if order == "t_rev":        # t descending
            return (-(i + j + 1), i - j)
        if order == "d":            # d = i-j, then t
            return (i - j, i + j + 1)
        if order == "col":          # column i, then row j
            return (i, j)
        raise ValueError(order)

    black.sort(key=key)
    white.sort(key=key)
    widx = {w: k for k, w in enumerate(white)}
    m = len(black)
    K = [[0] * m for _ in range(m)]
    for r, b in enumerate(black):
        i, j = b
        for nb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if nb in cells:
                s = 1
                if nb[0] == i:  # vertical edge
                    lower = b if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 1:
                        s = -1
                K[r][widx[nb]] = s
    return K


def bareiss_pivots(M):
    """Fraction-free Bareiss; returns (pivots, det, needed_pivoting)."""
    A = [row[:] for row in M]
    n = len(A)
    if n == 0:
        return [], 1, False
    sign = 1
    prev = 1
    pivots = []
    needed = False
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return pivots, 0, needed
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
            needed = True
        pivots.append(A[k][k])
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    pivots.append(A[n - 1][n - 1])
    return pivots, sign * A[n - 1][n - 1], needed


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    orders = ["lex", "t", "t_rev", "d"]
    for order in orders:
        print("=" * 70)
        print("ordering:", order)
        print(" n | size | |det| | 2^{n(n+1)/2} | match | #|p|=2 | #|p|=1 | other | pivot?")
        for n in range(1, nmax + 1):
            K = kasteleyn_matrix(n, order)
            piv, det, needed = bareiss_pivots(K)
            d = abs(det)
            f = 2 ** (n * (n + 1) // 2)
            c2 = sum(1 for p in piv if abs(p) == 2)
            c1 = sum(1 for p in piv if abs(p) == 1)
            other = sorted({abs(p) for p in piv if abs(p) not in (1, 2)})
            print("%2d | %4d | %20d | %20d | %5s | %6d | %6d | %s | %s"
                  % (n, len(K), d, f, d == f, c2, c1, other, needed))
            if n <= 4:
                print("      pivots:", piv)


if __name__ == "__main__":
    main()
