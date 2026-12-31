"""
derive_step1_enumerate.py   (REPAIRED v3)

Step 1 of the mechanism-self-derivation protocol (skill: mechanism-self-derivation).

Region (verified against the aztec-diamond-domain skill):
    AZ(n) = { (i,j) in Z^2 : |2i+1| + |2j+1| <= 2n }
i.e. the unit cells whose centres (i+1/2, j+1/2) satisfy |x| + |y| <= n.

REPAIR NOTES
  v2 crashed in panel_F with  AssertionError: full blocks overlap!
     The assertion encoded "two fully-tiled 2x2 blocks inside one tiling are
     always cell-disjoint".  That hypothesis is FALSE.  Mechanism: a 2x2 block
     B1 = {(i,j),(i+1,j),(i,j+1),(i+1,j+1)} and its right neighbour
     B2 = {(i+1,j),(i+2,j),(i+1,j+1),(i+2,j+1)} share the two cells
     (i+1,j),(i+1,j+1).  If a tiling contains the vertical domino
     {(i+1,j),(i+1,j+1)} together with {(i,j),(i,j+1)} and {(i+2,j),(i+2,j+1)},
     then BOTH B1 and B2 are fully tiled and they overlap.  panel_F now
     *measures* the overlap instead of asserting it.
  v3 fixes two defects:
     (a) panel_E had a parenthesis mismatch:
             print(f"        forced: {sorted(to_coords(cs, tuple(common))}")
         -> missing closing paren.  Fixed.
     (b) panel_F printed the  sum_T 2^f(T)  vs  A(n+1)  test only inside
         `if witness is not None`, so the test was silently skipped whenever no
         overlapping witness existed.  The test is now always printed.

Panels
  A  region facts: cell count, row widths, colour balance
  B  tiling counts A(n) for n = 1..5 vs 2^(n(n+1)/2)
  C  exhaustive search for a decomposition of AZ(n) into disjoint 2x2 blocks
  D  ring structure of R_{n+1} = AZ(n+1) \\ AZ(n)
  E  forced dominoes (present in every tiling)
  F  full-2x2-block statistics per tiling (overlap measured, not asserted)
  G  full tiling lists for n = 1,2,3 written to JSON

Every number printed here comes from this script's own computation.
"""

import json
import os


# ---------------------------------------------------------------- region ----

def cells(n):
    R = n + 1
    out = []
    for i in range(-R, R + 1):
        for j in range(-R, R + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return sorted(out)


def build(n):
    cs = cells(n)
    idx = {c: k for k, c in enumerate(cs)}
    N = len(cs)
    nbr = [[] for _ in range(N)]
    for k, (i, j) in enumerate(cs):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c2 = (i + di, j + dj)
            if c2 in idx:
                nbr[k].append(idx[c2])
    return cs, idx, nbr


def enum_tilings(n):
    """All domino tilings of AZ(n) as tuples of (min_idx, max_idx) pairs."""
    cs, idx, nbr = build(n)
    N = len(cs)
    covered = [False] * N
    res = []
    cur = []

    def dfs():
        k = -1
        for t in range(N):
            if not covered[t]:
                k = t
                break
        if k < 0:
            res.append(tuple(cur))
            return
        covered[k] = True
        for m in nbr[k]:
            if not covered[m]:
                covered[m] = True
                cur.append((min(k, m), max(k, m)))
                dfs()
                cur.pop()
                covered[m] = False
        covered[k] = False

    dfs()
    return cs, res


def to_coords(cs, t):
    return tuple(sorted(tuple(sorted((cs[a], cs[b]))) for a, b in t))


def picture(n, doms):
    """ASCII picture; each cell is 2 chars wide, labelled by its domino."""
    cs = set(cells(n))
    if not cs:
        return ""
    imin = min(i for i, j in cs)
    imax = max(i for i, j in cs)
    jmin = min(j for i, j in cs)
    jmax = max(j for i, j in cs)
    lab = {}
    for k, d in enumerate(sorted(doms, key=lambda d: sorted(d))):
        ch = chr(ord('a') + k % 26)
        for c in d:
            lab[c] = ch
    lines = []
    for j in range(jmax, jmin - 1, -1):
        line = ""
        for i in range(imin, imax + 1):
            line += (lab[(i, j)] * 2) if (i, j) in cs else ".."
        lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- panels ----

def panel_A():
    print("=" * 78)
    print("PANEL A: region facts")
    for n in range(1, 6):
        cs = cells(n)
        rows = {}
        for (i, j) in cs:
            rows.setdefault(j, []).append(i)
        ws = [len(rows[j]) for j in sorted(rows)]
        w = sum(1 for (i, j) in cs if (i + j) % 2 == 0)
        b = len(cs) - w
        print(f"  n={n}: |AZ(n)|={len(cs):3d}  2n(n+1)={2*n*(n+1):3d}  "
              f"match={len(cs)==2*n*(n+1)}")
        print(f"        rows j={min(rows)}..{max(rows)}  widths={ws}")
        print(f"        white(i+j even)={w}  black={b}  equal={w==b}")


def panel_B():
    print("=" * 78)
    print("PANEL B: tiling counts (independent DFS enumeration)")
    counts = {}
    for n in range(1, 6):
        cs, tl = enum_tilings(n)
        counts[n] = len(tl)
        target = 2 ** (n * (n + 1) // 2)
        print(f"  n={n}: A(n)={len(tl):8d}   2^(n(n+1)/2)={target:8d}   "
              f"match={len(tl)==target}")
    print(f"  ratios A(n+1)/A(n): "
          f"{[counts[n+1]//counts[n] for n in range(1,5)]}   "
          f"2^(n+1) for n=1..4: {[2**(n+1) for n in range(1,5)]}")
    return counts


def blocks_2x2(n):
    cs = set(cells(n))
    bl = []
    for (i, j) in sorted(cs):
        b = ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))
        if all(c in cs for c in b):
            bl.append(b)
    return bl


