# -*- coding: utf-8 -*-
"""
make_aztec_figs.py -- 生成 Aztec 钻石示意图，供 PPT 使用。

输出:
  plans/figs/aztec_shapes.png   n=1,2,3 三个钻石形状（含格子）
  plans/figs/aztec_tiling.png   n=2 的一种多米诺铺法示例
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

NAVY = "#142B4A"
ACCENT = "#1F7A8C"
ACCENT2 = "#C05A2E"
LIGHT = "#F2F5F8"
BORDER = "#C9D4DE"
WHITE = "#FFFFFF"


def aztec_cells(n):
    """返回 n 阶 Aztec 钻石的所有格子坐标 (i, j)。

    标准构造（Elkies-Kuperberg-Larsen-Propp 1996）：
    把每个格子看成中心在 (i+0.5, j+0.5) 的单位正方形。
    钻石 = 所有"中心落在菱形 |x| + |y| <= n 内"的格子。
    菱形边界穿过格子中心，于是边界呈阶梯状 —— 这正是"Aztec"的由来。

    这样恰好得到 2n(n+1) 个格子，黑白各半，可被多米诺铺满。
    n=1 -> 4 格, n=2 -> 12 格, n=3 -> 24 格, n=4 -> 40 格。
    """
    cells = []
    for i in range(-n - 1, n + 1):
        for j in range(-n - 1, n + 1):
            x = i + 0.5
            y = j + 0.5
            if abs(x) + abs(y) <= n:
                cells.append((i, j))
    return cells


def draw_shape(ax, n, title, show_layer=False):
    cells = aztec_cells(n)
    for (i, j) in cells:
        # 棋盘格配色，便于看清格子
        face = WHITE if (i + j) % 2 == 0 else LIGHT
        ax.add_patch(Rectangle((i, j), 1, 1, facecolor=face,
                               edgecolor=BORDER, linewidth=1.0))
    # 外轮廓加粗
    for (i, j) in cells:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in cells:
                x0, y0 = i, j
                if di == 1:
                    ax.plot([x0 + 1, x0 + 1], [y0, y0 + 1], color=NAVY, lw=2.2)
                elif di == -1:
                    ax.plot([x0, x0], [y0, y0 + 1], color=NAVY, lw=2.2)
                elif dj == 1:
                    ax.plot([x0, x0 + 1], [y0 + 1, y0 + 1], color=NAVY, lw=2.2)
                else:
                    ax.plot([x0, x0 + 1], [y0, y0], color=NAVY, lw=2.2)

    ax.set_xlim(-n - 0.6, n + 0.6)
    ax.set_ylim(-n - 0.6, n + 0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=13, color=NAVY, pad=8,
                 fontfamily="Microsoft YaHei")


def fig_shapes():
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 4.0))
    fig.patch.set_facecolor(WHITE)
    specs = [
        (1, "n = 1\n4 格 · 2 种铺法"),
        (2, "n = 2\n12 格 · 8 种铺法"),
        (3, "n = 3\n24 格 · 64 种铺法"),
    ]
    for ax, (n, t) in zip(axes, specs):
        draw_shape(ax, n, t)
    fig.tight_layout()
    p = os.path.join(OUT, "aztec_shapes.png")
    fig.savefig(p, dpi=200, facecolor=WHITE, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


def find_tiling(n):
    """用回溯法找一种多米诺铺法，返回 [(cell_a, cell_b), ...]。"""
    cells = set(aztec_cells(n))
    order = sorted(cells, key=lambda p: (p[1], p[0]))

    def solve(remaining, acc):
        if not remaining:
            return acc
        # 选最靠左下、且邻居最少的格子，减少分支
        best = None
        best_nbrs = None
        for c in remaining:
            nbrs = [(c[0] + di, c[1] + dj)
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if (c[0] + di, c[1] + dj) in remaining]
            if best_nbrs is None or len(nbrs) < len(best_nbrs):
                best, best_nbrs = c, nbrs
                if len(nbrs) <= 1:
                    break
        if not best_nbrs:
            return None
        for nb in best_nbrs:
            res = solve(remaining - {best, nb}, acc + [(best, nb)])
            if res is not None:
                return res
        return None

    return solve(cells, [])


def fig_tiling():
    """n=2 的一种铺法：程序搜索得到。"""
    n = 2
    cells = set(aztec_cells(n))
    dominoes = find_tiling(n)
    assert dominoes is not None, "未找到铺法"
    covered = []
    for a, b in dominoes:
        covered.extend([a, b])
    assert len(covered) == 12 and len(set(covered)) == 12, "铺法不合法"
    assert set(covered) == cells, "未覆盖全部格子"
    print("tiling:", dominoes)

    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    fig.patch.set_facecolor(WHITE)
    for (i, j) in cells:
        ax.add_patch(Rectangle((i, j), 1, 1, facecolor=WHITE,
                               edgecolor=BORDER, linewidth=0.8))
    colors = ["#1F7A8C", "#C05A2E", "#2E7D32", "#B8860B", "#5B4B8A", "#B02A2A"]
    for k, (a, b) in enumerate(dominoes):
        (i1, j1), (i2, j2) = a, b
        x = min(i1, i2)
        y = min(j1, j2)
        w = abs(i1 - i2) + 1
        h = abs(j1 - j2) + 1
        ax.add_patch(Rectangle((x + 0.06, y + 0.06), w - 0.12, h - 0.12,
                               facecolor=colors[k % len(colors)],
                               edgecolor=WHITE, linewidth=2.0, alpha=0.85))
    for (i, j) in cells:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in cells:
                x0, y0 = i, j
                if di == 1:
                    ax.plot([x0 + 1, x0 + 1], [y0, y0 + 1], color=NAVY, lw=2.4)
                elif di == -1:
                    ax.plot([x0, x0], [y0, y0 + 1], color=NAVY, lw=2.4)
                elif dj == 1:
                    ax.plot([x0, x0 + 1], [y0 + 1, y0 + 1], color=NAVY, lw=2.4)
                else:
                    ax.plot([x0, x0 + 1], [y0, y0], color=NAVY, lw=2.4)
    ax.set_xlim(-n - 0.5, n + 0.5)
    ax.set_ylim(-n - 0.5, n + 0.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("n = 2 的一种铺法（6 块骨牌）", fontsize=12, color=NAVY,
                 pad=8, fontfamily="Microsoft YaHei")
    fig.tight_layout()
    p = os.path.join(OUT, "aztec_tiling.png")
    fig.savefig(p, dpi=200, facecolor=WHITE, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


def _outline(ax, cells, lw=2.2):
    """给一组格子画外轮廓（只画与外部相邻的边）。"""
    for (i, j) in cells:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in cells:
                x0, y0 = i, j
                if di == 1:
                    ax.plot([x0 + 1, x0 + 1], [y0, y0 + 1], color=NAVY, lw=lw)
                elif di == -1:
                    ax.plot([x0, x0], [y0, y0 + 1], color=NAVY, lw=lw)
                elif dj == 1:
                    ax.plot([x0, x0 + 1], [y0 + 1, y0 + 1], color=NAVY, lw=lw)
                else:
                    ax.plot([x0, x0 + 1], [y0, y0], color=NAVY, lw=lw)


def _draw_cells(ax, cells, face=WHITE):
    for (i, j) in cells:
        ax.add_patch(Rectangle((i, j), 1, 1, facecolor=face,
                               edgecolor=BORDER, linewidth=0.9))


def _draw_domino(ax, a, b, color, alpha=0.85, shrink=0.07):
    (i1, j1), (i2, j2) = a, b
    x, y = min(i1, i2), min(j1, j2)
    w = abs(i1 - i2) + 1
    h = abs(j1 - j2) + 1
    ax.add_patch(Rectangle((x + shrink, y + shrink), w - 2 * shrink, h - 2 * shrink,
                           facecolor=color, edgecolor=WHITE, linewidth=1.8,
                           alpha=alpha))


def _frame(ax, n, title):
    ax.set_xlim(-n - 0.7, n + 0.7)
    ax.set_ylim(-n - 0.7, n + 0.7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=12.5, color=NAVY, pad=10,
                 fontfamily="Microsoft YaHei")


# n=2 钻石的 4 个 2x2 外圈方块（上 / 下 / 左 / 右）
N2_BLOCKS = [
    {(-1, 1), (0, 1), (-1, 2), (0, 2)},        # 上
    {(-1, -2), (0, -2), (-1, -1), (0, -1)},    # 下
    {(-2, 0), (-2, 1), (-1, 0), (-1, 1)},      # 左
    {(0, -1), (0, 0), (1, -1), (1, 0)},        # 右
]

# n=2 的中心 4 格（= n=1 的钻石，滑完之后停在这里）
N2_CORE = {(-1, 0), (0, 0), (-1, -1), (0, -1)}


def _block_rect(blk, pad=0.05):
    xs = [p[0] for p in blk]
    ys = [p[1] for p in blk]
    return (min(xs) - pad, min(ys) - pad,
            max(xs) - min(xs) + 1 + 2 * pad,
            max(ys) - min(ys) + 1 + 2 * pad)


def _fill_block(ax, blk, orient, color, alpha=0.9):
    """在一个 2x2 方块里按 orient('h' 横 / 'v' 竖) 放两块骨牌。"""
    xs = sorted({p[0] for p in blk})
    ys = sorted({p[1] for p in blk})
    if orient == "h":
        pairs = [((xs[0], ys[0]), (xs[1], ys[0])),
                 ((xs[0], ys[1]), (xs[1], ys[1]))]
    else:
        pairs = [((xs[0], ys[0]), (xs[0], ys[1])),
                 ((xs[1], ys[0]), (xs[1], ys[1]))]
    for a, b in pairs:
        _draw_domino(ax, a, b, color, alpha=alpha, shrink=0.09)


def fig_shuffling():
    """n=1 -> n=2 的洗牌图解，四栏：原铺法 / ① 删 / ② 滑 / ③ 补。

    第 1 栏：n=1 的 2 种铺法（横放、竖放），4 格全部朝外。
    第 2 栏：① 删 —— 朝外的骨牌全部打红叉删掉，钻石变空。
    第 3 栏：② 滑 —— 骨牌沿 ↗ 滑进 n=2 的中心 4 格（唯一做法）。
    第 4 栏：③ 补 —— 外圈 4 个 2x2 方块，每个 2 选 1，共 2^2 = 4 种。
    """
    n1, n2 = 1, 2
    c1 = set(aztec_cells(n1))
    c2 = set(aztec_cells(n2))

    tilings1 = [
        ([((-1, 0), (0, 0)), ((-1, -1), (0, -1))], "横放"),
        ([((-1, -1), (-1, 0)), ((0, -1), (0, 0))], "竖放"),
    ]

    fig, axes = plt.subplots(1, 4, figsize=(17.0, 4.9))
    fig.patch.set_facecolor(WHITE)

    # ---------- 第 1 栏：原铺法 ----------
    ax = axes[0]
    _draw_cells(ax, c1)
    for t_idx, (t, _) in enumerate(tilings1):
        for (a, b) in t:
            _draw_domino(ax, a, b, ACCENT if t_idx == 0 else ACCENT2, alpha=0.9)
    _outline(ax, c1)
    _frame(ax, n1, "起点：n=1 的 2 种铺法\n（横放 / 竖放，共 2 种）")
    ax.text(0.5, -0.16, "横放", transform=ax.transAxes, ha="center",
            fontsize=10, color=ACCENT, fontfamily="Microsoft YaHei")
    ax.text(0.5, -0.26, "竖放", transform=ax.transAxes, ha="center",
            fontsize=10, color=ACCENT2, fontfamily="Microsoft YaHei")

    # ---------- 第 2 栏：① 删 ----------
    ax = axes[1]
    _draw_cells(ax, c1, face="#F7F9FB")
    for t_idx, (t, _) in enumerate(tilings1):
        for (a, b) in t:
            _draw_domino(ax, a, b, ACCENT if t_idx == 0 else ACCENT2, alpha=0.30)
    # 4 格全部朝外 -> 全部打叉
    for (i, j) in c1:
        ax.plot([i + 0.5], [j + 0.5], marker="x", markersize=20,
                markeredgewidth=3.4, color="#B02A2A")
    _outline(ax, c1)
    _frame(ax, n1, "① 删\n朝外的骨牌全部删掉 → 空")

    # ---------- 第 3 栏：② 滑 ----------
    ax = axes[2]
    _draw_cells(ax, c2, face="#F7F9FB")
    _draw_cells(ax, N2_CORE, face=WHITE)
    # 从 n=1 的位置往 ↗ 滑到 n=2 的中心
    for (i, j) in c1:
        ax.annotate("", xy=(i + 0.5, j + 0.5), xytext=(i - 0.55, j - 0.55),
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT,
                                    lw=2.4, shrinkA=0, shrinkB=8))
    _outline(ax, c2)
    _frame(ax, n2, "② 滑\n剩下的骨牌沿 ↗ 滑进中心（唯一做法）")

    # ---------- 第 4 栏：③ 补 ----------
    ax = axes[3]
    _draw_cells(ax, c2, face="#F7F9FB")
    _draw_cells(ax, N2_CORE, face=WHITE)
    # 中心 4 格画成已铺好的样子（横放）
    _draw_domino(ax, (-1, 0), (0, 0), "#8FA3B5", alpha=0.9)
    _draw_domino(ax, (-1, -1), (0, -1), "#8FA3B5", alpha=0.9)
    # 外圈 4 个方块：上/下横放，左/右竖放（一种具体补法）
    for k, blk in enumerate(N2_BLOCKS):
        orient = "h" if k < 2 else "v"
        _fill_block(ax, blk, orient, ACCENT2 if k % 2 == 0 else "#2E7D32")
        x, y, w, h = _block_rect(blk, pad=0.02)
        ax.add_patch(Rectangle((x, y), w, h, facecolor="none",
                               edgecolor=NAVY, linewidth=1.6,
                               linestyle=(0, (3, 2))))
    _outline(ax, c2)
    _frame(ax, n2, "③ 补\n外圈 4 个 2×2 方块，每个 2 选 1\n→ 2^2 = 4 种补法")

    fig.suptitle("Aztec 钻石洗牌：n=1 → n=2（删 / 滑 / 补 三步）",
                 fontsize=15, color=NAVY, y=1.02,
                 fontfamily="Microsoft YaHei")
    fig.tight_layout()
    p = os.path.join(OUT, "aztec_shuffling.png")
    fig.savefig(p, dpi=200, facecolor=WHITE, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


if __name__ == "__main__":
    fig_shapes()
    fig_tiling()
    fig_shuffling()
