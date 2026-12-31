#!/usr/bin/env python3
"""
derive_step5b_diag.py

Three panels, all data-only.

Panel A  WHY the pure SHIFT family died at n=1:
         for every one of the 65536 rules of the class function
         (orientation, i mod 2, j mod 2), for each of the two tilings of AZ(1),
         report the distribution of
             (#shifted dominoes that leave AZ(2),
              #tilings of the uncovered set R of AZ(2)).
         (C1,C2 are what the "leaves the box" / "overlap" counts probe.)

Panel B  Family SHIFT_ANNIHILATE:
         shift every domino by the rule; a shifted domino is ALIVE iff both its
         cells lie in AZ(n+1) and each of those cells is covered by exactly one
         shifted domino; occ = union of alive dominoes; R = AZ(n+1) \\ occ.
         Accept iff #tilings(R) == 2^(n+1) for EVERY tiling T of AZ(n)
         (staged: n=1, then n=2, then n=3), then check the C4 bijection.
         Rule space: 4^8 = 65536.

Panel C  Data-driven restriction analysis (no hypothesis, pure census):
         for n = 1 -> 2 and n = 2 -> 3, for every tiling T of AZ(n+1), record
             inner(T)    = dominoes of T contained in the inner diamond AZ(n)
             exposed(T)  = cells of AZ(n) not covered by inner(T)
             cross(T)    = dominoes of T meeting the outer shell L_{n+1}
         and print the census of |exposed|, |cross| and of the multiplicities of
         the grouping keys.
"""
import itertools
import sys
from collections import defaultdict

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


def prep_rows(tilings, cidx):
    rows = []
    for T in sorted(tilings, key=lambda s: sorted(sorted(tuple(d)) for d in s)):
        row = []
        for D in sorted(T, key=lambda s: sorted(tuple(s))):
            a, b = sorted(tuple(D))
            row.append((a, b, cidx[cls2(D)]))
        rows.append(row)
    return rows


def shifted(rule, row):
    out = []
    for (a, b, ci) in row:
        di, dj = DIRS[rule[ci]]
        out.append(((a[0] + di, a[1] + dj), (b[0] + di, b[1] + dj)))
    return out


# ---------------------------------------------------------------- Panel A
def panel_A(prep1, tgt2, rules):
    print("=" * 70)
    print("PANEL A: pure SHIFT at n=1 -- why no rule survived")
    print("  (rule space 65536; 2 tilings of AZ(1))")
    for ti, row in enumerate(prep1):
        dist = defaultdict(int)
        outside_dist = defaultdict(int)
        for rule in rules:
            sh = shifted(rule, row)
            out = sum(1 for (p, q) in sh for c in (p, q) if c not in tgt2)
            outside_dist[out] += 1
            if out:
                continue
            occ = set()
            for (p, q) in sh:
                occ.add(p)
                occ.add(q)
            R = frozenset(tgt2 - occ)
            dist[len(region_tilings(R))] += 1
        print("  tiling #%d : #cells-outside-distribution = %s"
              % (ti, dict(sorted(outside_dist.items()))))
        print("     among rules with all cells inside AZ(2): "
              "#tilings(R) distribution = %s" % (dict(sorted(dist.items()))))


