# -*- coding: utf-8 -*-
r"""
probe_eklp73: fix the sign-0 bug and solve the delta table as a CSP.

Diagnosis from probe_eklp66: the only 4 unfixable n=4 tilings all contain
the CENTRAL stuck block (centroid (0,0)) where "away from center" is
undefined; probe_eklp62 mapped sign(0) -> -1 arbitrarily.

Key space: key = (orient in {H,V}, sx in {-1,0,+1}, sy in {-1,0,+1})
  sx = sign(ci), sy = sign(cj) of the stuck block centroid -> 18 keys.
CSP: each key has an allowed set of deltas (4 diagonals); process tilings
of n=2..maxn; per tiling run pruned DFS over stuck-delta assignments
(other dominoes fixed at swap), accepting assignments whose images are
collision-free, inside AD(n+1), with unique 2x2-block hole cover;
narrow allowed sets by arc consistency.
Success: after all tilings, every key nonempty AND at least one full
consistent table exists; then verify global bijectivity.
"""
import sys
from itertools import product


def cells2(n):
    return [(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def all_tilings(n):
    cs = cells2(n)
    res = []

    def rec(rem, cur):
        if not rem:
            res.append(frozenset(cur))
            return
        a = min(rem)
        for di, dj in ((1, 0), (0, 1)):
            b = (a[0] + di, a[1] + dj)
            if b in rem:
                rec(rem - {a, b}, cur | {frozenset((a, b))})

    rec(frozenset(cs), frozenset())
    return res


def swap_mv(d, n):
    blk = wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def img_of(d, mv):
    return frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)


def exact_cover_2x2(holes):
    hs = set(holes)
    blocks = []
    for (i, j) in holes:
        if (i + 1, j) in hs and (i, j + 1) in hs and (i + 1, j + 1) in hs:
            blocks.append(frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))))
    sols = []

    def rec(rem, chosen):
        if not rem:
            sols.append(tuple(sorted(chosen, key=sorted)))
            return
        c = min(rem)
        for b in blocks:
            if c in b and b <= rem:
                rec(rem - b, chosen | {b})

    rec(frozenset(hs), set())
    return sols


def fillings(blocks):
    per = []
    for b in blocks:
        bs = sorted(b)
        (r, c) = bs[0]
        per.append([(frozenset(((r, c), (r, c + 1))), frozenset(((r + 1, c), (r + 1, c + 1)))),
                    (frozenset(((r, c), (r + 1, c))), frozenset(((r, c + 1), (r + 1, c + 1))))])
    out = [frozenset()]
    for o in per:
        out = [frozenset(list(s) + list(pair)) for s in out for pair in o]
    return out


def is_tiling(img, cs):
    occ = frozenset().union(*img) if img else frozenset()
    if len(occ) != 2 * len(img) or occ != cs:
        return False
    for d in img:
        (a, b) = sorted(d)
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            return False
    return True


DELTAS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
DEL_I = {d: idx for idx, d in enumerate(DELTAS)}


def stuck_info(t, n):
    """Return (doms, stuck list of (i, j, key))."""
    doms = sorted(t, key=sorted)
    imgs = [img_of(d, swap_mv(d, n)) for d in doms]
    stuck = []
    k = len(doms)
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                blk = doms[i] | doms[j]
                bs = sorted(blk)
                ci = (bs[0][0] + bs[3][0]) / 2.0
                cj = (bs[0][1] + bs[3][1]) / 2.0
                (p, q) = sorted(doms[i])
                orient = "H" if p[0] == q[0] else "V"
                key = (orient,
                       -1 if ci < 0 else (1 if ci > 0 else 0),
                       -1 if cj < 0 else (1 if cj > 0 else 0))
                stuck.append((i, j, key))
    return doms, imgs, stuck


def tiling_ok(doms, imgs, stuck, assign, n, Cn1):
    """Check images with stuck deltas = assign (list aligned with stuck)."""
    stuckset = set()
    for (i, j, key) in stuck:
        stuckset.add(i)
        stuckset.add(j)
    seen = set()
    for idx in range(len(doms)):
        if idx in stuckset:
            continue
        im = imgs[idx]
        if im & seen or not im <= Cn1:
            return None
        seen |= im
    for sidx, (i, j, key) in enumerate(stuck):
        dl = assign[sidx]
        for idx in (i, j):
            im = img_of(doms[idx], dl)
            if im & seen or not im <= Cn1:
                return None
            seen |= im
    if len(seen) != 2 * len(doms):
        return None
    holes = Cn1 - seen
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(covs) != 1:
        return None
    return covs[0]


