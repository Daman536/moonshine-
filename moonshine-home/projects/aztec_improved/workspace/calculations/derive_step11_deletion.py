"""
derive_step11_deletion.py

Verifies, by exhaustive enumeration on AZ(1..4), the deletion ("monomer") formula

        A(k) = sum_{sigma} N( AZ(k-1) \\ S(sigma) )                      (*)

where
  - R_k   = AZ(k) \\ AZ(k-1) is the outer ring,
  - a "ring configuration" sigma selects, for every tip of R_k, one of its
    neighbours in AZ(k-1), and for every adjacent pair of R_k either
    "closed" (the pair is one domino) or "open" (both cells match inward),
  - S(sigma) is the set of cells of AZ(k-1) consumed by the crossing dominoes,
  - N(region) is the number of domino tilings (perfect matchings) of region.

Also checks the ring anatomy for k >= 2:
  |R_k| = 4k,  #tips = 4(k-2),  each tip has exactly 2 inner neighbours,
  each pair-cell has exactly 1 inner neighbour + its partner.
(k = 1 is degenerate: R_1 = AZ(1) is a single 4-cycle with no pairs.)

And, for k = 3: the 16 tip assignments and their openable-pair distribution.
For k = 4: the number of valid tip assignments (3^4 = 81) and the distribution
by number of openable pairs (conjectured (47, 32, 2)).
For k = 5: the attachment structure of the tips of R_5 to R_4.
"""

import itertools
import json
from collections import Counter

JSON_OUT = "workspace/calculations/derive_step11_deletion.json"


# ---------------------------------------------------------------- geometry
def cells(n):
    """Cells (i,j) of AZ(n): |2i+1| + |2j+1| <= 2n."""
    if n <= 0:
        return []
    out = []
    for i in range(-n - 2, n + 3):
        for j in range(-n - 2, n + 3):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return sorted(out)


DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def neighbors(c, region):
    i, j = c
    return [(i + di, j + dj) for di, dj in DIRS if (i + di, j + dj) in region]


# ---------------------------------------------------------------- matchings
def count_matchings(region):
    """Number of perfect matchings of the induced grid graph on `region`."""
    region = set(region)
    if len(region) % 2:
        return 0
    memo = {}

    def rec(rem):
        if not rem:
            return 1
        if rem in memo:
            return memo[rem]
        # pick the remaining cell with the fewest available partners
        best, best_opts = None, None
        for c in rem:
            opts = [nb for nb in neighbors(c, region) if nb in rem]
            if best_opts is None or len(opts) < len(best_opts):
                best, best_opts = c, opts
        if not best_opts:
            memo[rem] = 0
            return 0
        total = 0
        for nb in best_opts:
            total += rec(rem - {best, nb})
        memo[rem] = total
        return total

    return rec(frozenset(region))


def enumerate_tilings(region):
    """Brute force list of tilings (each a frozenset of dominoes)."""
    region = set(region)
    out = []

    def rec(rem, acc):
        if not rem:
            out.append(frozenset(acc))
            return
        c = min(rem)
        for nb in neighbors(c, region):
            if nb in rem:
                acc.append(tuple(sorted((c, nb))))
                rec(rem - {c, nb}, acc)
                acc.pop()

    rec(frozenset(region), [])
    return out


# ---------------------------------------------------------------- ring anatomy
def ring_anatomy(k):
    Rk = set(cells(k)) - set(cells(k - 1))
    inner = set(cells(k - 1))
    tips = [c for c in Rk if not neighbors(c, Rk)]
    pair_cells = [c for c in Rk if neighbors(c, Rk)]
    seen, comps = set(), []
    for c in sorted(pair_cells):
        if c in seen:
            continue
        comp, stack = [], [c]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            comp.append(u)
            for nb in neighbors(u, Rk):
                if nb not in seen:
                    stack.append(nb)
        comps.append(sorted(comp))
    return Rk, inner, sorted(tips), comps


