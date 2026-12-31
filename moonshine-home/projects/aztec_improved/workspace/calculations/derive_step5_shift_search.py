#!/usr/bin/env python3
"""
derive_step5_shift_search.py

Data-only exhaustive search for a "shift + fill" mechanism AZ(n) -> AZ(n+1).

Model (from workspace/problem.md; the enumerator was verified in
derive_step1_enumerate.py):
    cells of AZ(n) : (i,j) in Z^2 with |2i+1| + |2j+1| <= 2n
    adjacency      : |di| + |dj| == 1
    A(1)=2, A(2)=8, A(3)=64, A(4)=1024   (recomputed here by DFS, not hard-coded)

Family SHIFT (stated BEFORE the search, per mechanism-self-derivation step 3):
    A rule rho assigns to every domino class a direction in {E,W,N,S}.
    Class of a domino D = (orientation(D), i mod 2, j mod 2) of the
    lexicographically smaller cell of D.  |classes| = 8, |rules| = 4^8 = 65536.
    (The coarser family (orientation, (i+j) mod 2) is a coarsening of this one,
     so searching all 65536 rules also searches the 256 coarser rules.)
    For a tiling T of AZ(n):  shift_rho(T) = { D + rho(class(D)) : D in T }.

Acceptance criteria (fixed before the search):
    C1  every shifted domino lies inside AZ(n+1)
    C2  the shifted dominoes are pairwise disjoint
    C3  the set R(T) of cells of AZ(n+1) left uncovered by shift_rho(T) has
        exactly 2^(n+1) domino tilings, for EVERY tiling T of AZ(n)
    C4  the induced map
            (T, filling of R(T))  |-->  shift_rho(T) union filling
        is a bijection onto the tilings of AZ(n+1): pairwise distinct images,
        and image count = A(n+1) computed independently by DFS.
    C5  the rule is n-uniform (same rule for every n) -- built in, since the
        class universe is fixed once over n <= 3.

Search is staged: all rules at n=1; survivors at n=2; survivors at n=3.
"""
import itertools
import sys

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DNAME = ['E', 'W', 'N', 'S']

_MEMO = {}


def cells(n):
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return sorted(out)


def adj_dominoes(n):
    cs = set(cells(n))
    out = []
    for (i, j) in sorted(cs):
        for (di, dj) in ((1, 0), (0, 1)):
            q = (i + di, j + dj)
            if q in cs:
                out.append(frozenset(((i, j), q)))
    return out


def enumerate_tilings(n):
    cs = set(cells(n))
    nbr = {c: [] for c in cs}
    for D in adj_dominoes(n):
        a, b = sorted(tuple(D))
        nbr[a].append(b)
        nbr[b].append(a)
    order = sorted(cs)
    res = []

    def rec(cov, acc):
        nxt = None
        for c in order:
            if c not in cov:
                nxt = c
                break
        if nxt is None:
            res.append(frozenset(acc))
            return
        for q in nbr[nxt]:
            if q not in cov:
                rec(cov | {nxt, q}, acc + [frozenset((nxt, q))])

    rec(frozenset(), [])
    return res


def cls2(D):
    a, b = sorted(tuple(D))
    orient = 'H' if a[0] != b[0] else 'V'
    return (orient, a[0] % 2, a[1] % 2)


def region_tilings(R):
    """All domino tilings of the cell set R (tuple of frozensets of dominoes)."""
    got = _MEMO.get(R)
    if got is not None:
        return got
    if not R:
        out = (frozenset(),)
    else:
        c = min(R)
        acc = []
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (c[0] + di, c[1] + dj)
            if q in R:
                for rest in region_tilings(R - {c, q}):
                    acc.append(rest | frozenset([frozenset((c, q))]))
        out = tuple(acc)
    _MEMO[R] = out
    return out


def shifted_config(rule, row):
    """row: list of (a, b, class_index).  Return (occ, dominoes) or None if the
    shifted dominoes are not pairwise disjoint."""
    occ = set()
    doms = []
    for (a, b, ci) in row:
        di, dj = DIRS[rule[ci]]
        p = (a[0] + di, a[1] + dj)
        q = (b[0] + di, b[1] + dj)
        if p in occ or q in occ:
            return None
        occ.add(p)
        occ.add(q)
        doms.append(frozenset((p, q)))
    return occ, doms


