"""
derive_step2_structure.py

Step 2 of the mechanism-self-derivation protocol.
Raw comparison data between tilings of AZ(n) and AZ(n+1):
frame structure, exposed sets, and tests of candidate reduction rules.

Every number printed here comes from this script's own computation.

Panels
  H  frame structure AZ(k) \\ AZ(k-1): cell classes, frame graph components
  I  boundary cycle of AZ(n)
  J  tiling-level frame data: (#frame-dom, #crossing, #inner-dom), exposed sets
  K  'fill the holes' reduction -- fiber sizes (REFUTATION TEST)
  L  all tilings of AZ(2) with frame classification (hand-checkable)
  M  frame-gadget analysis: tip dominoes kept/invading, corner cells
"""

import json
import os
from collections import Counter


# ---------------------------------------------------------------- region ----

def cells(n):
    R = n + 1
    return sorted((i, j) for i in range(-R, R + 1) for j in range(-R, R + 1)
                  if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n)


def build(n):
    cs = cells(n)
    idx = {c: k for k, c in enumerate(cs)}
    nbr = [[] for _ in cs]
    for k, (i, j) in enumerate(cs):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c2 = (i + di, j + dj)
            if c2 in idx:
                nbr[k].append(idx[c2])
    return cs, idx, nbr


def enum(n):
    cs, idx, nbr = build(n)
    N = len(cs)
    cov = [False] * N
    res = []
    cur = []

    def dfs():
        k = -1
        for t in range(N):
            if not cov[t]:
                k = t
                break
        if k < 0:
            res.append(tuple(cur))
            return
        cov[k] = True
        for m in nbr[k]:
            if not cov[m]:
                cov[m] = True
                cur.append((min(k, m), max(k, m)))
                dfs()
                cur.pop()
                cov[m] = False
        cov[k] = False

    dfs()
    return cs, idx, nbr, res


def doms_of(cs, t):
    return [(cs[a], cs[b]) for a, b in t]


def boundary_cells(n):
    cs = set(cells(n))
    return [c for c in cs
            if any((c[0] + di, c[1] + dj) not in cs
                   for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))]


