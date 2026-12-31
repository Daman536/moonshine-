"""Exact domino-tiling counts for the Aztec diamond AZ(n).

Region model (cell-center convention):
    cell (i, j) = [i, i+1] x [j, j+1] has center (i + 1/2, j + 1/2).
    AZ(n) = { (i,j) : |i + 1/2| + |j + 1/2| <= n }
          = { (i,j) : |2i+1| + |2j+1| <= 2n }.

Two INDEPENDENT exact counters are implemented:
  (1) column transfer matrix over bitmask states,
  (2) naive backtracking on the lexicographically smallest uncovered cell.

Sanity checks on the region (area = 2n(n+1), AZ(1) = 4 cells) are run first,
because a shared wrong region model would make the two counters agree on a
wrong answer (see the recorded failed path).
"""

import sys
from functools import lru_cache


# ---------------------------------------------------------------- region model
def cells_of(n):
    """Set of cells (i, j) of AZ(n) under the cell-center convention."""
    out = set()
    for i in range(-n, n):
        for j in range(-n, n):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.add((i, j))
    return out


def column_rows(n, i):
    """Rows j present in column i of AZ(n)."""
    rem = 2 * n - abs(2 * i + 1)
    if rem < 0:
        return []
    lo = -(rem + 1) // 2
    hi = (rem - 1) // 2
    return list(range(lo, hi + 1))


# ------------------------------------------------- (1) column transfer matrix
def count_tilings(n):
    """Count tilings of AZ(n) by a left-to-right column transfer matrix.

    State: bitmask of rows in the CURRENT column already covered by a
    horizontal domino protruding from the column on the left.
    """
    if n == 0:
        return 1
    cols = list(range(-n, n))
    rows_of = {i: column_rows(n, i) for i in cols}
    # index rows by position within the column for bitmask purposes
    idx = {i: {j: k for k, j in enumerate(rows_of[i])} for i in cols}

    # transitions: (col i, incoming mask) -> list of outgoing masks
    @lru_cache(maxsize=None)
    def transitions(i, inmask):
        rows = rows_of[i]
        nxt = rows_of.get(i + 1, [])
        nxt_set = set(nxt)
        results = []

        def rec(k, covered, outmask):
            while k < len(rows) and (covered >> k) & 1:
                k += 1
            if k == len(rows):
                results.append(outmask)
                return
            j = rows[k]
            # vertical domino: (i, j) with (i, j+1)
            if j + 1 in idx[i] and not (covered >> idx[i][j + 1]) & 1:
                rec(k + 1, covered | (1 << idx[i][j + 1]), outmask)
            # horizontal domino protruding right: needs j in next column
            if j in nxt_set:
                rec(k + 1, covered, outmask | (1 << idx[i + 1][j]))

        rec(0, inmask, 0)
        return tuple(results)

    # dp over columns
    dp = {0: 1}
    for i in cols:
        ndp = {}
        for inmask, cnt in dp.items():
            for outmask in transitions(i, inmask):
                ndp[outmask] = ndp.get(outmask, 0) + cnt
        dp = ndp
    return dp.get(0, 0)


# ------------------------------------------------------- (2) naive backtracking
def brute_force(n):
    """Count tilings of AZ(n) by backtracking on the smallest uncovered cell."""
    cells = cells_of(n)
    order = sorted(cells)

    def rec(covered):
        # smallest uncovered cell in lexicographic order
        cur = None
        for c in order:
            if c not in covered:
                cur = c
                break
        if cur is None:
            return 1
        i, j = cur
        total = 0
        for di, dj in ((1, 0), (0, 1)):
            nb = (i + di, j + dj)
            if nb in cells and nb not in covered:
                total += rec(covered | {cur, nb})
        return total

    return rec(frozenset())


# ------------------------------------------------------------------- main
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("=== region sanity checks ===")
    ok_area = True
    for n in range(1, nmax + 1):
        area = len(cells_of(n))
        ok_area &= (area == 2 * n * (n + 1))
    print("AZ(1) cell count:", len(cells_of(1)), "(expected 4)")
    print("areas equal 2n(n+1) for n=1..%d:" % nmax, ok_area)
    assert len(cells_of(1)) == 4 and ok_area

    print("\n=== transfer-matrix counts ===")
    vals = {}
    for n in range(1, nmax + 1):
        vals[n] = count_tilings(n)
        print("A(%2d) = %d" % (n, vals[n]))

    print("\n=== closed-form check: A(n) == 2^{n(n+1)/2} ===")
    all_ok = True
    for n in range(1, nmax + 1):
        target = 2 ** (n * (n + 1) // 2)
        good = (vals[n] == target)
        all_ok &= good
        print("n=%2d  A=%d  2^%d=%d  match=%s"
              % (n, vals[n], n * (n + 1) // 2, target, good))
    print("ALL MATCH:", all_ok)

    print("\n=== independent brute-force cross-check ===")
    bmax = min(nmax, 5)
    agree = True
    for n in range(1, bmax + 1):
        b = brute_force(n)
        agree &= (b == vals[n])
        print("n=%d  transfer=%d  brute=%d  agree=%s"
              % (n, vals[n], b, b == vals[n]))
    print("COUNTERS AGREE:", agree)


if __name__ == "__main__":
    main()
