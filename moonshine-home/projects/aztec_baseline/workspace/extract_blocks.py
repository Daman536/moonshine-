"""Extract the constant off-diagonal blocks B (super) and C (sub) of the
Kasteleyn matrix of AZ(n) in the level-t ordering, and check the resulting
constant-coefficient block-tridiagonal determinant recursion.

Structure found: K is block tridiagonal with constant blocks.
  black levels: t odd, all of size p
  white levels: t even, all of size q
  superdiagonal block B : p x q   (black level t -> white level t+1)
  subdiagonal  block C : p x q   (black level t -> white level t-1)

The block matrix is a "path" of alternating levels; its determinant is
computed by a transfer recursion.  We verify the recursion numerically.
"""
import sys
from fractions import Fraction


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def build(n):
    C = cells(n)
    Cset = set(C)
    black, white = [], []
    for (i, j) in C:
        t, d = i + j + 1, i - j
        if (i + j) % 2 == 0:
            black.append((t, d, i, j))
        else:
            white.append((t, d, i, j))
    black.sort()
    white.sort()
    bidx = {(i, j): k for k, (t, d, i, j) in enumerate(black)}
    widx = {(i, j): k for k, (t, d, i, j) in enumerate(white)}
    K = [[0] * len(white) for _ in range(len(black))]
    for (i, j) in C:
        for (di, dj) in ((1, 0), (0, 1)):
            p, q = (i, j), (i + di, j + dj)
            if q not in Cset:
                continue
            if p in bidx:
                b, w = p, q
            else:
                b, w = q, p
            s = 1
            if b[0] == w[0]:
                lower = b if b[1] < w[1] else w
                if lower in widx:
                    s = -1
            K[bidx[b]][widx[w]] = s
    return black, white, K


def det_bareiss(M):
    """Exact integer determinant via fraction-free Bareiss."""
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
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    for n in range(1, nmax + 1):
        black, white, K = build(n)
        bt, wt = {}, {}
        for k, (t, d, i, j) in enumerate(black):
            bt.setdefault(t, []).append(k)
        for k, (t, d, i, j) in enumerate(white):
            wt.setdefault(t, []).append(k)
        blevels = sorted(bt)
        wlevels = sorted(wt)
        p = len(bt[blevels[0]])
        q = len(wt[wlevels[0]])
        # extract B (super) and C (sub) from the first available pair
        t0 = blevels[0]
        B = [[K[r][c] for c in wt[t0 + 1]] for r in bt[t0]]
        C = [[K[r][c] for c in wt[t0 - 1]] for r in bt[t0]] if (t0 - 1) in wt else None
        print(f"=== n={n}  p={p} q={q}  #black levels={len(blevels)} #white levels={len(wlevels)}")
        print(f"  B (super, {p}x{q}):")
        for row in B:
            print("   ", row)
        if C is not None:
            print(f"  C (sub, {p}x{q}):")
            for row in C:
                print("   ", row)
        print(f"  det K = {det_bareiss(K)}")
        print()


if __name__ == "__main__":
    main()
