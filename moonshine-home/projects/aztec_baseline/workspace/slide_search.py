"""Decisive experiment: is the naive restriction map AZ(n) -> AZ(n-1) the 2^n-to-1 map?

AZ(n-1) is literally a subset of AZ(n) (|2i+1|+|2j+1| <= 2(n-1) implies <= 2n).
For a tiling T of AZ(n), let R(T) = dominoes of T lying entirely inside AZ(n-1).
Question: when does R(T) tile AZ(n-1)?

Also: for each tiling T, enumerate all subsets S of dominoes with |S| = 2n
(the cell-count-forced size) whose complement is exactly AZ(n-1).
"""
import sys
from itertools import combinations


def cells(n):
    return frozenset(
        (i, j)
        for i in range(-n, n)
        for j in range(-n, n)
        if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n
    )


def tilings(n):
    C = cells(n)
    order = sorted(C)
    res = []

    def rec(covered, doms):
        first = None
        for c in order:
            if c not in covered:
                first = c
                break
        if first is None:
            res.append(frozenset(doms))
            return
        i, j = first
        for d in (((i, j), (i + 1, j)), ((i, j), (i, j + 1))):
            if all(x in C and x not in covered for x in d):
                rec(covered | set(d), doms + [frozenset(d)])

    rec(frozenset(), [])
    return res


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    Cn, Cm = cells(n), cells(n - 1)
    print(f"n={n}: |AZ(n)|={len(Cn)}  |AZ(n-1)|={len(Cm)}  nested={Cm <= Cn}")
    Tn, Tm = tilings(n), tilings(n - 1)
    print(f"#tilings AZ({n}) = {len(Tn)},  #tilings AZ({n-1}) = {len(Tm)}")
    print(f"ratio = {len(Tn) / len(Tm)}   (2^n = {2 ** n})")

    # --- Experiment A: naive restriction map ---
    fibers = {}
    n_restrict = 0
    for T in Tn:
        R = frozenset(d for d in T if d <= Cm)
        if frozenset().union(*R) == Cm if R else False:
            n_restrict += 1
            fibers[R] = fibers.get(R, 0) + 1
    print(f"\n[A] tilings of AZ({n}) whose inside-dominoes tile AZ({n-1}): {n_restrict}")
    if fibers:
        vals = sorted(fibers.values())
        print(f"    distinct fibers: {len(fibers)}; fiber sizes: {vals}")
        print(f"    all fibers equal? {len(set(vals)) == 1}")
    else:
        print("    -> naive restriction map is EMPTY (no tiling restricts)")

    # --- Experiment B: subsets S with |S| = 2n and complement exactly AZ(n-1) ---
    need = 2 * n
    total = 0
    per_tiling = []
    for T in Tn:
        Tl = list(T)
        cnt = 0
        if len(Tl) >= need:
            for S in combinations(Tl, need):
                cov = frozenset().union(*S) if S else frozenset()
                if Cn - cov == Cm:
                    cnt += 1
        per_tiling.append(cnt)
        total += cnt
    print(f"\n[B] subsets S (|S|={need}) with AZ(n) minus cells(S) == AZ(n-1):")
    print(f"    total over all tilings: {total}")
    print(f"    per-tiling counts: {sorted(set(per_tiling))} "
          f"(min {min(per_tiling)}, max {max(per_tiling)})")
    print(f"    tilings with >=1 such S: {sum(1 for c in per_tiling if c > 0)} / {len(Tn)}")


if __name__ == "__main__":
    main()