# ---------------------------------------------------------------- Panel B
def panel_B(rules, prep, tcells, til, label='SHIFT_ANNIHILATE'):
    print("=" * 70)
    print("PANEL B: family %s" % label)
    surv = rules
    for n in (1, 2, 3):
        _MEMO.clear()
        nxt = []
        need = 2 ** (n + 1)
        tgt = tcells[n + 1]
        for rule in surv:
            ok = True
            for row in prep[n]:
                sh = shifted(rule, row)
                cnt = defaultdict(int)
                for (p, q) in sh:
                    cnt[p] += 1
                    cnt[q] += 1
                occ = set()
                for (p, q) in sh:
                    if p in tgt and q in tgt and cnt[p] == 1 and cnt[q] == 1:
                        occ.add(p)
                        occ.add(q)
                R = frozenset(tgt - occ)
                if len(region_tilings(R)) != need:
                    ok = False
                    break
            if ok:
                nxt.append(rule)
        print("  stage n=%d : survivors = %d" % (n, len(nxt)))
        surv = nxt
        if not surv:
            print("  family %s REFUTED at n=%d" % (label, n))
            return []
    # C4 bijection check for survivors
    for rule in surv[:10]:
        desc = {str(cls2(k)): DNAME[rule[i]] for i, k in enumerate(classes_global)}
        print("  survivor rule %s" % desc)
        for n in (1, 2, 3):
            _MEMO.clear()
            tgt = tcells[n + 1]
            next_set = set(til[n + 1])
            images = []
            badfill = 0
            for row in prep[n]:
                sh = shifted(rule, row)
                cnt = defaultdict(int)
                for (p, q) in sh:
                    cnt[p] += 1
                    cnt[q] += 1
                alive = [frozenset((p, q)) for (p, q) in sh
                         if p in tgt and q in tgt and cnt[p] == 1 and cnt[q] == 1]
                occ = set()
                for d in alive:
                    occ |= set(tuple(d))
                R = frozenset(tgt - occ)
                fills = region_tilings(R)
                if len(fills) != 2 ** (n + 1):
                    badfill += 1
                for f in fills:
                    images.append(frozenset(alive) | f)
            print("    n=%d images=%d distinct=%d A(n+1)=%d all_valid=%s badfill=%d"
                  % (n, len(images), len(set(images)), len(til[n + 1]),
                     all(im in next_set for im in images), badfill))
    return surv


# ---------------------------------------------------------------- Panel C
def panel_C(til):
    print("=" * 70)
    print("PANEL C: restriction census of AZ(n+1) onto the inner diamond AZ(n)")
    for n in (1, 2):
        inner = set(cells(n))
        shell = set(cells(n + 1)) - inner
        exp_dist = defaultdict(int)
        cross_dist = defaultdict(int)
        keys = defaultdict(int)
        shell_only_dist = defaultdict(int)
        for T in til[n + 1]:
            inner_doms = []
            exposed = set()
            cross = 0
            shell_only = 0
            for D in T:
                a, b = sorted(tuple(D))
                inA = a in inner
                inB = b in inner
                if inA and inB:
                    inner_doms.append(D)
                elif inA or inB:
                    cross += 1
                    exposed |= ({a, b} & inner)
                else:
                    shell_only += 1
            exp_dist[len(exposed)] += 1
            cross_dist[cross] += 1
            shell_only_dist[shell_only] += 1
            key = (frozenset(inner_doms), frozenset(exposed))
            keys[key] += 1
        print("  n=%d -> n+1=%d : A(n+1)=%d" % (n, n + 1, len(til[n + 1])))
        print("    |exposed| distribution : %s" % dict(sorted(exp_dist.items())))
        print("    #crossing distribution : %s" % dict(sorted(cross_dist.items())))
        print("    #shell-only distribution: %s" % dict(sorted(shell_only_dist.items())))
        mult = defaultdict(int)
        for k, v in keys.items():
            mult[v] += 1
        print("    multiplicity of grouping key (inner_doms, exposed): %s"
              % dict(sorted(mult.items())))
        print("    #distinct keys = %d" % len(keys))
        # how many keys have exposed = empty (i.e. inner diamond fully tiled inside)
        ne = sum(v for k, v in keys.items() if not k[1])
        print("    tilings whose inner diamond is tiled from inside: %d"
              % ne)


def main():
    sys.setrecursionlimit(100000)
    global classes_global
    til = {}
    for n in (1, 2, 3, 4):
        til[n] = enumerate_tilings(n)
        print("[count] n=%d A(n)=%d" % (n, len(til[n])))

    univ = {}
    for n in (1, 2, 3):
        for D in adj_dominoes(n):
            univ.setdefault(cls2(D), len(univ))
    classes_global = sorted(univ)
    cidx = {c: k for k, c in enumerate(classes_global)}
    print("[rule space] classes=%s |rules|=%d"
          % (classes_global, 4 ** len(classes_global)))

    prep = {n: prep_rows(til[n], cidx) for n in (1, 2, 3)}
    tcells = {k: set(cells(k)) for k in (2, 3, 4)}
    rules = list(itertools.product(range(4), repeat=len(classes_global)))

    panel_A(prep[1], tcells[2], rules)
    panel_B(rules, prep, tcells, til)
    panel_C(til)


if __name__ == "__main__":
    main()
