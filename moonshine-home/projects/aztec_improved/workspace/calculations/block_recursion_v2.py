"""
Block recursion for det B_n, where B_n is the biadjacency matrix of AZ(n)
in the t = i+j grading.

VERIFIED FACTS (from print_blocks.py, verbatim output):
  level sizes alternate n, n+1, n, n+1, ..., n   (2n+1 levels, t = -n..n)
  odd n : blocks alternate A_k, C_k, A_k, C_k, ... starting with A_n at t=-n
  even n: blocks alternate C_k^T, E_k, C_k^T, E_k, ... starting with C_n^T at t=-n
  where
    A_k = k x (k+1),  A[r][r] = -1, A[r][r+1] = +1
    C_k = (k+1) x k,  C[r][r] = +1, C[r+1][r] = +1
    E_k = (k+1) x k,  E[r][r] = +1, E[r+1][r] = -1

GOAL: find a recursion for det B_n in terms of smaller n, and test it.

Strategy: build B_n explicitly from the region, then compute det by exact
Bareiss.  Separately, compute det by block-Gaussian elimination over the
levels, recording the Schur complements, and look for a pattern in the
sequence of leading principal minors of the block-banded form.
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
            aik = A[i][k]
            if aik == 0:
                continue
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - aik * A[k][j]) // prev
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
    return B


def levels(n):
    d = {}
    for (i, j) in cells_of(n):
        d.setdefault(i + j, []).append((i, j))
    return {t: sorted(v) for t, v in sorted(d.items())}


def ordered_biadjacency(n):
    """B with rows = white cells ordered by level, cols = black by level."""
    lv = levels(n)
    ts = sorted(lv)
    white, black = [], []
    for t in ts:
        for c in lv[t]:
            if (c[0] + c[1]) % 2 == 0:
                white.append(c)
            else:
                black.append(c)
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
    return B, white, black, lv


def leading_minors(M):
    """Leading principal minors |M_k| for k = 1..size, via exact Bareiss."""
    N = len(M)
    out = []
    A = [row[:] for row in M]
    prev = 1
    sign = 1
    for k in range(N):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, N):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                out.extend([0] * (N - k))
                return out
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        out.append(sign * A[k][k])
        for i in range(k + 1, N):
            aik = A[i][k]
            if aik == 0:
                continue
            for j in range(k + 1, N):
                A[i][j] = (A[i][j] * A[k][k] - aik * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, N):
            A[i][k] = 0
    return out


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=== |det B_n| vs 2^(n(n+1)/2) ===")
    print(f"{'n':>3} {'size':>5} {'|det B_n|':>22} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        B = biadjacency(n)
        d = abs(bareiss_det(B))
        target = 2 ** (n * (n + 1) // 2)
        print(f"{n:>3} {len(B):>5} {d:>22} {target:>22} {str(d == target):>6}")

    print()
    print("=== Leading principal minors of the LEVEL-ORDERED B_n ===")
    print("(rows/cols ordered by t, white cells first within level)")
    for n in range(1, nmax + 1):
        B, white, black, lv = ordered_biadjacency(n)
        lm = leading_minors(B)
        print(f"\nn={n}  size={len(B)}  level sizes={[len(lv[t]) for t in sorted(lv)]}")
        print(f"  leading minors: {lm}")
        # factor out powers of 2
        fac = []
        for v in lm:
            if v == 0:
                fac.append("0")
            else:
                a = abs(v)
                e = 0
                while a % 2 == 0:
                    a //= 2
                    e += 1
                fac.append(f"{'-' if v < 0 else ''}2^{e}*{a}")
        print(f"  factored:       {fac}")


if __name__ == "__main__":
    main()
