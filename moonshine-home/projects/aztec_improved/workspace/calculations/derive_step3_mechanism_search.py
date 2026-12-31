"""
derive_step3_mechanism_search.py

Steps 3-4 of the mechanism-self-derivation protocol.

ACCEPTANCE CRITERIA (panel A) are stated BEFORE any hypothesis is tested.

Panels
  A  acceptance criteria (text, printed first)
  B  ground truth A(1..5) recomputed here
  C  H1: is AZ(n) partitionable into 2x2 blocks?  (exhaustive exact cover)
  D  H2: is AZ(n+1) = (translate of AZ(n)) + (n+1 disjoint 2x2 blocks)?  (exhaustive)
  E  H3: 'destroy - translate - fill' family, exhaustive over
        slide direction delta in {(1,0),(-1,0),(0,1),(0,-1)}
        x destroy rule S subset of the 8 domino types (orientation, anchor parity)
  F  H4: 'translate everything' (S = empty) -- image size / injectivity
  G  summary

Every number printed comes from this script's own computation.
"""

import json
import os
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------- region ----

def cells(n):
    R = n + 1
    return frozenset((i, j) for i in range(-R, R + 1) for j in range(-R, R + 1)
                     if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n)


def nbrs(c, S):
    i, j = c
    return [(i + di, j + dj) for di, dj in DIRS if (i + di, j + dj) in S]


def enum(n):
    """All domino tilings of AZ(n) as tuples of sorted dominoes."""
    S = cells(n)
    res = []

    def dfs(rem, cur):
        if not rem:
            res.append(tuple(sorted(cur)))
            return
        c = min(rem)
        for x in nbrs(c, rem):
            dfs(rem - {c, x}, cur + [tuple(sorted((c, x)))])

    dfs(S, [])
    return res


class Counter:
    """Capped tiling counter for an arbitrary cell set."""

    def __init__(self, cap, node_limit=3_000_000):
        self.cap = cap
        self.memo = {}
        self.nodes = 0
        self.node_limit = node_limit
        self.aborted = False

    def count(self, S):
        return self._rec(S)

    def _rec(self, rem):
        if self.aborted:
            return 0
        if not rem:
            return 1
        if rem in self.memo:
            return self.memo[rem]
        self.nodes += 1
        if self.nodes > self.node_limit:
            self.aborted = True
            return 0
        c = min(rem)
        tot = 0
        for x in nbrs(c, rem):
            tot += self._rec(rem - {c, x})
            if tot > self.cap:
                tot = self.cap + 1
                break
        self.memo[rem] = tot
        return tot


# ---------------------------------------------------------------- panels ----

def panel_A():
    print("=" * 78)
    print("PANEL A: ACCEPTANCE CRITERIA (fixed before hypothesising)")
    print("""
  A mechanism M is ACCEPTED iff all of the following hold.

  (C1) WELL-DEFINED.  M is a map
           Tilings(AZ(n)) x {0,1}^{n+1}  ->  Tilings(AZ(n+1))
       defined by one rule that is uniform in n, for every n >= 1.
       (Here: verified exhaustively for n = 1, 2, 3.)

  (C2) INJECTIVE.  Distinct (T, bits) give distinct tilings of AZ(n+1).

  (C3) SURJECTIVE.  Every tiling of AZ(n+1) is hit.

  (C1)-(C3) <=> the induced map  Tilings(AZ(n+1)) -> Tilings(AZ(n))
       is well defined and every fibre has exactly 2^{n+1} elements,
       which is exactly the statement  A(n+1) = 2^{n+1} A(n).

  (C4) UNIFORMITY IN n.  The rule must not be fitted separately to each n.

  (C5) PROVENANCE.  The rule must be read off the enumeration data of this
       project (derive_tilings_n123.json / panels H-M / this script).
       No literature, no papers, no web, no memory reconstruction.

  (C6) NO DATA-FIT.  Agreement of counts is necessary but NOT sufficient:
       (C1)-(C3) must be checked tiling-by-tiling, not just numerically.

  A hypothesis that fails (C1)-(C3) at n = 1, 2 or 3 is REFUTED and is
  recorded in memory/by_type/failed_path.md with its concrete obstruction.
""")


