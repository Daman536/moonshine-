"""
Extend the sign-uniformity check (Fact A) beyond n=4.

Fact A says: every nonzero permutation term of det B_n carries the same sign.
It was verified only for n<=4.  Here we test n=5,6 by a DP that tracks, for each
state, the multiset of signs of the partial terms -- i.e. we count nonzero terms
with sign +1 and with sign -1 separately, without enumerating permutations.

Method: the permutation expansion of det B_n restricted to nonzero terms is a
perfect-matching count on the bipartite graph (rows = even levels, cols = odd
levels) with weight = sign of the permutation.  We compute the signed sum and
the unsigned sum by a transfer DP over column levels, carrying the parity of the
permutation built so far.

If signed_sum == unsigned_sum (up to overall sign) then no cancellation occurs.
"""
import sys
from itertools import combinations

def build_B(n):
    """Return (rows, cols, B) for the Aztec diamond biadjacency matrix."""
    cells = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                cells.append((i, j))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    white.sort()
    black.sort()
    B = [[0] * len(black) for _ in white]
    for r, (i, j) in enumerate(white):
        for c, (i2, j2) in enumerate(black):
            if abs(i - i2) + abs(j - j2) == 1:
                B[r][c] = 1
    return white, black, B


def level_of(cell):
    i, j = cell
    return i + j


def sign_split(n):
    """Count nonzero permutation terms with each sign, via DP over column levels."""
    white, black, B = build_B(n)
    # group rows by level, cols by level
    row_levels = {}
    for r, c in enumerate(white):
        row_levels.setdefault(level_of(c), []).append(r)
    col_levels = {}
    for c, cell in enumerate(black):
        col_levels.setdefault(level_of(cell), []).append(c)
    rl_sorted = sorted(row_levels)
    cl_sorted = sorted(col_levels)

    # DP state: (frozenset of used rows so far, parity of permutation so far)
    # We process column levels left to right; within a column level we assign
    # each column to a distinct adjacent row.
    # parity contribution: for the permutation restricted to processed columns,
    # we track the number of inversions mod 2 relative to the sorted order of
    # the processed rows.  Standard trick: parity of a partial injection equals
    # (number of pairs (c1<c2) with sigma(c1)>sigma(c2)) mod 2, which we can
    # update incrementally.
    from collections import defaultdict
    dp = defaultdict(int)
    dp[(frozenset(), 0)] = 1

    for cl in cl_sorted:
        cols = col_levels[cl]
        # candidate rows for each column
        cand = []
        for c in cols:
            rows = [r for r in range(len(white)) if B[r][c] == 1]
            cand.append(rows)
        newdp = defaultdict(int)
        for (used, par), cnt in dp.items():
            # enumerate injective assignments of this level's columns to rows
            def rec(idx, used2, par2):
                if idx == len(cols):
                    newdp[(used2, par2)] += cnt
                    return
                for r in cand[idx]:
                    if r in used2:
                        continue
                    # parity update: count already-used rows that are > r
                    # (these correspond to earlier columns mapped above r)
                    inv = sum(1 for u in used2 if u > r)
                    rec(idx + 1, used2 | {r}, (par2 + inv) % 2)
            rec(0, used, par)
        dp = newdp

    total_rows = len(white)
    pos = neg = 0
    for (used, par), cnt in dp.items():
        if len(used) != total_rows:
            continue
        if par == 0:
            pos += cnt
        else:
            neg += cnt
    return pos, neg


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("n  pos_terms  neg_terms  signed_sum  unsigned  all_same_sign")
    for n in range(1, nmax + 1):
        pos, neg = sign_split(n)
        signed = pos - neg
        unsigned = pos + neg
        same = (pos == 0 or neg == 0)
        print(f"{n}  {pos:9d}  {neg:9d}  {signed:10d}  {unsigned:9d}  {same}")


if __name__ == "__main__":
    main()