def enumerate_assignments(doms, imgs, stuck, allowed, n, Cn1, cap):
    """Pruned DFS over stuck-delta assignments restricted by allowed sets.
    Return list of assignment tuples (up to cap), plus usage flags per key."""
    sols = []
    used = {key: set() for (_, _, key) in stuck}
    order = sorted(range(len(stuck)), key=lambda s: -len(used))

    def rec(sidx, seen, cur):
        if len(sols) >= cap:
            return
        if sidx == len(stuck):
            holes = Cn1 - seen
            covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(covs) == 1:
                sols.append(tuple(cur))
                for sidx2, (_, _, key) in enumerate(stuck):
                    used[key].add(cur[sidx2])
            return
        (i, j, key) = stuck[sidx]
        for dl in DELTAS:
            if dl not in allowed.get(key, frozenset()):
                continue
            newseen = seen
            ok = True
            for idx in (i, j):
                im = img_of(doms[idx], dl)
                if im & newseen or not im <= Cn1:
                    ok = False
                    break
                newseen = newseen | im
            if not ok:
                continue
            cur.append(dl)
            rec(sidx + 1, newseen, cur)
            cur.pop()
            if len(sols) >= cap:
                return

    # pre-place non-stuck images
    stuckset = set()
    for (i, j, key) in stuck:
        stuckset.add(i)
        stuckset.add(j)
    base = frozenset()
    for idx in range(len(doms)):
        if idx in stuckset:
            continue
        im = imgs[idx]
        if im & base or not im <= Cn1:
            return [], used
        base |= im
    rec(0, base, [])
    return sols, used


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    CAP = 4000
    allowed = {}
    for o in "HV":
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                allowed[(o, sx, sy)] = frozenset(DELTAS)
    for n in range(2, maxn + 1):
        T = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        stuck_hist = {}
        narrowed = {}
        bad_tilings = []
        for t in T:
            doms, imgs, stuck = stuck_info(t, n)
            stuck_hist[len(stuck)] = stuck_hist.get(len(stuck), 0) + 1
            sols, used = enumerate_assignments(doms, imgs, stuck, allowed, n, Cn1, CAP)
            if not sols:
                bad_tilings.append((t, stuck))
                continue
            for key, dl_used in used.items():
                old = allowed.get(key, frozenset(DELTAS))
                new = old & frozenset(dl_used) if dl_used else old
                if new != old:
                    narrowed[key] = (sorted(old), sorted(new))
                    allowed[key] = new
        print(u"=== n=%d: tilings=%d stuck_hist=%s bad=%d"
              % (n, len(T), sorted(stuck_hist.items()), len(bad_tilings)))
        for key in sorted(allowed):
            if len(allowed[key]) < 4:
                print(u"  %s allowed=%s" % (key, sorted(allowed[key])))
        for (t, stuck) in bad_tilings[:6]:
            print(u"  BAD tiling stuck keys: %s" % [(key) for (_, _, key) in stuck])
        empty = [k for k, v in allowed.items() if not v]
        if empty:
            print(u"  EMPTY keys: %s -> CSP infeasible" % empty)
            return
        if bad_tilings:
            print(u"  unresolved bad tilings remain")
            return
    # verify global bijectivity for one consistent table
    print(u"--- building a concrete table and verifying bijectivity")
    for n in range(2, maxn + 1):
        T = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        An1 = 2 ** ((n + 1) * (n + 2) // 2)
        all_imgs = []
        okall = True
        for t in T:
            doms, imgs, stuck = stuck_info(t, n)
            sols, _ = enumerate_assignments(doms, imgs, stuck, allowed, n, Cn1, 1)
            if not sols:
                okall = False
                break
            assign = sols[0]
            stuckset = set()
            final = list(imgs)
            for sidx, (i, j, key) in enumerate(stuck):
                stuckset.add(i)
                stuckset.add(j)
                final[i] = img_of(doms[i], assign[sidx])
                final[j] = img_of(doms[j], assign[sidx])
            moved = frozenset(final)
            occ = frozenset().union(*moved)
            holes = Cn1 - occ
            covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(covs) != 1:
                okall = False
                break
            for f in fillings(covs[0]):
                all_imgs.append(moved | f)
        if not okall:
            print(u"  n=%d: assignment failure" % n)
            return
        uniq = len(set(all_imgs))
        valid = all(is_tiling(im, Cn1) for im in all_imgs)
        print(u"  n=%d: fill=%d uniq=%d A=%d valid=%s bij=%s"
              % (n, len(all_imgs), uniq, An1, valid,
                 uniq == An1 and valid))
    print(u"--- surviving allowed sets:")
    for key in sorted(allowed):
        print(u"  %s -> %s" % (key, sorted(allowed[key])))


if __name__ == "__main__":
    main()
