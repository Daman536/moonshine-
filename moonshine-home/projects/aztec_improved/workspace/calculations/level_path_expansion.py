"""
Lemma 4, route: level-path expansion of det B_n.

B_n is the W x B biadjacency matrix of AZ(n), graded by t = i+j.
Levels t = -n-1 .. n-1, sizes alternating n, n+1, ..., n.
Level t is monochromatic: t even -> WHITE (row index), t odd -> BLACK (column index).
So ROW levels are the even t, COLUMN levels are the odd t.
A grid edge raises t by exactly 1, so B_n[r][c] != 0 only if the row's level and
the column's level are consecutive.

Consequence: in the permutation expansion det B_n = sum_sigma sgn(sigma) prod_r B[r][sigma(r)],
a nonzero term requires sigma to map each row level onto an adjacent column level.

Panels:
  (A) level sizes/colours and exact verification of the banded support;
  (B) permutation-term structure for n <= 3 only (factorial enumeration);
  (C) determinant vs 2^{n(n+1)/2} for n = 1..nmax (Bareiss, cheap);
  (D) the row-level -> column-level map induced by a nonzero term: is it a
      monotone lattice path?  Count distinct induced level-maps.
"""
import sys
from fractions import Fraction
from itertools import permutations


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def sign_of(i, j, di, dj):
    if dj != 0:
        lower = (i, j) if dj > 0 else (i, j + dj)
        return -1 if (lower[0] + lower[1]) % 2 == 0 else 1
    return 1


def build_B(n):
    cells = cells_of(n)
    white = sorted([c for c in cells if (c[0] + c[1]) % 2 == 0])
    black = sorted([c for c in cells if (c[0] + c[1]) % 2 == 1])
    widx = {c: r for r, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in cells and (nb[0] + nb[1]) % 2 == 1:
                B[widx[(i, j)]][bidx[nb]] = sign_of(i, j, di, dj)
    return B, white, black


def det_bareiss(M):
    A = [[Fraction(x) for x in row] for row in M]
    m = len(A)
    if m == 0:
        return Fraction(1)
    for row in A:
        if len(row) != m:
            raise ValueError("det of non-square %dx%d" % (len(A), len(A[0])))
    sign = 1
    prev = Fraction(1)
    for k in range(m - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, m):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return Fraction(0)
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k + 1, m):
            for j in range(k + 1, m):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) / prev
        prev = A[k][k]
        for i in range(k + 1, m):
            A[i][k] = Fraction(0)
    return sign * A[m - 1][m - 1]


def levels(n):
    cells = cells_of(n)
    ts = sorted({i + j for (i, j) in cells})
    return [(t, sorted([c for c in cells if c[0] + c[1] == t])) for t in ts]


def main(nmax):
    print("=== (A) level structure and banded support ===")
    for n in range(1, nmax + 1):
        lv = levels(n)
        sizes = [len(l) for (_, l) in lv]
        cols = ["W" if t % 2 == 0 else "B" for (t, _) in lv]
        mono = all(len({(c[0] + c[1]) % 2 for c in l}) == 1 for (_, l) in lv)
        B, white, black = build_B(n)
        bad = 0
        for r, wc in enumerate(white):
            for c, bc in enumerate(black):
                if B[r][c] != 0 and abs((wc[0] + wc[1]) - (bc[0] + bc[1])) != 1:
                    bad += 1
        print("n=%d: t %d..%d sizes %s colours %s mono=%s band_violations=%d"
              % (n, lv[0][0], lv[-1][0], sizes, "".join(cols), mono, bad))

    print()
    print("=== (B) permutation-term structure (n <= 3) ===")
    for n in range(1, min(nmax, 3) + 1):
        B, white, black = build_B(n)
        N = len(white)
        rt = [wc[0] + wc[1] for wc in white]
        ct = [bc[0] + bc[1] for bc in black]
        nz = pos = neg = 0
        levelmaps = set()
        for sigma in permutations(range(N)):
            prod = 1
            ok = True
            for r in range(N):
                v = B[r][sigma[r]]
                if v == 0:
                    ok = False
                    break
                prod *= v
            if not ok:
                continue
            nz += 1
            seen = [False] * N
            cycles = 0
            for s in range(N):
                if not seen[s]:
                    cycles += 1
                    x = s
                    while not seen[x]:
                        seen[x] = True
                        x = sigma[x]
            sgn = -1 if (N - cycles) % 2 else 1
            if sgn * prod > 0:
                pos += 1
            else:
                neg += 1
            levelmaps.add(tuple(ct[sigma[r]] for r in range(N)))
        d = det_bareiss(B)
        print("n=%d: N=%d nonzero_terms=%d pos=%d neg=%d distinct_level_maps=%d"
              % (n, N, nz, pos, neg, len(levelmaps)))
        print("   det B_n=%s  2^(n(n+1)/2)=%d  all_same_sign=%s"
              % (d, 2 ** (n * (n + 1) // 2), pos == 0 or neg == 0))

    print()
    print("=== (C) determinant vs closed form ===")
    allok = True
    for n in range(1, nmax + 1):
        B, white, black = build_B(n)
        d = det_bareiss(B)
        target = 2 ** (n * (n + 1) // 2)
        ok = abs(d) == target
        allok = allok and ok
        print("n=%d: |det B_n| = %d, target = %d, match=%s" % (n, abs(d), target, ok))
    print("ALL MATCH: %s" % allok)


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    main(nmax)
