#!/usr/bin/env python3
"""
derive_step6_ascii_census.py

Panel A  ASCII picture of all 8 tilings of AZ(2) (cell letters E/W/N/S give the
         direction of the domino partner of that cell; '.' = not a cell).
Panel B  The grouping keys of Panel C (step5b) with multiplicity > 1, for
         n=1->2 and n=2->3: which tilings share (inner dominoes, exposed cells).
Panel C  Completion census: over ALL partial tilings S of AZ(n+1) (all sets of
         pairwise disjoint dominoes), histogram of #tilings(AZ(n+1) \\ union S)
         by |S|, for n=1->2 and n=2->3.  In particular: which partial tilings
         have exactly 2^(n+1) completions.
"""
import sys
from collections import defaultdict

_MEMO = {}


def cells(n):
    return sorted((i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
                  if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n)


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


def region_tilings(R):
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


def art(n, T):
    cs = set(cells(n))
    partner = {}
    for D in T:
        a, b = sorted(tuple(D))
        partner[a] = b
        partner[b] = a
    lines = []
    for j in range(n - 1, -n - 1, -1):
        row = []
        for i in range(-n, n + 1):
            if (i, j) not in cs:
                row.append('.')
                continue
            p = partner[(i, j)]
            di, dj = p[0] - i, p[1] - j
            row.append({(1, 0): 'E', (-1, 0): 'W', (0, 1): 'N', (0, -1): 'S'}[(di, dj)])
        lines.append('   ' + ''.join(row))
    return lines


def main():
    sys.setrecursionlimit(100000)
    til = {n: enumerate_tilings(n) for n in (1, 2, 3)}
    for n in (1, 2, 3):
        print("[count] A(%d) = %d" % (n, len(til[n])))

    print("=" * 72)
    print("PANEL A: all 8 tilings of AZ(2)  (rows j=1..-2, cols i=-2..1)")
    print("  cells of AZ(2): %s" % (cells(2),))
    for k, T in enumerate(sorted(til[2], key=lambda s: sorted(sorted(tuple(d)) for d in s))):
        print("  tiling #%d : %s" % (k, art(2, T)))

    print("=" * 72)
    print("PANEL B: grouping keys (inner dominoes of AZ(n), exposed cells) with multiplicity > 1")
    for n in (1, 2):
        inner = set(cells(n))
        keys = defaultdict(list)
        for k, T in enumerate(sorted(til[n + 1], key=lambda s: sorted(sorted(tuple(d)) for d in s))):
            inner_doms = []
            exposed = set()
            for D in T:
                a, b = sorted(tuple(D))
                if a in inner and b in inner:
                    inner_doms.append(D)
                elif a in inner or b in inner:
                    exposed |= ({a, b} & inner)
            keys[(frozenset(inner_doms), frozenset(exposed))].append(k)
        print("  n=%d -> %d : %d keys for %d tilings" % (n, n + 1, len(keys), len(til[n + 1])))
        for key, ks in sorted(keys.items(), key=lambda kv: -len(kv[1])):
            if len(ks) > 1:
                print("    multiplicity %d : tilings %s" % (len(ks), ks))
                print("      inner_doms = %s" % sorted(sorted(tuple(d)) for d in key[0]))
                print("      exposed    = %s" % sorted(key[1]))

    print("=" * 72)
    print("PANEL C: completion census over ALL partial tilings of AZ(n+1)")
    for n in (1, 2):
        allcells = set(cells(n + 1))
        doms = adj_dominoes(n + 1)
        hist = defaultdict(lambda: defaultdict(int))
        target = 2 ** (n + 1)
        good_by_size = defaultdict(int)
        tot = 0

        def rec(k, used, chosen):
            nonlocal tot
            # record current partial tiling
            R = frozenset(allcells - used)
            nt = len(region_tilings(R))
            hist[k][nt] += 1
            if nt == target:
                good_by_size[k] += 1
            tot += 1
            for idx in range(k, len(doms)):
                D = doms[idx]
                a, b = tuple(D)
                if a not in used and b not in used:
                    rec(idx + 1, used | {a, b}, chosen + [D])

        rec(0, set(), [])
        print("  n=%d -> AZ(%d): %d cells, %d candidate dominoes, %d partial tilings"
              % (n, n + 1, len(allcells), len(doms), tot))
        for k in sorted(hist):
            print("    |S|=%2d : completions histogram %s"
                  % (k, dict(sorted(hist[k].items()))))
        print("    partial tilings with exactly 2^(n+1)=%d completions, by |S|: %s"
              % (target, dict(sorted(good_by_size.items()))))


if __name__ == "__main__":
    main()
