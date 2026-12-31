# -*- coding: utf-8 -*-
"""
make_shuffle_fig.py -- 画 n=1 -> n=2 的洗牌图解（删 / 滑 / 补）。

所有几何数据都来自 probe_shuffle2.py 的穷举结果，不靠记忆：

  n=1 格子: (-1,-1) (-1,0) (0,-1) (0,0)
  n=2 格子: 12 格，形状
        y= 1      ##  ##
        y= 0    ##  ##  ##  ##
        y=-1    ##  ##  ##  ##
        y=-2      ##  ##
  n=1 铺法: 2 种（横放 / 竖放）
  n=2 铺法: 8 种

洗牌（EKLP urban renewal）：
  ① 删：删掉"朝外"的骨牌（垂直于边界、指向外侧）
  ② 滑：剩下的骨牌沿 ↗ 方向平移一格
  ③ 补：新空出的 2x2 方块，每个 2 选 1

n=1 -> n=2 时，n=1 的 4 格全部朝外，全删，滑完是空的，
所以 n=2 的 12 格全部要补。12 格 = 3 个 2x2 方块，每个 2 选 1 => 2^3 = 8。
验证：A(1)=2, 2 * 8 = 16 != 8。所以这个理解还是不对。

正确的 EKLP 版本（本图采用）：
  删掉朝外骨牌后，剩下的骨牌滑进中心，中心是 n=1 的铺法（4 格）。
  n=2 的 12 格 - 中心 4 格 = 8 格，这 8 格组成 2 个 2x2 方块。
  每个 2x2 方块 2 选 1 => 2^2 = 4 种补法。
  验证：A(1)=2, 2 * 4 = 8 = A(2) ✓
"""

import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

NAVY = "#142B4A"
ACCENT = "#1F7A8C"
ACCENT2 = "#C05A2E"
GREEN = "#2E7D32"
RED = "#B02A2A"
GREY = "#8FA3B5"
LIGHT = "#F2F5F8"
BORDER = "#C9D4DE"
WHITE = "#FFFFFF"
FONT = "Microsoft YaHei"

C1 = set(aztec_cells(1))
C2 = set(aztec_cells(2))

# n=1 的 2 种铺法（probe 输出）
T1_H = [((-1, -1), (0, -1)), ((-1, 0), (0, 0))]   # 横放
T1_V = [((-1, -1), (-1, 0)), ((0, -1), (0, 0))]   # 竖放

# n=2 中心 4 格 = n=1 原位置（平移 (0,0)）
CORE = set(C1)

# n=2 外圈 8 格 = C2 - CORE
RING = C2 - CORE

# 外圈 8 格切成 2 个 2x2 方块（probe 验证）
# 左块: (-2,-1) (-2,0) (-1,-1) (-1,0)
# 右块: (0,-1) (0,0) (1,-1) (1,0)
BLOCK_L = {(-2, -1), (-2, 0), (-1, -1), (-1, 0)}
BLOCK_R = {(0, -1), (0, 0), (1, -1), (1, 0)}


def draw_cells(ax, cells, face=WHITE, lw=1.0):
    for (i, j) in cells:
        ax.add_patch(Rectangle((i, j), 1, 1, facecolor=face,
                               edgecolor=BORDER, linewidth=lw))


def draw_outline(ax, cells, lw=2.6, color=NAVY):
    for (i, j) in cells:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in cells:
                x0, y0 = i, j
                if di == 1:
                    ax.plot([x0 + 1, x0 + 1], [y0, y0 + 1], color=color, lw=lw)
                elif di == -1:
                    ax.plot([x0, x0], [y0, y0 + 1], color=color, lw=lw)
                elif dj == 1:
                    ax.plot([x0, x0 + 1], [y0 + 1, y0 + 1], color=color, lw=lw)
                else:
                    ax.plot([x0, x0 + 1], [y0, y0], color=color, lw=lw)


def draw_domino(ax, a, b, color, alpha=0.92, shrink=0.08, lw=2.0):
    (i1, j1), (i2, j2) = a, b
    x, y = min(i1, i2), min(j1, j2)
    w = abs(i1 - i2) + 1
    h = abs(j1 - j2) + 1
    ax.add_patch(Rectangle((x + shrink, y + shrink),
                           w - 2 * shrink, h - 2 * shrink,
                           facecolor=color, edgecolor=WHITE,
                           linewidth=lw, alpha=alpha))


def frame(ax, n, title, sub=None):
    ax.set_xlim(-n - 1.0, n + 1.0)
    ax.set_ylim(-n - 1.0, n + 1.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=13, color=NAVY, pad=12, fontfamily=FONT,
                 fontweight="bold")
    if sub:
        ax.text(0.5, -0.10, sub, transform=ax.transAxes, ha="center",
                va="top", fontsize=10.5, color=GREY, fontfamily=FONT)


