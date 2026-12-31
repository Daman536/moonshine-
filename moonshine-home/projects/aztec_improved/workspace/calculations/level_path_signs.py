"""
Lemma 4, route: level-path expansion -- decisive sign test.

Question: in det B_n = sum_sigma sgn(sigma) prod_r B[r][sigma(r)], do the
nonzero terms all carry the SAME sign?  If yes, |det B_n| is a pure count of
nonzero terms and the closed form reduces to counting lattice paths.  If no,
signs cancel and this route is dead.

Method: exact enumeration of nonzero permutation terms by DFS with pruning,
which is feasible because the band makes the search tree tiny.  We enumerate
for n = 1..5 and report:
  - number of nonzero terms,
  - how many have sgn*prod = +1 and how many -1,
  - the signed sum (must equal det B_n),
  - the number of distinct induced level-maps (row level -> column level).

Also: the induced level-map of a nonzero term is a function
  phi: {row levels} -> {column levels},  phi(t) in {t-1, t+1}.
We enumerate all such phi and, for each, the number of nonzero terms
realising it, to see whether the count factors over levels.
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


def det_bareiss(M):
    A = [[Fraction(x) for x in row] for row in M]
    m = len(A)
    if m == 0:
        return Fraction(1)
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


def enumerate_terms(n):
    """DFS over rows in order, assigning distinct columns with B[r][c] != 0.

    Returns (nz, pos, neg, signed_sum, levelmap_counts) where
    levelmap_counts maps the induced level-map tuple to the number of terms.
    """
    B, white, black = build_B(n)
    N = len(white)
    rt = [wc[0] + wc[1] for white_c in [white] for wc in white_c]
    ct = [bc[0] + bc[1] for bc in black]
    row_levels = sorted(set(rt))

    nz = 0
    pos = 0
    neg = 0
    signed = 0
    levelmap_counts = {}

    used = [False] * N
    chosen = [-1] * N

    def sign_of_perm(perm):
        # count inversions
        inv = 0
        for a in range(len(perm)):
            for b in range(a + 1, len(perm)):
                if perm[a] > perm[b]:
                    inv += 1
        return -1 if inv % 2 else 1

    def rec(r, prod):
        nonlocal nz, pos, neg, signed
        if r == N:
            s = sign_of_perm(chosen)
            val = s * prod
            nz += 1
            if val > 0:
                pos += 1
            else:
                neg += 1
            signed += val
            lm = tuple(ct[chosen[i]] for i in range(N))
            levelmap_counts[lm] = levelmap_counts.get(lm, 0) + 1
            return
        for c in range(N):
            if used[c]:
                continue
            v = B[r][c]
            if v == 0:
                continue
            used[c] = True
            chosen[r] = c
            rec(r + 1, prod * v)
            used[c] = False
            chosen[r] = -1

    rec(0, 1)
    return nz, pos, neg, signed, levelmap_counts, rt, ct, row_levels


def main(nmax):
    print("=== nonzero permutation terms and their signs ===")
    for n in range(1, nmax + 1):
        B, white, black = build_B(n)
        d = det_bareiss(B)
        nz, pos, neg, signed, lmc, rt, ct, row_levels = enumerate_terms(n)
        print("n=%d: N=%d  nonzero_terms=%d  pos=%d  neg=%d  signed_sum=%d  det=%s  agree=%s"
              % (n, len(white), nz, pos, neg, signed, d, signed == d))
        print("      all_same_sign=%s   distinct_level_maps=%d"
              % (pos == 0 or neg == 0, len(lmc)))
        # per-level-map breakdown
        items = sorted(lmc.items())
        for lm, cnt in items[:8]:
            print("        levelmap %s -> %d terms" % (str(lm), cnt))
        if len(items) > 8:
            print("        ... (%d more level-maps)" % (len(items) - 8))


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    main(nmax)
