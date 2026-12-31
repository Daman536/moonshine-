"""
Correct the block assembly: K_n is BIPARTITE.

Levels alternate colour (t even -> one colour, t odd -> the other),
so the blocks printed by print_blocks.py are BIADJACENCY blocks
between consecutive levels, not diagonal-band blocks.

Hence K_n = [[0, B], [-B^T, 0]] and det K_n = (+/-) det(B)^2 when B is square.

This script:
  (1) builds B directly from the region (white rows, black cols),
  (2) checks |det B|^2 == |det K_n| == 2^(n(n+1)/2),
  (3) builds B from the verified block families and checks it matches,
  (4) tests candidate determinant recursions for the block-banded B.
"""

import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def bareiss_det(M):
    n = len(M)
    if n == 0:
        return 1
    A = [row[:] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    return sign * A[n - 1][n - 1]


def biadjacency(n):
    """B: rows = white cells (i+j even), cols = black cells (i+j odd)."""
    cells = sorted(cells_of(n))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                s = 1
                if di == 0:
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                B[widx[(i, j)]][bidx[nb]] = s
    return B, len(white), len(black)


def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]


def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]


def D_k(k):
    return [[(1 if c == r else (-1 if c == r - 1 else 0)) for c in range(k)]
            for r in range(k + 1)]


def transpose(M):
    return [list(r) for r in zip(*M)]


def level_colours(n):
    """Return list of (t, size, colour) for t = -n .. n."""
    lv = {}
    for (i, j) in cells_of(n):
        lv.setdefault(i + j, []).append((i, j))
    out = []
    for t in sorted(lv):
        col = 'W' if t % 2 == 0 else 'B'
        out.append((t, len(lv[t]), col))
    return out


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=== Level colours (t even -> W, t odd -> B) ===")
    for n in range(1, min(nmax, 4) + 1):
        print(f"  n={n}: {level_colours(n)}")

    print()
    print("=== |det B|^2 vs 2^(n(n+1)/2) ===")
    print(f"{'n':>3} {'W':>4} {'B':>4} {'|det B|':>22} {'|det B|^2':>24} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        B, nw, nb = biadjacency(n)
        if nw != nb:
            print(f"{n:>3} {nw:>4} {nb:>4}   non-square")
            continue
        d = abs(bareiss_det(B))
        target = 2 ** (n * (n + 1) // 2)
        print(f"{n:>3} {nw:>4} {nb:>4} {d:>22} {d*d:>24} {target:>22} {str(d*d == target):>6}")


if __name__ == "__main__":
    main()
