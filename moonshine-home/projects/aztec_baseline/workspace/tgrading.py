"""Block-tridiagonal structure of the Kasteleyn matrix in the t-grading.

Coordinates: t = i+j+1, d = i-j.  Region AZ(n): |t|<=n, |d|<=n, t+d odd.
Every edge joins level t to level t+1 (d changes by +-1).

BUGFIX (v2): v1 iterated only over the two positive neighbours (1,0),(0,1)
of each black cell.  A black cell can have neighbours in all four directions,
so corner black cells got zero rows and det came out 0.  Now all four
directions are scanned.

Signing (validated earlier): a vertical edge whose LOWER endpoint is white
gets -1; all other edges get +1.
"""
import sys
from collections import Counter


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def build(n):
    C = cells(n)
    S = set(C)
    black = sorted([c for c in C if (c[0] + c[1]) % 2 == 0],
                   key=lambda c: (c[0] + c[1] + 1, c[0] - c[1]))
    white = sorted([c for c in C if (c[0] + c[1]) % 2 == 1],
                   key=lambda c: (c[0] + c[1] + 1, c[0] - c[1]))
    bi = {c: k for k, c in enumerate(black)}
    wi = {c: k for k, c in enumerate(white)}
    K = [[0] * len(white) for _ in range(len(black))]
    for (i, j) in black:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb not in S:
                continue
            # vertical edge: lower endpoint is min(j, j+dj)
            if di == 0:
                lower = (i, j) if dj == 1 else (i, j + dj)
                s = -1 if (lower[0] + lower[1]) % 2 == 1 else 1
            else:
                s = 1
            K[bi[(i, j)]][wi[nb]] = s
    return K, black, white


def det_bareiss(M):
    A = [row[:] for row in M]
    m = len(A)
    if m == 0:
        return 1
    sign = 1
    prev = 1
    for k in range(m - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, m):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k + 1, m):
            for j in range(k + 1, m):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, m):
            A[i][k] = 0
    return sign * A[m - 1][m - 1]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for n in range(1, nmax + 1):
        K, black, white = build(n)
        tb = [c[0] + c[1] + 1 for c in black]
        tw = [c[0] + c[1] + 1 for c in white]
        db = [c[0] - c[1] for c in black]
        dw = [c[0] - c[1] for c in white]

        viol = sum(1 for r in range(len(black)) for c in range(len(white))
                   if K[r][c] != 0 and abs(tb[r] - tw[c]) != 1)
        diag = sum(1 for r in range(len(black)) for c in range(len(white))
                   if tb[r] == tw[c] and K[r][c] != 0)
        bad = sum(1 for r in range(len(black)) for c in range(len(white))
                  if K[r][c] != 0 and abs(db[r] - dw[c]) != 1)
        zerorow = sum(1 for r in range(len(black))
                      if all(v == 0 for v in K[r]))
        d = det_bareiss(K)
        target = 2 ** (n * (n + 1) // 2)
        print(f"n={n}  size={len(black)}x{len(white)}  "
              f"tridiag_viol={viol}  diag_nonzero={diag}  "
              f"path_viol={bad}  zero_rows={zerorow}  "
              f"|det|={abs(d)}  target={target}  match={abs(d)==target}")
        cb, cw = Counter(tb), Counter(tw)
        levels = sorted(set(tb) | set(tw))
        print("   levels (t, #black, #white):",
              [(t, cb.get(t, 0), cw.get(t, 0)) for t in levels])


if __name__ == "__main__":
    main()
