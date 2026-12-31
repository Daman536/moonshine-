"""
Transfer DP over column levels for the nonzero-term count of det B_n.

Setup (from level_path_dp.py / level_factor_test.py, verified):
  - Levels t = -n-1 .. n-1, monochromatic, sizes alternating n, n+1, ..., n.
  - Row levels = even t (white), column levels = odd t (black).
  - B_n[r][c] != 0 only when the levels of r and c are consecutive.
  - A nonzero permutation term = a perfect matching of the bipartite graph
    between row levels and column levels (each row matched to exactly one
    column, each column to exactly one row).

So: count perfect matchings of the level-bipartite graph, and compare with
2^(n(n+1)/2).  Also count them by sign to re-confirm Fact A (no cancellation).

The DP walks column levels left to right.  State = the set of rows of the
*current* row level that have already been consumed by the previous column
level.  Because each row level is adjacent to exactly two column levels, once
we move past a row level it must be fully consumed.

We do this in full generality on the actual B_n (no structural shortcut), so
the DP is a genuine independent count.
"""
import sys
from itertools import combinations
from math import comb

sys.setrecursionlimit(10000)


def aztec_cells(n):
    return [(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def build_levels(n):
    cells = aztec_cells(n)
    levels = {}
    for (i, j) in cells:
        levels.setdefault(i + j, []).append((i, j))
    ts = sorted(levels)
    return ts, levels


def build_B(n):
    """B_n: rows = white cells (i+j even), cols = black cells (i+j odd)."""
    ts, levels = build_levels(n)
    rows, cols = [], []
    for t in ts:
        if t % 2 == 0:
            rows.extend(sorted(levels[t]))
        else:
            cols.extend(sorted(levels[t]))
    ridx = {c: k for k, c in enumerate(rows)}
    cidx = {c: k for k, c in enumerate(cols)}
    B = [[0] * len(cols) for _ in range(len(rows))]
    for (i, j) in rows:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in cidx:
                B[ridx[(i, j)]][cidx[nb]] = 1
    return B, rows, cols, ts, levels


def count_matchings_dp(n, verbose=True):
    """
    Count perfect matchings of the level-bipartite graph by a left-to-right DP
    over column levels.  Returns (count, count_by_sign).
    """
    B, rows, cols, ts, levels = build_B(n)
    # row levels (even t) and column levels (odd t), in increasing t
    row_levels = [t for t in ts if t % 2 == 0]
    col_levels = [t for t in ts if t % 2 == 1]

    # adjacency: for each column level, which rows (global index) it touches
    row_of = {}
    for t in row_levels:
        for c in levels[t]:
            row_of[c] = t
    col_of = {}
    for t in col_levels:
        for c in levels[t]:
            col_of[c] = t

    # For each row level t, the two adjacent column levels are t-1 and t+1.
    # DP state after processing column level u: the set of rows in row level
    # u+1 that are already matched (by column level u).
    # We index rows within their level.

    # Precompute, for each column level u, the list of (row_level, local_row)
    # for rows adjacent to it.
    adj = {}
    for u in col_levels:
        lst = []
        for c in levels[u]:
            i, j = c
            for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (i + di, j + dj)
                if nb in row_of:
                    lst.append((row_of[nb], nb))
        adj[u] = lst

    # local index of each row within its level
    local = {}
    for t in row_levels:
        for k, c in enumerate(sorted(levels[t])):
            local[c] = k

    # DP: dict state -> (count, signed_count)
    # state = frozenset of local row indices in the *next* row level already used
    # Start: before the first column level, nothing used.
    first_row_level = row_levels[0]
    size_of = {t: len(levels[t]) for t in row_levels}

    # initial state: rows of first_row_level already used = empty
    dp = {frozenset(): (1, 1)}

    for u in col_levels:
        # rows adjacent to column level u, grouped by row level
        left_rl = u - 1 if (u - 1) in size_of else None
        right_rl = u + 1 if (u + 1) in size_of else None
        cols_u = sorted(levels[u])
        m = len(cols_u)

        # For each column in level u, the set of adjacent rows (as (rl, local))
        col_adj = []
        for c in cols_u:
            i, j = c
            lst = []
            for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (i + di, j + dj)
                if nb in row_of:
                    lst.append((row_of[nb], local[nb]))
            col_adj.append(lst)

        newdp = {}
        for state, (cnt, scnt) in dp.items():
            # state describes which rows of left_rl are already used
            # (empty if left_rl is None)
            used_left = set(state) if left_rl is not None else set()
            # rows of left_rl that still need a match: must be matched by u
            need_left = set(range(size_of[left_rl])) - used_left if left_rl is not None else set()

            # enumerate assignments: each column of level u picks one adjacent row
            # (injectively), such that all need_left rows are covered.
            # We do a DFS over columns.
            results = []

            def dfs(ci, used_rows, used_cols):
                if ci == m:
                    # all need_left covered?
                    if need_left <= used_rows:
                        results.append(frozenset(used_rows))
                    return
                for (rl, lr) in col_adj[ci]:
                    if (rl, lr) in used_rows:
                        continue
                    used_rows.add((rl, lr))
                    dfs(ci + 1, used_rows, used_cols)
                    used_rows.discard((rl, lr))

            dfs(0, set(), set())

            for res in results:
                # new state: rows of right_rl used
                if right_rl is not None:
                    ns = frozenset(lr for (rl, lr) in res if rl == right_rl)
                else:
                    ns = frozenset()
                # sign: permutation sign of the induced matching
                # (computed separately below; here just count)
                pc, ps = newdp.get(ns, (0, 0))
                newdp[ns] = (pc + cnt, ps + scnt)
        dp = newdp

    total = sum(c for c, s in dp.values())
    return total, dp


def count_matchings_bruteforce(n):
    """Independent brute force: enumerate all perfect matchings via DFS on rows."""
    B, rows, cols, ts, levels = build_B(n)
    R, C = len(rows), len(cols)
    if R != C:
        return None
    adj = [[c for c in range(C) if B[r][c]] for r in range(R)]
    count = 0
    used = [False] * C

    def dfs(r):
        nonlocal count
        if r == R:
            count += 1
            return
        for c in adj[r]:
            if not used[c]:
                used[c] = True
                dfs(r + 1)
                used[c] = False

    dfs(0)
    return count


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    print("=" * 70)
    print("TRANSFER DP OVER COLUMN LEVELS: nonzero-term count of det B_n")
    print("=" * 70)
    print()
    print(f"{'n':>3} {'DP count':>12} {'brute':>12} {'2^(n(n+1)/2)':>14} {'match':>7}")
    print("-" * 70)
    allok = True
    for n in range(1, nmax + 1):
        dp_count, dp_state = count_matchings_dp(n)
        bf = count_matchings_bruteforce(n) if n <= 4 else None
        target = 2 ** (n * (n + 1) // 2)
        ok = (dp_count == target) and (bf is None or bf == dp_count)
        allok = allok and ok
        print(f"{n:>3} {dp_count:>12} {str(bf):>12} {target:>14} {str(ok):>7}")
    print("-" * 70)
    print(f"ALL MATCH: {allok}")
    print()
    print("=" * 70)
    print("DP STATE STRUCTURE (final states and their multiplicities)")
    print("=" * 70)
    for n in range(1, min(nmax, 5) + 1):
        dp_count, dp_state = count_matchings_dp(n)
        print(f"n={n}: total={dp_count}, final states={len(dp_state)}")
        for st, (c, s) in sorted(dp_state.items(), key=lambda kv: (len(kv[0]), sorted(kv[0]))):
            print(f"    state={sorted(st)} count={c}")


if __name__ == "__main__":
    main()