def ring_configs(k):
    """All consistent ring configurations sigma for R_k (k >= 2)."""
    Rk, inner, tips, pairs = ring_anatomy(k)
    tip_options = {t: neighbors(t, inner) for t in tips}
    pair_inner = [[nb for c in p for nb in neighbors(c, inner)] for p in pairs]

    configs = []
    tip_lists = [tip_options[t] for t in tips]
    for tip_choice in (itertools.product(*tip_lists) if tips else [()]):
        if len(set(tip_choice)) != len(tip_choice):
            continue                      # two tips cannot consume the same cell
        base = set(tip_choice)
        openable = []
        for pi in range(len(pairs)):
            inners = pair_inner[pi]
            if len(set(inners)) == 2 and all(x not in base for x in inners):
                openable.append(pi)
        for r in range(len(openable) + 1):
            for sub in itertools.combinations(openable, r):
                S = set(base)
                for pi in sub:
                    S.update(pair_inner[pi])
                if len(S) != len(base) + 2 * r:
                    continue
                configs.append({"tips": dict(zip(tips, tip_choice)),
                                "open": frozenset(sub),
                                "openable": tuple(openable),
                                "S": frozenset(S),
                                "n_open": r,
                                "n_crossing": len(tips) + 2 * r})
    anatomy = {"Rk": sorted(Rk), "inner": sorted(inner), "tips": tips,
               "pairs": pairs,
               "tip_option_sizes": [len(tip_options[t]) for t in tips]}
    return configs, anatomy