def boundary_cycle(n):
    bd = boundary_cells(n)
    bset = set(bd)
    adj = {c: [(c[0] + di, c[1] + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if (c[0] + di, c[1] + dj) in bset] for c in bd}
    degs = Counter(len(v) for v in adj.values())
    start = min(bd, key=lambda c: (c[1], c[0]))
    cyc = [start]
    prev = None
    cur = start
    while True:
        nxt = [x for x in adj[cur] if x != prev]
        cand = [x for x in nxt if x not in cyc]
        if not cand:
            break
        prev, cur = cur, cand[0]
        cyc.append(cur)
    return cyc, adj, degs


def frame_components(k):
    inner = set(cells(k - 1))
    outer = set(cells(k))
    fr = sorted(outer - inner)
    frset = set(fr)
    seen = set()
    comps = []
    for c in fr:
        if c in seen:
            continue
        stack = [c]
        seen.add(c)
        comp = []
        while stack:
            x = stack.pop()
            comp.append(x)
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                y = (x[0] + di, x[1] + dj)
                if y in frset and y not in seen:
                    seen.add(y)
                    stack.append(y)
        comps.append(sorted(comp))
    return fr, inner, outer, comps


# ---------------------------------------------------------------- panels ----

def panel_H():
    print("=" * 78)
    print("PANEL H: frame structure AZ(k) \\ AZ(k-1)")
    for k in range(1, 5):
        inner = set(cells(k - 1))
        outer = set(cells(k))
        fr = sorted(outer - inner)
        cls = Counter()
        for c in fr:
            ni = nr = 0
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c2 = (c[0] + di, c[1] + dj)
                if c2 in inner:
                    ni += 1
                elif c2 in outer:
                    nr += 1
            cls[(nr, ni)] += 1
        print(f"  k={k}: |frame|={len(fr)} (4k={4*k})  "
              f"classes(n_frame_nbr,n_inner_nbr)={dict(sorted(cls.items()))}")
        if k >= 2:
            bd = boundary_cells(k - 1)
            cnt = Counter()
            for b in bd:
                nf = sum(1 for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
                         if (b[0] + di, b[1] + dj) in outer
                         and (b[0] + di, b[1] + dj) not in inner)
                cnt[nf] += 1
            print(f"        |boundary AZ({k-1})|={len(bd)} (4(k-1)={4*(k-1)})  "
                  f"#frame-nbrs per boundary cell: {dict(sorted(cnt.items()))}")
        frset = set(fr)
        seen = set()
        comps = []
        for c in fr:
            if c in seen:
                continue
            stack = [c]
            seen.add(c)
            comp = []
            while stack:
                x = stack.pop()
                comp.append(x)
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    y = (x[0] + di, x[1] + dj)
                    if y in frset and y not in seen:
                        seen.add(y)
                        stack.append(y)
            comps.append(sorted(comp))
        sz = Counter(len(c) for c in comps)
        print(f"        frame graph: {len(comps)} components, sizes {dict(sorted(sz.items()))}")


def panel_I():
    print("=" * 78)
    print("PANEL I: boundary cycle of AZ(n)")
    for n in range(1, 5):
        cyc, adj, degs = boundary_cycle(n)
        print(f"  n={n}: |boundary|={len(cyc)} (4n={4*n})  "
              f"boundary-degrees={dict(sorted(degs.items()))}  cycle_len={len(cyc)}")
        if n <= 2:
            print(f"        cycle order: {cyc}")


def panel_J():
    print("=" * 78)
    print("PANEL J: tiling-level frame data")
    for k in range(1, 4):
        cs, idx, nbr, tl = enum(k)
        inner = set(cells(k - 1))
        fr = set(cs) - inner
        print(f"  --- k={k}: #tilings={len(tl)}  |inner|={len(inner)}  |frame|={len(fr)}")
        stats = Counter()
        exp_dist = Counter()
        match_dist = Counter()
        for t in tl:
            doms = doms_of(cs, t)
            fdom = [d for d in doms if d[0] in fr and d[1] in fr]
            cdom = [d for d in doms if (d[0] in fr) != (d[1] in fr)]
            idom = [d for d in doms if d[0] in inner and d[1] in inner]
            E = set()
            for d in cdom:
                E.add(d[0] if d[0] in inner else d[1])
            stats[(len(fdom), len(cdom), len(idom))] += 1
            exp_dist[len(E)] += 1
            El = sorted(E)
            adjE = {c: [x for x in ((c[0] + 1, c[1]), (c[0] - 1, c[1]),
                                    (c[0], c[1] + 1), (c[0], c[1] - 1)) if x in E]
                    for c in El}

            def cm(rem):
                if not rem:
                    return 1
                c = min(rem)
                tot = 0
                for x in adjE[c]:
                    if x in rem:
                        tot += cm(rem - {c, x})
                return tot

            match_dist[cm(E)] += 1
        print(f"      (#frame-dom, #crossing, #inner-dom) -> count:")
        for key in sorted(stats):
            print(f"          {key}: {stats[key]}")
        print(f"      |exposed| distribution: {dict(sorted(exp_dist.items()))}")
        print(f"      #matchings of exposed set: {dict(sorted(match_dist.items()))}")


def panel_K():
    print("=" * 78)
    print("PANEL K: 'fill the holes' reduction -- fiber sizes (REFUTATION TEST)")
    for k in range(1, 4):
        cs, idx, nbr, tl = enum(k)
        inner = set(cells(k - 1))
        fr = set(cs) - inner
        _, _, _, tl_in = enum(k - 1)

        def tkey(doms):
            return tuple(sorted(tuple(sorted(d)) for d in doms))

        fibers = Counter()
        total_mult = 0
        for t in tl:
            doms = doms_of(cs, t)
            cdom = [d for d in doms if (d[0] in fr) != (d[1] in fr)]
            idom = [d for d in doms if d[0] in inner and d[1] in inner]
            E = set()
            for d in cdom:
                E.add(d[0] if d[0] in inner else d[1])
            El = sorted(E)
            adjE = {c: [x for x in ((c[0] + 1, c[1]), (c[0] - 1, c[1]),
                                    (c[0], c[1] + 1), (c[0], c[1] - 1)) if x in E]
                    for c in El}

            def matchings(rem):
                if not rem:
                    yield []
                    return
                c = min(rem)
                for x in adjE[c]:
                    if x in rem:
                        for rest in matchings(rem - {c, x}):
                            yield [(c, x)] + rest

            for M in matchings(E):
                fibers[tkey(idom + M)] += 1
                total_mult += 1
        print(f"  k={k}: #tilings AZ({k})={len(tl)}  #distinct reduced tilings={len(fibers)}  "
              f"#tilings AZ({k-1})={len(tl_in)}")
        print(f"      fiber size distribution: {dict(sorted(Counter(fibers.values()).items()))}")
        print(f"      total (with multiplicity) = {total_mult}   "
              f"A({k})*2^k = {len(tl)*2**k}   target 2^k = {2**k}")


def panel_L():
    print("=" * 78)
    print("PANEL L: all tilings of AZ(2) with frame classification")
    cs, idx, nbr, tl = enum(2)
    inner = set(cells(1))
    fr = set(cs) - inner
    for n_, t in enumerate(tl):
        doms = doms_of(cs, t)
        fdom = [d for d in doms if d[0] in fr and d[1] in fr]
        cdom = [d for d in doms if (d[0] in fr) != (d[1] in fr)]
        idom = [d for d in doms if d[0] in inner and d[1] in inner]
        print(f"  T{n_}: frame-dom={sorted(fdom)}")
        print(f"        crossing={sorted(cdom)}")
        print(f"        inner-dom={sorted(idom)}")


def panel_M():
    print("=" * 78)
    print("PANEL M: frame-gadget analysis (tip dominoes kept/invading, corner cells)")
    for k in (2, 3):
        cs, idx, nbr, tl = enum(k)
        fr, inner, outer, comps = frame_components(k)
        tips = [c for c in comps if len(c) == 2]
        corners = [c for c in comps if len(c) == 1]
        print(f"  --- k={k}: {len(tips)} tip-dominoes, {len(corners)} corner cells")
        pat = Counter()
        corner_pat = Counter()
        for t in tl:
            doms = set(tuple(sorted(d)) for d in doms_of(cs, t))
            tipstate = []
            for tp in tips:
                d = tuple(sorted(tp))
                if d in doms:
                    tipstate.append('K')
                else:
                    both = True
                    for c in tp:
                        ok = False
                        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            x = (c[0] + di, c[1] + dj)
                            if x in inner and tuple(sorted((c, x))) in doms:
                                ok = True
                        if not ok:
                            both = False
                    tipstate.append('I' if both else '?')
            pat[tuple(tipstate)] += 1
            cstate = []
            for cp in corners:
                c = cp[0]
                which = None
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x = (c[0] + di, c[1] + dj)
                    if x in inner and tuple(sorted((c, x))) in doms:
                        which = (di, dj)
                cstate.append(which)
            corner_pat[tuple(cstate)] += 1
        print(f"      tip-domino state patterns (K=kept, I=invading):")
        for key in sorted(pat):
            print(f"          {key}: {pat[key]}")
        print(f"      corner-cell match directions: {len(corner_pat)} distinct patterns")
        for key in sorted(corner_pat, key=str):
            print(f"          {key}: {corner_pat[key]}")


def main():
    panel_H()
    panel_I()
    panel_J()
    panel_K()
    panel_L()
    panel_M()
    print("=" * 78)
    print("DONE")


if __name__ == "__main__":
    main()