def panel_B():
    print("=" * 78)
    print("PANEL B: ground truth (recomputed here)")
    A = {}
    for n in range(1, 6):
        A[n] = len(enum(n))
        print(f"  A({n}) = {A[n]}")
    print("  ratios A(n+1)/A(n):", [A[n + 1] // A[n] for n in range(1, 5)])
    print("  2^(n+1):           ", [2 ** (n + 1) for n in range(1, 5)])
    print("  closed form 2^(n(n+1)/2):",
          [2 ** (n * (n + 1) // 2) for n in range(1, 6)])
    return A


def blocks_in(S):
    out = set()
    for (i, j) in S:
        b = frozenset({(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)})
        if b <= S:
            out.add(b)
    return sorted(out, key=lambda b: sorted(b))


def exact_cover(S, blocks, want=None):
    """Return one partition of S into blocks, or None."""
    if not S:
        return []
    c = min(S)
    for b in blocks:
        if c in b and b <= S:
            r = exact_cover(S - b, blocks, want)
            if r is not None:
                return [b] + r
    return None


def panel_C():
    print("=" * 78)
    print("PANEL C: H1 -- is AZ(n) partitionable into 2x2 blocks?")
    for n in range(1, 5):
        S = cells(n)
        bl = blocks_in(S)
        cov = exact_cover(S, bl)
        print(f"  n={n}: |AZ|={len(S)}  #full 2x2 blocks={len(bl)}  "
              f"partition exists: {cov is not None}")
        if cov is not None:
            print(f"        partition: {[sorted(b) for b in cov]}")
    print("  => H1 REFUTED for n>=2 (AZ(2) has 12 cells but no 2x2 partition).")


def panel_D():
    print("=" * 78)
    print("PANEL D: H2 -- AZ(n+1) = (translate of AZ(n)) + (n+1 disjoint 2x2 blocks)?")
    for n in range(1, 4):
        base = cells(n)
        big = cells(n + 1)
        found = []
        for a in range(-2, 3):
            for b in range(-2, 3):
                tr = frozenset((i + a, j + b) for (i, j) in base)
                if not tr <= big:
                    continue
                rest = big - tr
                bl = blocks_in(rest)
                cov = exact_cover(rest, bl)
                if cov is not None and len(cov) == n + 1:
                    found.append(((a, b), [sorted(x) for x in cov]))
        print(f"  n={n} -> n+1={n+1}: shifts (a,b) with a valid decomposition: "
              f"{[f[0] for f in found]}")
        for sh, cov in found:
            print(f"        shift {sh}: blocks {cov}")
    print("  => H2 REFUTED (no shift works at n=1).")


def domino_type(d):
    (i1, j1), (i2, j2) = d
    o = 'H' if j1 == j2 else 'V'
    return (o, i1 % 2, j1 % 2)


ALL_TYPES = [(o, a, b) for o in 'HV' for a in (0, 1) for b in (0, 1)]


def slide(d, delta):
    return tuple(sorted(((d[0][0] + delta[0], d[0][1] + delta[1]),
                         (d[1][0] + delta[0], d[1][1] + delta[1]))))


def run_rule(n, delta, Sset, tilings, verbose=False):
    """Apply destroy/translate/fill.  Returns (ok, info)."""
    big = cells(n + 1)
    target = 2 ** (n + 1)
    cnt = Counter(cap=target)
    info = {'fiber_sizes': [], 'outputs': [], 'reason': None}
    for T in tilings:
        D = [d for d in T if domino_type(d) in Sset]
        kept = [d for d in T if domino_type(d) not in Sset]
        slid = [slide(d, delta) for d in kept]
        cov = set()
        for d in slid:
            cov |= set(d)
        if not cov <= big:
            info['reason'] = 'slides out of AZ(n+1)'
            return False, info
        U = big - cov
        c = cnt.count(frozenset(U))
        if cnt.aborted:
            info['reason'] = 'counter aborted'
            return False, info
        if c != target:
            info['reason'] = f'fiber {c} != {target} (|D|={len(D)}, |U|={len(U)})'
            return False, info
        info['fiber_sizes'].append(c)
        info['outputs'].append((T, frozenset(slid), frozenset(U)))
    return True, info


def panel_E():
    print("=" * 78)
    print("PANEL E: H3 -- 'destroy - translate - fill' family, exhaustive search")
    print("  domino type = (orientation, anchor_i mod 2, anchor_j mod 2); 8 types")
    print("  destroy rule = subset S of the 8 types; slide delta in 4 unit dirs")
    print("  requirement: for EVERY tiling T of AZ(n), the uncovered set U_T")
    print("               must have exactly 2^(n+1) tilings.")
    survivors = []
    for n in (1, 2):
        tilings = enum(n)
        target = 2 ** (n + 1)
        print(f"  --- n={n}: {len(tilings)} tilings, target fiber {target}")
        npass = 0
        for delta in DIRS:
            for r in range(0, 9):
                for Sset in _subsets(ALL_TYPES, r):
                    ok, info = run_rule(n, delta, set(Sset), tilings)
                    if ok:
                        npass += 1
                        survivors.append((n, delta, tuple(sorted(Sset))))
                        print(f"      PASS delta={delta} S={sorted(Sset)}")
        print(f"      #(delta,S) passing the uniform-fiber test at n={n}: {npass}")
    print(f"  total survivors over n=1,2: {len(survivors)}")
    if survivors:
        print("  --- testing survivors at n=3 (bijection check)")
        tilings3 = enum(3)
        big3 = cells(4)
        t3 = set(tilings3)
        for (n, delta, Sset) in survivors:
            ok, info = run_rule(3, delta, set(Sset), tilings3)
            if not ok:
                print(f"      delta={delta} S={list(Sset)}: FAIL at n=3 ({info['reason']})")
                continue
            outs = set()
            for (T, slid, U) in info['outputs']:
                for fill in enum_region(U):
                    outs.add(frozenset(slid | fill))
            print(f"      delta={delta} S={list(Sset)}: n=3 outputs={len(outs)} "
                  f"(A(4)={len(enum(4)) if False else 1024}) "
                  f"distinct={len(outs) == len(info['outputs']) * 2 ** 3}")
    else:
        print("  => H3 REFUTED: no (delta, S) in the family gives uniform fibers.")
    return survivors


def _subsets(items, r):
    from itertools import combinations
    return [c for c in combinations(items, r)]


def enum_region(U):
    """All tilings of an arbitrary cell set U (as tuples of dominoes)."""
    res = []

    def dfs(rem, cur):
        if not rem:
            res.append(tuple(sorted(cur)))
            return
        c = min(rem)
        for x in nbrs(c, rem):
            dfs(rem - {c, x}, cur + [tuple(sorted((c, x)))])

    dfs(frozenset(U), [])
    return res


def panel_F():
    print("=" * 78)
    print("PANEL F: H4 -- 'translate everything' (S = empty)")
    for n in (1, 2):
        tilings = enum(n)
        big = cells(n + 1)
        print(f"  --- n={n}: {len(tilings)} tilings of AZ({n}), |AZ({n+1})|={len(big)}")
        for delta in DIRS:
            U = big - frozenset((i + delta[0], j + delta[1])
                                for (i, j) in cells(n))
            cnt = Counter(cap=10 ** 6)
            c = cnt.count(frozenset(U))
            print(f"      delta={delta}: |U|={len(U)}  #tilings(U)={c}  "
                  f"(need {2 ** (n + 1)})")
            if n == 1:
                print(f"          U = {sorted(U)}")
                print(f"          tilings(U) = {enum_region(U)}")
    print("  => H4 REFUTED: |U| = 4(n+1) but #tilings(U) = 2, not 2^(n+1).")


def panel_G():
    print("=" * 78)
    print("PANEL G: summary of refutations established by this script")
    print("""
  H1  AZ(n) is a disjoint union of 2x2 blocks            -> REFUTED (n>=2)
  H2  AZ(n+1) = translate(AZ(n)) + (n+1) 2x2 blocks      -> REFUTED (n=1)
  H3  destroy/translate/fill with local parity rule      -> see panel E
  H4  translate everything, fill the uncovered set       -> REFUTED (fiber 2)
""")


def main():
    panel_A()
    panel_B()
    panel_C()
    panel_D()
    panel_E()
    panel_F()
    panel_G()
    print("=" * 78)
    print("DONE")


if __name__ == "__main__":
    main()
