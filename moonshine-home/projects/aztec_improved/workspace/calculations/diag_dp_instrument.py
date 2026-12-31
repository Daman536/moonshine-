"""
Instrument the transfer DP on n=1 and n=2 to find where it loses the matchings.
Print, for each column level, the state set, need_left, and the enumerated
assignments.
"""
import sys
sys.path.insert(0, "workspace/calculations")
from level_transfer_dp import build_B


def instrument(n):
    B, rows, cols, ts, levels = build_B(n)
    row_levels = [t for t in ts if t % 2 == 0]
    col_levels = [t for t in ts if t % 2 == 1]
    row_of = {}
    for t in row_levels:
        for c in levels[t]:
            row_of[c] = t
    local = {}
    for t in row_levels:
        for k, c in enumerate(sorted(levels[t])):
            local[c] = k
    size_of = {t: len(levels[t]) for t in row_levels}

    print(f"===== n={n} =====")
    print(f"row_levels={row_levels} sizes={ {t: size_of[t] for t in row_levels} }")
    print(f"col_levels={col_levels}")

    dp = {frozenset(): 1}
    for u in col_levels:
        left_rl = u - 1 if (u - 1) in size_of else None
        right_rl = u + 1 if (u + 1) in size_of else None
        cols_u = sorted(levels[u])
        m = len(cols_u)
        col_adj = []
        for c in cols_u:
            i, j = c
            lst = []
            for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (i + di, j + dj)
                if nb in row_of:
                    lst.append((row_of[nb], local[nb]))
            col_adj.append(lst)
        print(f"\n-- column level u={u}: left_rl={left_rl} right_rl={right_rl} m={m}")
        for ci, a in enumerate(col_adj):
            print(f"     col {ci} {cols_u[ci]} adj={a}")

        newdp = {}
        for state, cnt in dp.items():
            used_left = set(state) if left_rl is not None else set()
            need_left = (set(range(size_of[left_rl])) - used_left) if left_rl is not None else set()
            print(f"   state={sorted(state)} cnt={cnt} need_left={sorted(need_left)}")
            results = []

            def dfs(ci, used_rows):
                if ci == m:
                    if need_left <= used_rows:
                        results.append(frozenset(used_rows))
                    return
                for (rl, lr) in col_adj[ci]:
                    if (rl, lr) in used_rows:
                        continue
                    used_rows.add((rl, lr))
                    dfs(ci + 1, used_rows)
                    used_rows.discard((rl, lr))

            dfs(0, set())
            print(f"     -> {len(results)} assignments: {[sorted(r) for r in results]}")
            for res in results:
                ns = frozenset(lr for (rl, lr) in res if rl == right_rl) if right_rl is not None else frozenset()
                newdp[ns] = newdp.get(ns, 0) + cnt
        dp = newdp
        print(f"   newdp = { {tuple(sorted(k)): v for k, v in dp.items()} }")
    print(f"TOTAL = {sum(dp.values())}\n")


for n in (1, 2):
    instrument(n)
