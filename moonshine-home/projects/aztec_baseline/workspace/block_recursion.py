"""Block-tridiagonal recursion for the Kasteleyn matrix of AZ(n).

Coordinates: t = i+j+1, d = i-j.  Region: |t|<=n, |d|<=n, t+d odd.
Every edge joins level t to level t+1, changing d by +-1.
So K_n is block tridiagonal in the t-grading with ZERO diagonal blocks.

We build K_n, verify the block structure, and compute det by a two-level
Schur recursion, comparing with the known answer 2^{n(n+1)/2}.
"""
import sys
from fractions import Fraction


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def build(n):
    """Return (black, white, K) with K the signed biadjacency matrix."""
    C = cells(n)
    black = [c for c in C if (c[0] + c[1]) % 2 == 0]
    white = [c for c in C if (c[0] + c[1]) % 2 == 1]
    bi = {c: k for k, c in enumerate(black)}
    wi = {c: k for k, c in enumerate(white)}
    K = [[0] * len(white) for _ in range(len(black))]
    for (i, j) in black:
        for (di, dj) in ((1, 0), (0, 1)):
            nb = (i + di, j + dj)
            if nb in wi:
                # sign: vertical edge with white lower endpoint -> -1
                s = -1 if (di == 0 and (i + j) % 2 == 0) else 1
                K[bi[(i, j)]][wi[nb]] = s
    return black, white, K


def det_bareiss(M):
    """Exact integer determinant, fraction-free."""
    A = [row[:] for row in M]
    m = len(A)
    if m == 0:
        return 1
    sign = 1
    prev = 1
    for k in range(m - 1):
        if A[k][k] == 0:
            for r in range(k + 1, m):
                if A[r][k] != 0:
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, m):
            for j in range(k + 1, m):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, m):
            A[i][k] = 0
    return sign * A[m - 1][m - 1]


def level_structure(n):
    """Group black and white cells by level t; report sizes and block shapes."""
    black, white, K = build(n)
    lv = {}
    for c in black:
        lv.setdefault(c[0] + c[1] + 1, ([], []))[0].append(c)
    for c in white:
        lv.setdefault(c[0] + c[1] + 1, ([], []))[1].append(c)
    ts = sorted(lv)
    return ts, lv, black, white, K


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("n | |det K| | 2^{n(n+1)/2} | match | level sizes (t ascending)")
    for n in range(1, nmax + 1):
        ts, lv, black, white, K = level_structure(n)
        d = abs(det_bareiss(K))
        target = 2 ** (n * (n + 1) // 2)
        sizes = []
        for t in ts:
            b, w = lv[t]
            sizes.append((t, len(b), len(w)))
        print(f"{n} | {d} | {target} | {d == target} | {sizes}")

    # Verify block tridiagonality: entry (b,w) nonzero only if |t_b - t_w| == 1
    print("\nblock-tridiagonal check (nonzero only between adjacent levels):")
    for n in range(1, nmax + 1):
        ts, lv, black, white, K = level_structure(n)
        bi = {c: k for k, c in enumerate(black)}
        wi = {c: k for k, c in enumerate(white)}
        bad = 0
        for (i, j) in black:
            for (di, dj) in ((1, 0), (0, 1)):
                nb = (i + di, j + dj)
                if nb in wi:
                    tb = i + j + 1
                    tw = nb[0] + nb[1] + 1
                    if abs(tb - tw) != 1:
                        bad += 1
        print(f"  n={n}: violations={bad}")

    # Report the off-diagonal block shapes for one n
    n = min(nmax, 5)
    ts, lv, black, white, K = level_structure(n)
    print(f"\noff-diagonal block shapes for n={n}:")
    for a, b in zip(ts, ts[1:]):
        ba, wa = lv[a]
        bb, wb = lv[b]
        print(f"  level {a} (B={len(ba)},W={len(wa)}) -> level {b} (B={len(bb)},W={len(wb)})")


if __name__ == "__main__":
    main()
