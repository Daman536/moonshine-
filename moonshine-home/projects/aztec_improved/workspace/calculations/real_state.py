"""Re-establish ground truth with real computation. No claims without output."""
import itertools, sys
from fractions import Fraction

def aztec(n):
    """Cells (i,j) with |2i+1|+|2j+1| <= 2n."""
    cells = []
    for i in range(-n-1, n+2):
        for j in range(-n-1, n+2):
            if abs(2*i+1) + abs(2*j+1) <= 2*n:
                cells.append((i, j))
    return cells

def count_tilings(n):
    """Exact count of domino tilings of AZ(n) by DFS with memo on frozenset."""
    cells = aztec(n)
    cellset = set(cells)
    from functools import lru_cache
    order = sorted(cells)
    idx = {c: k for k, c in enumerate(order)}

    # DP over bitmask of covered cells, filling lowest uncovered cell
    N = len(order)
    full = (1 << N) - 1
    memo = {}
    def rec(mask):
        if mask == full:
            return 1
        if mask in memo:
            return memo[mask]
        # lowest uncovered
        k = 0
        while mask >> k & 1:
            k += 1
        i, j = order[k]
        total = 0
        for di, dj in ((1, 0), (0, 1)):
            nb = (i + di, j + dj)
            if nb in cellset:
                m = idx[nb]
                if not (mask >> m & 1):
                    total += rec(mask | (1 << k) | (1 << m))
        memo[mask] = total
        return total
    return rec(0)

def det_bareiss(M):
    """Exact integer determinant via fraction-free Bareiss."""
    M = [row[:] for row in M]
    n = len(M)
    if n == 0:
        return 1
    sign = 1
    prev = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if M[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            M[k], M[piv] = M[piv], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
        for i in range(k + 1, n):
            M[i][k] = 0
    return sign * M[n - 1][n - 1]

def biadjacency(n):
    """B_n: rows = white cells (i+j even), cols = black cells (i+j odd),
    entry 1 iff cells are lattice-adjacent."""
    cells = aztec(n)
    W = sorted([c for c in cells if (c[0] + c[1]) % 2 == 0])
    B = sorted([c for c in cells if (c[0] + c[1]) % 2 == 1])
    bidx = {c: k for k, c in enumerate(B)}
    M = [[0] * len(B) for _ in W]
    for r, (i, j) in enumerate(W):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                M[r][bidx[nb]] = 1
    return M, W, B

print("=== panel A: tiling counts vs closed form ===")
for n in range(1, 8):
    c = count_tilings(n)
    t = 2 ** (n * (n + 1) // 2)
    print(f"n={n}: tilings={c}  2^(n(n+1)/2)={t}  match={c == t}")

print()
print("=== panel B: |det B_n| vs closed form ===")
for n in range(1, 9):
    M, W, B = biadjacency(n)
    d = det_bareiss(M)
    t = 2 ** (n * (n + 1) // 2)
    print(f"n={n}: |W|={len(W)} |B|={len(B)} det={d} |det|={abs(d)} target={t} match={abs(d) == t}")

print()
print("=== panel C: sign of det B_n ===")
for n in range(1, 9):
    M, W, B = biadjacency(n)
    d = det_bareiss(M)
    print(f"n={n}: det={d} sign={'-' if d < 0 else '+'} (-1)^n={(-1)**n}")
