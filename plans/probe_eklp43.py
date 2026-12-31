# -*- coding: utf-8 -*-
r"""
probe_eklp43: 扩展规则搜索 — mv = rot^k(arrow), k 依赖局部数据.

黑格 = (i+j+n+phase) 偶. arrow = 黑->白 单位向量.
规则族:
  A) k = k(black_i mod 2, black_j mod 2)   — 4^4 = 256 条 x 2 相位
  B) k = k(orient, arrow)                  — H:2 箭头, V:2 箭头, 各 4 选 -> 4^4=256 x 2
  C) k = k(orient, black 坐标 parity): H 用 black_i mod 2, V 用 black_j mod 2
     H: (arrow 2 x ipar 2)=4 类, V: 4 类, 各 4 选 k -> 4^8 = 65536 x 2 相位
分阶段过滤: n=1 局部合法 -> n=2 局部合法 -> n=3 全过(局部+孔洞+双射) -> n=4 全过.
"""
import itertools


def cells2(n):
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return out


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


def exact_cover_2x2(holes):
    hs = set(holes)
    blocks = []
    for (i, j) in holes:
        if (i + 1, j) in hs and (i, j + 1) in hs and (i + 1, j + 1) in hs:
            blocks.append(frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))))
    sols = []

    def rec(rem, chosen):
        if not rem:
            sols.append(frozenset(chosen))
            return
        c = min(rem)
        for b in blocks:
            if c in b and b <= rem:
                rec(rem - b, chosen | {b})

    rec(frozenset(holes), frozenset())
    return sols


def move_domino(d, mv):
    return frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))


ROT = {(1, 0): (0, 1), (0, 1): (-1, 0), (-1, 0): (0, -1), (0, -1): (1, 0)}


def domino_info(d, n, phase):
    a, b = sorted(d)
    if (a[0] + a[1] + n + phase) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    arrow = (wht[0] - blk[0], wht[1] - blk[1])
    orient = 0 if a[1] == b[1] else 1  # 0=H 1=V
    return blk, wht, arrow, orient


def make_rule(kind, table, phase):
    """kind A/B/C; table: dict key->k."""
    def mv_of(d, n):
        blk, wht, arrow, orient = domino_info(d, n, phase)
        if kind == "A":
            key = (blk[0] % 2, blk[1] % 2)
        elif kind == "B":
            key = (orient, arrow)
        else:
            key = (orient, (blk[0] if orient == 0 else blk[1]) % 2, arrow)
        k = table[key]
        v = arrow
        for _ in range(k):
            v = ROT[v]
        return v
    return mv_of


def local_check(t, n, Cn1, mv_of):
    moved = [move_domino(d, mv_of(d, n)) for d in t]
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
        return None
    return moved


def full_check(t, n, Cn1, mv_of):
    moved = local_check(t, n, Cn1, mv_of)
    if moved is None:
        return None
    holes = Cn1 - set(cell for d in moved for cell in d)
    sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(sols) != 1:
        return None
    blocks = sols[0]
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        outs.append(frozenset(moved) | frozenset(itertools.chain(*combo)))
    return outs


def eval_rule(mv_of, nmax=4, need_bij=True):
    """返回 True/False; 分阶段."""
    cache = {}
    Tn1 = None
    for n in range(1, nmax + 1):
        Cn1 = set(cells2(n + 1))
        if n + 1 not in cache:
            cache[n + 1] = set(all_tilings(n + 1))
        Tn1 = cache[n + 1]
        Tn = cache.get(n)
        if Tn is None:
            cache[n] = set(all_tilings(n))
            Tn = cache[n]
        all_imgs = []
        for t in Tn:
            outs = full_check(t, n, Cn1, mv_of)
            if outs is None:
                return False
            all_imgs.extend(outs)
        if need_bij or n == nmax:
            if len(all_imgs) != len(Tn1) or set(all_imgs) != Tn1:
                return False
    return True


def enumerate_rules(kind):
    if kind == "A":
        keys = [(i, j) for i in (0, 1) for j in (0, 1)]
    elif kind == "B":
        keys = [(o, a) for o in (0, 1) for a in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    else:
        keys = [(0, ip, a) for ip in (0, 1) for a in ((1, 0), (-1, 0))] + \
               [(1, jp, a) for jp in (0, 1) for a in ((0, 1), (0, -1))]
    for combo in itertools.product(range(4), repeat=len(keys)):
        yield dict(zip(keys, combo))


def main():
    survivors = []
    for phase in (0, 1):
        for kind in ("A", "B"):
            cnt = 0
            for table in enumerate_rules(kind):
                cnt += 1
                mv_of = make_rule(kind, table, phase)
                # 阶段1: n=1,2 局部+孔洞 (不需要双射, 快速)
                ok = True
                for n in (1, 2):
                    Cn1 = set(cells2(n + 1))
                    Tn = all_tilings(n)
                    for t in Tn:
                        if full_check(t, n, Cn1, mv_of) is None:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                # 阶段2: n=1..3 全检
                if not eval_rule(mv_of, nmax=3, need_bij=True):
                    continue
                # 阶段3: n=4 全检
                if not eval_rule(mv_of, nmax=4, need_bij=True):
                    continue
                survivors.append((phase, kind, table))
                print(u"PASS: phase=%d kind=%s table=%s" % (phase, kind, table))
            print(u"phase=%d kind=%s 枚举 %d 条完成" % (phase, kind, cnt))
    print()
    print(u"=== 通过 n=1..4 的规则总数: %d ===" % len(survivors))
    for s in survivors:
        print(s)


if __name__ == "__main__":
    main()
