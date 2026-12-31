"""
Lemma 4, route: level-path expansion -- factorization test.

Established by level_path_signs.py (real run, n=1..4):
  * every nonzero permutation term of det B_n has the SAME sign;
  * the number of nonzero terms equals 2^{n(n+1)/2} exactly.

So |det B_n| = #{nonzero terms}, and Lemma 4 reduces to counting nonzero
terms.  The question now: does that count FACTOR over levels?

A nonzero term assigns to each row a distinct column with B[r][c] != 0.
Rows live on even levels t, columns on odd levels t.  A row at level t may
only use a column at level t-1 or t+1.

Hypothesis H: the count factors as a product over the "gaps" between
consecutive row levels, i.e. the number of nonzero terms equals
  prod over column levels u of (number of ways to match the rows adjacent
  to u into u's columns) ... which is not obviously a product because a
  column level u is shared by two row levels (u-1 and u+1).

Test: compute, for each n, the count of nonzero terms restricted to each
column level u, and the count of matchings of the rows of level u-1 and u+1
into the columns of level u.  Report the sizes and the ratios.

Also compute the "per-level factor" candidate: for column level u with
m_u columns, the rows adjacent to it number a_u (from level u-1) and
b_u (from level u+1).  Report (m_u, a_u, b_u) for all u.
"""
import sys
from fractions import Fraction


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


def count_terms(n):
    B, white, black = build_B(n)
    N = len(white)
    used = [False] * N
    total = [0]

    def rec(r):
        if r == N:
            total[0] += 1
            return
        for c in range(N):
            if used[c] or B[r][c] == 0:
                continue
            used[c] = True
            rec(r + 1)
            used[c] = False

    rec(0)
    return total[0]


def level_profile(n):
    B, white, black = build_B(n)
    rt = [wc[0] + wc[1] for wc in white]
    ct = [bc[0] + bc[1] for bc in black]
    col_levels = sorted(set(ct))
    prof = []
    for u in col_levels:
        m_u = sum(1 for t in ct if t == u)
        a_u = sum(1 for t in rt if t == u - 1)
        b_u = sum(1 for t in rt if t == u + 1)
        prof.append((u, m_u, a_u, b_u))
    return prof


def main(nmax):
    print("=== nonzero-term count vs 2^{n(n+1)/2} ===")
    for n in range(1, nmax + 1):
        c = count_terms(n)
        target = 2 ** (n * (n + 1) // 2)
        print("n=%d: count=%d  target=%d  match=%s" % (n, c, target, c == target))

    print()
    print("=== level profile (u, #cols m_u, #rows at u-1, #rows at u+1) ===")
    for n in range(1, nmax + 1):
        prof = level_profile(n)
        print("n=%d:" % n)
        for (u, m_u, a_u, b_u) in prof:
            print("   u=%3d  m_u=%d  rows(u-1)=%d  rows(u+1)=%d" % (u, m_u, a_u, b_u))

    print()
    print("=== factorization test: is count = prod over u of something? ===")
    for n in range(1, nmax + 1):
        c = count_terms(n)
        prof = level_profile(n)
        # candidate factor per column level: number of ways to inject the
        # rows adjacent to u into u's columns, i.e. P(m_u, a_u) * P(m_u-a_u, b_u)
        # (falling factorials), which is the count if the two row levels were
        # independent.  Report the product and compare.
        prod = 1
        for (u, m_u, a_u, b_u) in prof:
            f = 1
            for k in range(a_u):
                f *= (m_u - k)
            for k in range(b_u):
                f *= (m_u - a_u - k)
            prod *= f
        print("n=%d: count=%d  naive_product=%d  equal=%s" % (n, c, prod, c == prod))


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    main(nmax)