def stage_filter(rules, n, prep_n, target_cells, need):
    _MEMO.clear()
    surv = []
    for rule in rules:
        good = True
        for row in prep_n:
            r = shifted_config(rule, row)
            if r is None:
                good = False
                break
            occ, doms = r
            for c in occ:
                if c not in target_cells:
                    good = False
                    break
            if not good:
                break
            R = frozenset(target_cells - occ)
            if len(region_tilings(R)) != need:
                good = False
                break
        if good:
            surv.append(rule)
    return surv


def bijection_report(rule, n, prep_n, target_cells, tilings_next, need):
    """C4 check for one rule at one n."""
    _MEMO.clear()
    next_set = set(tilings_next)
    images = []
    for row in prep_n:
        r = shifted_config(rule, row)
        if r is None:
            return None
        occ, doms = r
        for c in occ:
            if c not in target_cells:
                return None
        R = frozenset(target_cells - occ)
        fills = region_tilings(R)
        if len(fills) != need:
            return None
        for f in fills:
            images.append(frozenset(doms) | f)
    nimg = len(images)
    ndist = len(set(images))
    all_valid = all(im in next_set for im in images)
    return dict(n=n, images=nimg, distinct=ndist, A_next=len(tilings_next),
                all_valid=all_valid, expected=need * len(prep_n))


def main():
    sys.setrecursionlimit(100000)
    til = {}
    for n in (1, 2, 3, 4):
        t = enumerate_tilings(n)
        til[n] = t
        exp = 2 ** (n * (n + 1) // 2)
        print("[count] n=%d A(n)=%d formula=2^(n(n+1)/2)=%d match=%s"
              % (n, len(t), exp, len(t) == exp))

    univ = {}
    for n in (1, 2, 3):
        for D in adj_dominoes(n):
            univ.setdefault(cls2(D), len(univ))
    classes = sorted(univ)
    cidx = {c: k for k, c in enumerate(classes)}
    nrules = 4 ** len(classes)
    print("[rule space] classes=%s" % (classes,))
    print("[rule space] |classes|=%d  |rules|=%d" % (len(classes), nrules))

    prep = {}
    for n in (1, 2, 3):
        rows = []
        for T in sorted(til[n], key=lambda s: sorted(sorted(tuple(d)) for d in s)):
            row = []
            for D in sorted(T, key=lambda s: sorted(tuple(s))):
                a, b = sorted(tuple(D))
                row.append((a, b, cidx[cls2(D)]))
            rows.append(row)
        prep[n] = rows
        print("[prep] n=%d  tilings=%d  dominoes per tiling=%d"
              % (n, len(rows), len(rows[0])))

    tcells = {k: set(cells(k)) for k in (2, 3, 4)}

    rules = list(itertools.product(range(4), repeat=len(classes)))
    print("[search] enumerated %d rules" % len(rules))

    s1 = stage_filter(rules, 1, prep[1], tcells[2], 2 ** 2)
    print("[stage n=1] survivors = %d" % len(s1))
    s2 = stage_filter(s1, 2, prep[2], tcells[3], 2 ** 3)
    print("[stage n=2] survivors = %d" % len(s2))
    s3 = stage_filter(s2, 3, prep[3], tcells[4], 2 ** 4)
    print("[stage n=3] survivors = %d" % len(s3))

    if s3:
        for rule in s3[:20]:
            desc = {str(classes[k]): DNAME[rule[k]] for k in range(len(classes))}
            print("[survivor] %s" % desc)
            for n in (1, 2, 3):
                rep = bijection_report(rule, n, prep[n], tcells[n + 1],
                                       til[n + 1], 2 ** (n + 1))
                print("    C4 n=%d -> %s" % (n, rep))
    else:
        print("[result] NO rule of the SHIFT family (classes = orientation x i%2 x j%2)")
        print("[result] satisfies C1-C3 at n=1,2,3.  FAMILY REFUTED.")


if __name__ == "__main__":
    main()
