"""
Diagnose the discrepancy between biadjacency() and ordered_biadjacency()
in block_recursion_v2.py.

biadjacency(n)          -> |det| = 2^(n(n+1)/2)   (verified n=1..8)
ordered_biadjacency(n)  -> |det| = 0, 1, 1, 6     (n=3,4,5,6)

Both claim to build the same signed biadjacency matrix, differing only in
row/column ORDER.  A row permutation and a column permutation change det
only by sign, so |det| must be invariant.  Getting 0 means the matrices
genuinely differ -> there is a bug in one of them.

This script compares them entry by entry.
"""

import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def build(n, order):
    """order: 'lex' or 'level'.  Returns (B, white, black)."""
    cells = sorted(cells_of(n))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    if order == 'level':
        white.sort(key=lambda c: (c[0] + c[1], c))
        black.sort(key=lambda c: (c[0] + c[1], c))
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
    return B, white, black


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
            aik = A[i][k]
            if aik == 0:
                continue
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - aik * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    return sign * A[n - 1][n - 1]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    for n in range(1, nmax + 1):
        Bl, wl, bl = build(n, 'lex')
        Bv, wv, bv = build(n, 'level')
        dl = abs(bareiss_det(Bl))
        dv = abs(bareiss_det(Bv))
        target = 2 ** (n * (n + 1) // 2)
        print(f"n={n}: |det lex|={dl}  |det level|={dv}  target={target}")
        # check they are the same matrix up to permutation
        # map: for each white cell, its row in each ordering
        wl_idx = {c: k for k, c in enumerate(wl)}
        wv_idx = {c: k for k, c in enumerate(wv)}
        bl_idx = {c: k for k, c in enumerate(bl)}
        bv_idx = {c: k for k, c in enumerate(bv)}
        same = True
        for c in wl:
            for d in bl:
                a = Bl[wl_idx[c]][bl_idx[d]]
                b = Bv[wv_idx[c]][bv_idx[d]]
                if a != b:
                    same = False
                    print(f"   MISMATCH at white {c}, black {d}: lex={a} level={b}")
                    break
            if not same:
                break
        print(f"   same matrix up to permutation: {same}")
        # also report rank deficiency
        print(f"   white={len(wl)} black={len(bl)}")


if __name__ == "__main__":
    main()
