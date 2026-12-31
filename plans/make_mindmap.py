# -*- coding: utf-8 -*-
"""
make_mindmap.py -- 生成“最终汇报逻辑”思维导图（PNG）。

中心节点 = 汇报主线；6 个一级分支 = 每页要讲的内容；
“失败清单”分支展开 14 条的三批结构。

用法:  python make_mindmap.py
输出:  plans/figs/mindmap_logic.png
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs", "mindmap_logic.png")

# 配色
NAVY = "#142B4A"
ACCENT = "#1F7A8C"
ACCENT2 = "#C05A2E"
GREEN = "#2E7D32"
RED = "#B02A2A"
AMBER = "#B8860B"
LIGHT = "#F2F5F8"
BORDER = "#DDE4EB"

fig, ax = plt.subplots(figsize=(18, 10.5), dpi=150)
ax.set_xlim(0, 18)
ax.set_ylim(0, 10.5)
ax.axis("off")


def box(x, y, w, h, text, fc, ec, tc="white", size=11, bold=True, lw=1.2):
    """圆角矩形 + 居中多行文本；返回中心点。"""
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle="round,pad=0.06,rounding_size=0.10",
                       fc=fc, ec=ec, lw=lw, zorder=3)
    ax.add_patch(p)
    ax.text(x, y, text, ha="center", va="center", fontsize=size,
            color=tc, fontweight="bold" if bold else "normal",
            linespacing=1.35, zorder=4)
    return (x, y)


def edge(a, b, color="#8FA5B8", lw=1.6, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, connectionstyle=f"arc3,rad={rad}",
                                 arrowstyle="-", color=color, lw=lw, zorder=1))


# ---------------- 中心 ----------------
C = box(9, 5.25, 3.4, 1.5, "Moonshine × Aztec\n最终汇报逻辑主线", NAVY, NAVY, size=14)

# ---------------- 6 个一级分支 ----------------
P = 4.05          # 一级框半宽
H1 = 0.98         # 一级框高
# 位置：左列 3 个、右列 3 个
L = [(3.1, 8.9, "① 问题\nA(n)=2^(n(n+1)/2)", ACCENT),
     (3.1, 5.25, "② 方法\n五步协议 + 硬验证门\nC1–C6 / verify_*", ACCENT),
     (3.1, 1.6, "③ 执行实录\nStep1–4 全部 Agent 自主", ACCENT),
     (14.9, 8.9, "⑥ 结论\n双路线并存开放\nL7 + 矩阵路线", GREEN),
     (14.9, 5.25, "⑤ 成果\n引理蓝图 L1–L7\nL1–L6 闭合 / L7 开放", GREEN),
     (14.9, 1.6, "④ 失败清单\n“14 条”怎么数出来的", RED)]

pos = {}
for x, y, t, c in L:
    pos[t[0]] = box(x, y, P, H1, t, c, c, size=12)
    edge(C, pos[t[0]], color=c, lw=2.2)

# ---------------- ③ 执行实录 的子分支 ----------------
sub3 = [("Step1 枚举 AZ(1..3)", 0.9), ("Step2 结构表", 0.5),
        ("Step3 标准 C1–C6 + H1–H4", 0.1), ("Step4 造机制 面板A–G", -0.3)]
bx, by = 6.4, 1.6
for t, dy in sub3:
    b = box(bx, by + dy, 2.6, 0.52, t, LIGHT, BORDER, tc=NAVY, size=9, bold=False)
    edge(pos["③"], b, color="#8FA5B8", lw=1.2)

# ---------------- ⑤ 成果 L1–L7 的子分支 ----------------
sub5 = ["L1 格子数 2n(n+1)", "L2 环解剖 R_k", "L3 删除恒等式",
        "L4 栅栏链 (k−1)^4", "L5 顶层 2A(k−2)", "L6 #σ=(k−1)^4+4(k−1)^2+2",
        "L7 M_k=A(k−1)−A(k−2) ← 唯一开放"]
bx, by = 11.6, 6.9
for i, t in enumerate(sub5):
    col = RED if t.startswith("L7") else LIGHT
    tc = "white" if t.startswith("L7") else NAVY
    ec = RED if t.startswith("L7") else BORDER
    b = box(bx, by - i * 0.62, 3.0, 0.50, t, col, ec, tc=tc, size=9, bold=False)
    edge(pos["⑤"], b, color="#8FA5B8", lw=1.2)

# ---------------- ④ 失败清单：三批 ----------------
box(12.1, 0.85, 2.2, 0.8, "第一批 · 结构想法\nStep 2 · 4 条", AMBER, AMBER, size=10)
box(14.5, 0.85, 2.2, 0.8, "第二批 · 假设\nH1–H4 · 4 条", AMBER, AMBER, size=10)
box(16.9, 0.85, 2.2, 0.8, "第三批 · 机制家族\nStep 4–5 · 10 条", AMBER, AMBER, size=10)
edge(pos["④"], (12.1, 1.28), color=AMBER, lw=1.4)
edge(pos["④"], (14.5, 1.28), color=AMBER, lw=1.4)
edge(pos["④"], (16.9, 1.28), color=AMBER, lw=1.4)

# 每批的代表死因（小字注在框下）
ax.text(12.1, 0.18, "2×2 划分不存在 / 强制骨牌无", ha="center", fontsize=8.5, color="#555F6B")
ax.text(14.5, 0.18, "穷举全灭：0 幸存 / 无解", ha="center", fontsize=8.5, color="#555F6B")
ax.text(16.9, 0.18, "SHIFT 65536 规则全灭 / panel-K 等", ha="center", fontsize=8.5, color="#555F6B")

# ---------------- ①② 的补注 ----------------
ax.text(3.1, 7.95, "枚举 2,8,64,1024,32768 → 猜得出\n证明才是实验要测的能力", ha="center",
        fontsize=9, color="#555F6B")
ax.text(3.1, 4.15, "不给答案、只给方法论（铁律）\n软约束 → 硬约束落地", ha="center",
        fontsize=9, color="#555F6B")

# ---------------- ④ 与 ⑤ 的因果箭头 ----------------
ax.add_patch(FancyArrowPatch((14.9, 2.15), (14.9, 4.72),
                             connectionstyle="arc3,rad=0",
                             arrowstyle="-|>", color=RED, lw=2.4,
                             mutation_scale=22, zorder=2))
ax.text(15.15, 3.45, "全部失败 ⇒\n转向引理蓝图", fontsize=10, color=RED,
        fontweight="bold", ha="left")

# ---------------- 顶部标题 ----------------
ax.text(9, 10.15, "汇报讲述顺序：① → ② → ③ → ④ → ⑤ → ⑥（沿主线走一遍即讲稿骨架）",
        ha="center", fontsize=13, color=NAVY, fontweight="bold")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("saved:", OUT)