def panel_C():
    print("=" * 78)
    print("PANEL C: does AZ(n) decompose into disjoint 2x2 blocks? (exhaustive)")
    for n in range(1, 5):
        cs = set(cells(n))
        bl = blocks_2x2(n)
        sols = []

        def dfs(covered, chosen):
            if len(covered) == len(cs):
                sols.append(tuple(chosen))
                return
            rem = sorted(cs - covered)
            c = rem[0]
            for b in bl:
                if c in b and all(x not in covered for x in b):
                    dfs(covered | set(b), chosen + [b])

        dfs(set(), [])
        print(f"  n={n}: |AZ(n)|={len(cs)}  #2x2 blocks fully inside={len(bl)}  "
              f"#decompositions into disjoint 2x2 blocks={len(sols)}")


def panel_D():
    print("=" * 78)
    print("PANEL D: ring structure R_{n+1} = AZ(n+1) \\ AZ(n)")
    for n in range(1, 5):
        inner = set(cells(n))
        outer = set(cells(n + 1))
        ring = sorted(outer - inner)
        cls = {}
        for (i, j) in ring:
            ni = 0
            nr = 0
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c2 = (i + di, j + dj)
                if c2 in inner:
                    ni += 1
                elif c2 in outer:
                    nr += 1
            cls.setdefault((ni, nr), []).append((i, j))
        print(f"  n={n} -> n+1={n+1}: |R|={len(ring)}  (4(n+1)={4*(n+1)})")
        for key in sorted(cls):
            print(f"        (#inner nbrs, #ring nbrs)={key}: {len(cls[key])} cells")


def panel_E():
    print("=" * 78)
    print("PANEL E: forced dominoes (appear in EVERY tiling)")
    for n in range(1, 5):
        cs, tl = enum_tilings(n)
        common = set(tl[0])
        for t in tl[1:]:
            common &= set(t)
        print(f"  n={n}: #tilings={len(tl)}  #forced dominoes={len(common)}")
        if common:
            print(f"        forced: {sorted(to_coords(cs, tuple(common)))}")


def panel_F():
    print("=" * 78)
    print("PANEL F: full 2x2 blocks inside a tiling -- OVERLAP MEASURED, NOT ASSERTED")
    for n in range(1, 5):
        cs, tl = enum_tilings(n)
        idx = {c: k for k, c in enumerate(cs)}
        bl = [[idx[c] for c in b] for b in blocks_2x2(n)]
        dist = {}
        total = 0
        n_overlap = 0
        witness = None
        for t in tl:
            full = []
            for b in bl:
                bs = set(b)
                inside = [d for d in t if d[0] in bs and d[1] in bs]
                if len(inside) == 2:
                    full.append(tuple(b))
            allcells = [c for b in full for c in b]
            if len(allcells) != len(set(allcells)):
                n_overlap += 1
                if witness is None:
                    witness = (t, full)
            f = len(full)
            dist[f] = dist.get(f, 0) + 1
            total += 2 ** f
        print(f"  n={n}: #tilings={len(tl)}  f-distribution={dict(sorted(dist.items()))}")
        print(f"        #tilings with OVERLAPPING full blocks = {n_overlap}")
        if witness is not None:
            t, full = witness
            print(f"        witness tiling: {to_coords(cs, t)}")
            print(f"        its full blocks (indices): {full}")
            print(f"        -> the hypothesis 'full blocks are disjoint' is FALSE")
        print(f"        sum_T 2^f(T) = {total}   A(n+1) = {2**((n+1)*(n+2)//2)}   "
              f"match={total == 2**((n+1)*(n+2)//2)}")


def panel_G():
    print("=" * 78)
    print("PANEL G: full tiling lists for n=1,2,3 written to JSON")
    out = {}
    for n in range(1, 4):
        cs, tl = enum_tilings(n)
        lst = [to_coords(cs, t) for t in tl]
        out[n] = lst
        print(f"  n={n}: {len(lst)} tilings")
        if n <= 2:
            for k, t in enumerate(lst):
                print(f"     T{k}: {t}")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "derive_tilings_n123.json")
    with open(path, "w") as fh:
        json.dump({str(k): [[list(c) for c in d] for d in v] for k, v in out.items()}, fh)
    print(f"  written: {path}")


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