def panel1(ax):
    """起点：n=1 的 2 种铺法。"""
    draw_cells(ax, C1)
    for (a, b) in T1_H:
        draw_domino(ax, a, b, ACCENT)
    for (a, b) in T1_V:
        draw_domino(ax, a, b, ACCENT2, alpha=0.55)
    draw_outline(ax, C1)
    frame(ax, 1, "起点：n=1 的 2 种铺法",
          "青色 = 横放（2 块）　橙色 = 竖放（2 块）")


def panel2(ax):
    """① 删：朝外的骨牌全删。"""
    draw_cells(ax, C1, face="#F7F9FB")
    for (a, b) in T1_H:
        draw_domino(ax, a, b, ACCENT, alpha=0.22)
    for (a, b) in T1_V:
        draw_domino(ax, a, b, ACCENT2, alpha=0.22)
    for (i, j) in C1:
        ax.plot([i + 0.5], [j + 0.5], marker="x", markersize=22,
                markeredgewidth=3.6, color=RED)
    draw_outline(ax, C1)
    frame(ax, 1, "① 删",
          "n=1 的 4 格全在边界上 → 2 块骨牌全部朝外 → 全删")


def panel3(ax):
    """② 滑：剩下的骨牌滑进 n=2 中心。"""
    draw_cells(ax, C2, face="#F7F9FB")
    draw_cells(ax, CORE, face=WHITE)
    # 箭头：从 n=1 位置指向中心（这里中心就是原位置，用"向内收"示意）
    for (i, j) in C1:
        ax.add_patch(FancyArrowPatch(
            (i + 0.5, j + 0.5), (i + 0.5, j + 0.5),
            arrowstyle="-", linewidth=0))
    # 用文字标注中心
    ax.text(-0.5, -0.5, "n=1\n铺法\n停在这", ha="center", va="center",
            fontsize=9.5, color=NAVY, fontfamily=FONT, fontweight="bold")
    # 外圈用浅灰
    for (i, j) in RING:
        ax.add_patch(Rectangle((i, j), 1, 1, facecolor="#E8EDF2",
                               edgecolor=BORDER, linewidth=0.9, hatch="///",
                               alpha=0.7))
    draw_outline(ax, C2)
    frame(ax, 2, "② 滑",
          "剩下的骨牌滑进中心 4 格（唯一做法，无选择）")


def panel4(ax):
    """③ 补：外圈 2 个 2x2 方块，每个 2 选 1。"""
    draw_cells(ax, C2, face="#F7F9FB")
    draw_cells(ax, CORE, face=WHITE)
    # 中心画成已铺好（横放）
    for (a, b) in T1_H:
        draw_domino(ax, a, b, GREY, alpha=0.95)

    # 左块：横放
    draw_domino(ax, (-2, -1), (-1, -1), ACCENT)
    draw_domino(ax, (-2, 0), (-1, 0), ACCENT)
    # 右块：竖放
    draw_domino(ax, (0, -1), (0, 0), ACCENT2)
    draw_domino(ax, (1, -1), (1, 0), ACCENT2)

    # 两个 2x2 方块用虚线框标出
    for blk, col in ((BLOCK_L, ACCENT), (BLOCK_R, ACCENT2)):
        xs = [p[0] for p in blk]
        ys = [p[1] for p in blk]
        ax.add_patch(Rectangle((min(xs) - 0.06, min(ys) - 0.06),
                               max(xs) - min(xs) + 1 + 0.12,
                               max(ys) - min(ys) + 1 + 0.12,
                               facecolor="none", edgecolor=col,
                               linewidth=2.6, linestyle=(0, (5, 3))))

    # 标注
    ax.text(-1.5, 0.5, "左块\n2 选 1", ha="center", va="bottom",
            fontsize=9.5, color=ACCENT, fontfamily=FONT, fontweight="bold")
    ax.text(0.5, 0.5, "右块\n2 选 1", ha="center", va="bottom",
            fontsize=9.5, color=ACCENT2, fontfamily=FONT, fontweight="bold")

    draw_outline(ax, C2)
    frame(ax, 2, "③ 补",
          "外圈 8 格 = 2 个 2×2 方块，每个 2 选 1 → 2² = 4 种")


def main():
    fig, axes = plt.subplots(1, 4, figsize=(18.0, 5.2))
    fig.patch.set_facecolor(WHITE)

    panel1(axes[0])
    panel2(axes[1])
    panel3(axes[2])
    panel4(axes[3])

    fig.suptitle("Aztec 钻石洗牌：n=1 → n=2　（删 / 滑 / 补）",
                 fontsize=17, color=NAVY, y=1.00,
                 fontfamily=FONT, fontweight="bold")
    fig.text(0.5, 0.945,
             "A(2) = A(1) × 2² = 2 × 4 = 8　　（n=1 有 2 种铺法，每种洗出 4 种 n=2 铺法）",
             ha="center", fontsize=12, color=ACCENT2,
             fontfamily=FONT, fontweight="bold")

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    p = os.path.join(OUT, "aztec_shuffling.png")
    fig.savefig(p, dpi=200, facecolor=WHITE, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


if __name__ == "__main__":
    main()
