# -*- coding: utf-8 -*-
"""
probe_eklp27: 从 eklp26_forced.txt (n=3 强制动作表) 拟合方向规则 g(白格).

检验的候选规则 (方向均为平移, 保持 domino 朝向):
  A) g 按 (i mod 2, j mod 2) 4 类? 白格 i+j 奇 -> 只有 2 类, 但可能
     与 domino 朝向 (水平/垂直) 组合出 4 类;
  B) g 按 ((i//2) mod 2, (j//2) mod 2) 4 类;
  C) g 按 (i+j) mod 4 (白格只有 1,3 两类) + 朝向;
  D) g 按 (i-j) mod 4 + 朝向;
  E) 直接枚举: 每个白格位置在数据中是否始终对应同一方向 (逐位置一致性),
     并输出 白格->方向 的完整映射表, 人工找 mod 模式.

同时检验对角动作与 "卡死对" 的关系: 对角动作的 domino 是否总属于某对
平行相邻 domino (共享边或形成 2x2 的两格).
"""
import sys
from collections import defaultdict


def parse_forced(path):
    tilings = {}
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("TILING"):
                cur = int(line.split()[1])
                tilings[cur] = []
            elif line.startswith("("):
                dom_part, mv_part = line.split("->")
                dom = tuple(int(x) for x in dom_part.strip("() ").replace("),(", ") (").replace("(", "").replace(")", "").split())
                dom = (dom[0], dom[1]), (dom[2], dom[3])
                mv = tuple(int(x) for x in mv_part.strip("() ").split(","))
                tilings[cur].append((frozenset(dom), mv))
    return tilings


def white_cell(d):
    a, b = sorted(d)
    return a if (a[0] + a[1]) % 2 == 1 else b


def black_cell(d):
    a, b = sorted(d)
    return b if (a[0] + a[1]) % 2 == 1 else a


def main():
    tilings = parse_forced("eklp26_forced.txt")
    print(u"读取铺法数:", len(tilings))
    total = sum(len(v) for v in tilings.values())
    print(u"强制样本总数:", total)
    # 位置一致性: 同一 (domino 位置) 是否方向唯一
    per_dom = defaultdict(set)
    per_white = defaultdict(set)
    per_white_orient = defaultdict(set)
    diag_samples = []
    for ti, lst in tilings.items():
        for d, mv in lst:
            per_dom[tuple(sorted(d))].add(mv)
            w = white_cell(d)
            per_white[w].add(mv)
            orient = "H" if d.__iter__().__next__()[1] == sorted(d)[0][1] and sorted(d)[0][1] == sorted(d)[1][1] else "V"
            a, b = sorted(d)
            orient = "H" if a[1] == b[1] else "V"
            per_white_orient[(w, orient)].add(mv)
            if mv[0] != 0 and mv[1] != 0:
                diag_samples.append((ti, tuple(sorted(d)), mv))
    bad_dom = {k: v for k, v in per_dom.items() if len(v) > 1}
    bad_white = {k: v for k, v in per_white.items() if len(v) > 1}
    bad_wo = {k: v for k, v in per_white_orient.items() if len(v) > 1}
    print(u"同一 domino 位置多方向数:", len(bad_dom))
    print(u"同一白格多方向数:", len(bad_white))
    print(u"同一(白格,朝向)多方向数:", len(bad_wo))
    for k, v in list(bad_white.items())[:10]:
        print(u"  白格 %s -> %s" % (k, sorted(v)))
    for k, v in list(bad_wo.items())[:10]:
        print(u"  (白格 %s, %s) -> %s" % (k[0], k[1], sorted(v)))
    print(u"对角动作样本数:", len(diag_samples))
    for ti, d, mv in diag_samples[:15]:
        print(u"  铺法#%d %s -> %s (白格 %s)" % (ti, d, mv, white_cell(frozenset(d))))
    # 输出白格->方向映射 (若一致)
    if not bad_white:
        print(u"白格 -> 方向 完整映射:")
        for w in sorted(per_white):
            print(u"  %s -> %s" % (w, sorted(per_white[w])[0]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