def main():
    report = {}

    # ---------- 1. ring anatomy checks (k >= 2)
    print("=" * 78)
    print("PANEL A -- ring anatomy: |R_k| = 4k, #tips = 4(k-2), valences (k>=2)")
    print("=" * 78)
    anat_rows = []
    for k in range(2, 6):
        Rk, inner, tips, pairs = ring_anatomy(k)
        tip_vals = Counter(len(neighbors(t, inner)) for t in tips)
        pair_vals = Counter()
        bad_pair = 0
        for p in pairs:
            for c in p:
                inn = neighbors(c, inner)
                pair_vals[len(inn)] += 1
                if len(inn) != 1:
                    bad_pair += 1
        row = {"k": k, "size_Rk": len(Rk), "size_inner": len(inner),
               "n_tips": len(tips), "n_pairs": len(pairs),
               "tip_inner_valence": {str(a): b for a, b in sorted(tip_vals.items())},
               "pair_cell_inner_valence": {str(a): b for a, b in sorted(pair_vals.items())},
               "pair_cells_with_nonunit_inner_valence": bad_pair}
        anat_rows.append(row)
        print(f"k={k}: |R_k|={len(Rk)} (4k={4*k})  |AZ(k-1)|={len(inner)}  "
              f"#tips={len(tips)} (4(k-2)={4*(k-2)})  #pairs={len(pairs)}")
        print(f"       tip inner-valences {dict(sorted(tip_vals.items()))}   "
              f"pair-cell inner-valences {dict(sorted(pair_vals.items()))}  bad={bad_pair}")
        assert len(Rk) == 4 * k, f"|R_k| != 4k at k={k}"
        assert len(tips) == 4 * (k - 2), f"#tips != 4(k-2) at k={k}"
        assert len(pairs) == 4 and all(len(p) == 2 for p in pairs), f"pair shape at k={k}"
        if k >= 3:
            assert set(tip_vals) == {2}, f"tips must have exactly 2 inner neighbours, k={k}"
        assert bad_pair == 0, f"pair cells must have exactly 1 inner neighbour, k={k}"
    report["anatomy"] = anat_rows

    # ---------- 2. deletion formula at k = 2, 3, 4
    print()
    print("=" * 78)
    print("PANEL B -- deletion formula  A(k) = sum_sigma N(AZ(k-1) \\ S(sigma))")
    print("=" * 78)
    del_rows = []
    for k in (2, 3, 4):
        inner = cells(k - 1)
        A_inner = count_matchings(inner)
        A_k = count_matchings(cells(k))
        assert len(enumerate_tilings(inner)) == A_inner
        configs, _ = ring_configs(k)

        c_by_S = Counter(c["S"] for c in configs)
        total = 0
        layer = Counter()
        layer_nconf = Counter()
        for S, mult in c_by_S.items():
            m = count_matchings(set(inner) - set(S))
            total += mult * m
            layer[len(S)] += mult * m
            layer_nconf[len(S)] += mult

        print(f"k={k}: A(k-1)={A_inner}  A(k)={A_k}  ratio={A_k // A_inner} (2^k={2**k})")
        print(f"      #ring configs sigma = {len(configs)},  distinct S: {len(c_by_S)}")
        print(f"      layers (|S| -> contribution)   {dict(sorted(layer.items()))}")
        print(f"      layers (|S| -> #sigma)         {dict(sorted(layer_nconf.items()))}")
        print(f"      sum_sigma N(...) = {total}   ==  A(k)? {total == A_k}")
        assert total == A_k, f"deletion formula FAILED at k={k}: {total} != {A_k}"
        assert A_k == 2 ** k * A_inner, f"ratio check failed at k={k}"
        del_rows.append({"k": k, "A_k_minus_1": A_inner, "A_k": A_k,
                         "ratio": A_k // A_inner,
                         "n_configs": len(configs), "n_distinct_S": len(c_by_S),
                         "layers_contribution": {str(a): b for a, b in sorted(layer.items())},
                         "layers_n_sigma": {str(a): b for a, b in sorted(layer_nconf.items())},
                         "sum_equals_A_k": total == A_k})
    report["deletion"] = del_rows

    # ---------- 3. k = 3 detail
    print()
    print("=" * 78)
    print("PANEL C -- k=3 detail: 16 tip assignments, openable-pair distribution")
    print("=" * 78)
    Rk, inner, tips, pairs = ring_anatomy(3)
    print(f"tips of R_3: {tips}")
    for t in tips:
        print(f"   tip {t}: inner neighbours {neighbors(t, inner)}")
    tip_opts = [neighbors(t, inner) for t in tips]
    dist = Counter()
    for choice in itertools.product(*tip_opts):
        if len(set(choice)) != len(choice):
            continue
        openable = 0
        for p in pairs:
            inners = [x for c in p for x in neighbors(c, inner)]
            if len(set(inners)) == 2 and all(x not in choice for x in inners):
                openable += 1
        dist[openable] += 1
    print(f"distribution of #openable pairs over the 16 tip assignments: "
          f"{dict(sorted(dist.items()))}")
    assert dict(sorted(dist.items())) == {0: 2, 1: 12, 2: 2}, "expected (2,12,2)"
    report["k3_openable_distribution"] = {str(a): b for a, b in sorted(dist.items())}

    # ---------- 4. k = 4 detail
    print()
    print("=" * 78)
    print("PANEL D -- k=4 detail: #valid tip assignments and openable-pair distribution")
    print("=" * 78)
    Rk, inner, tips, pairs = ring_anatomy(4)
    print(f"#tips of R_4 = {len(tips)}, #pairs = {len(pairs)}")
    tip_opts = [neighbors(t, inner) for t in tips]
    print(f"tip inner neighbour counts: {[len(o) for o in tip_opts]}")
    valid = 0
    dist4 = Counter()
    for choice in itertools.product(*tip_opts):
        if len(set(choice)) != len(choice):
            continue
        valid += 1
        openable = 0
        for p in pairs:
            inners = [x for c in p for x in neighbors(c, inner)]
            if len(set(inners)) == 2 and all(x not in choice for x in inners):
                openable += 1
        dist4[openable] += 1
    print(f"valid tip assignments = {valid}  (3^4 = {3**4})")
    print(f"distribution of #openable pairs: {dict(sorted(dist4.items()))}")
    assert valid == 81, f"expected 81 valid tip assignments, got {valid}"
    report["k4_tip_assignments"] = {
        "valid": valid,
        "distribution": {str(a): b for a, b in sorted(dist4.items())}}

    # ---------- 5. k = 5 attachment structure
    print()
    print("=" * 78)
    print("PANEL E -- k=5 attachment structure")
    print("=" * 78)
    R5, inner5, tips5, pairs5 = ring_anatomy(5)
    R4 = set(cells(4)) - set(cells(3))
    kinds = Counter()
    for t in tips5:
        nb = neighbors(t, inner5)
        nt = sum(1 for x in nb if not neighbors(x, R4))   # x is a tip of R_4
        kinds[(len(nb), nt)] += 1
    print(f"#tips of R_5 = {len(tips5)};  (inner valence, #inner-nb that are R_4 tips): "
          f"{dict(sorted(kinds.items()))}")
    report["k5_tip_kinds"] = {str(a): b for a, b in sorted(kinds.items())}
    assert dict(sorted(kinds.items())) == {(2, 1): 8, (2, 2): 4}, \
        "expected 8 with one R_4-tip neighbour and 4 with two"

    with open(JSON_OUT, "w") as fh:
        json.dump(report, fh, indent=1, default=str)
    print()
    print("ALL ASSERTIONS PASSED.  wrote", JSON_OUT)


if __name__ == "__main__":
    main()
