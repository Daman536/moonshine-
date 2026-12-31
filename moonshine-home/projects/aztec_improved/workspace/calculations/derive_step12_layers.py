"""
derive_step12_layers.py

Extends the deletion-formula verification (derive_step11) to k = 5 and studies
the layer structure

        A(k) = sum_{|S| = 4(k-2), 4(k-2)+2, 4(k-1)}  (contribution of that layer)

Conjectures examined (from k = 2,3,4):
  * exactly three layers, at |S| = 4(k-2), 4(k-2)+2, 4(k-1);
  * top layer contribution  = 2 * A(k-2)   (with exactly 2 ring configs);
  * normalised layer vector, dividing by mult_k := A(k-1) / 2^(k-2):
        (4^(k-1) - 2^k + 1,  2^k - 2,  1)
"""

import json
from collections import Counter
from functools import lru_cache

from derive_step11_deletion import cells, neighbors, ring_anatomy, ring_configs

JSON_OUT = "workspace/calculations/derive_step12_layers.json"

_MATCH_CACHE = {}


def count_matchings(region):
    key = frozenset(region)
    if key in _MATCH_CACHE:
        return _MATCH_CACHE[key]
    region = set(key)
    if len(region) % 2:
        _MATCH_CACHE[key] = 0
        return 0
    memo = {}

    def rec(rem):
        if not rem:
            return 1
        if rem in memo:
            return memo[rem]
        best, best_opts = None, None
        for c in rem:
            opts = [nb for nb in neighbors(c, region) if nb in rem]
            if best_opts is None or len(opts) < len(best_opts):
                best, best_opts = c, opts
        total = 0
        for nb in best_opts:
            total += rec(rem - {best, nb})
        memo[rem] = total
        return total

    val = rec(key)
    _MATCH_CACHE[key] = val
    return val


def main():
    report = {"layers": []}
    prev = {0: 1}
    A = {0: 1}
    for k in range(1, 6):
        A[k] = count_matchings(cells(k))
    print("A(0..5) =", [A[k] for k in range(0, 6)])
    assert [A[k] for k in range(1, 6)] == [2, 8, 64, 1024, 32768]

    print()
    print("=" * 78)
    print("LAYER STRUCTURE OF THE DELETION FORMULA, k = 2..5")
    print("=" * 78)
    for k in range(2, 6):
        inner = cells(k - 1)
        configs, _ = ring_configs(k)
        c_by_S = Counter(c["S"] for c in configs)
        layer, layer_nconf = Counter(), Counter()
        total = 0
        for S, mult in c_by_S.items():
            m = count_matchings(set(inner) - set(S))
            total += mult * m
            layer[len(S)] += mult * m
            layer_nconf[len(S)] += mult
        ok = (total == A[k])
        mult_k = A[k - 1] // 2 ** (k - 2)
        norm = [layer.get(s, 0) // mult_k for s in (4 * (k - 2), 4 * (k - 2) + 2, 4 * (k - 1))]
        pred = [4 ** (k - 1) - 2 ** k + 1, 2 ** k - 2, 1]
        top_ok = (layer[4 * (k - 1)] == 2 * A[k - 2])
        print(f"k={k}: A(k)={A[k]}  sum over sigma = {total}  (equal: {ok})")
        print(f"      #sigma total = {len(configs)}   distinct S = {len(c_by_S)}")
        print(f"      layers |S| : contribution  {dict(sorted(layer.items()))}")
        print(f"      layers |S| : #sigma         {dict(sorted(layer_nconf.items()))}")
        print(f"      mult_k = A(k-1)/2^(k-2) = {mult_k}")
        print(f"      normalised layers = {norm}   conjectured = {pred}   match: {norm == pred}")
        print(f"      top layer == 2*A(k-2)?  {layer[4*(k-1)]} vs {2*A[k-2]}  -> {top_ok}")
        assert ok, f"deletion identity failed at k={k}"
        report["layers"].append({
            "k": k, "A_k": A[k], "n_sigma": len(configs), "n_distinct_S": len(c_by_S),
            "layer_contribution": {str(a): b for a, b in sorted(layer.items())},
            "layer_n_sigma": {str(a): b for a, b in sorted(layer_nconf.items())},
            "mult_k": mult_k, "normalised": norm, "conjectured": pred,
            "norm_matches": norm == pred, "top_equals_2A_k_minus_2": top_ok})

    print()
    print("=" * 78)
    print("WHERE DOES THE TOP LAYER 2*A(k-2) COME FROM?")
    print("=" * 78)
    for k in range(2, 6):
        inner = cells(k - 1)
        configs, _ = ring_configs(k)
        shell = set(cells(k - 1)) - set(cells(k - 2))
        hitters = [c for c in configs if set(c["S"]) == shell]
        print(f"k={k}: #sigma with S = full shell R_(k-1) = {len(hitters)}; "
              f"N(AZ(k-1)\\\\R_(k-1)) = {count_matchings(set(inner)-shell)} vs A(k-2)={A[k-2]}")
        report["layers"][k - 2]["n_sigma_full_shell"] = len(hitters)

    with open(JSON_OUT, "w") as fh:
        json.dump(report, fh, indent=1, default=str)
    print()
    print("wrote", JSON_OUT)


if __name__ == "__main__":
    main()
