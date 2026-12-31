# -*- coding: utf-8 -*-
"""
build_midterm_ppt.py -- 生成 Moonshine 改进项目中期汇报 PPT（精简版，10 页）。

用法:  python build_midterm_ppt.py
输出:  plans/Moonshine_中期汇报.pptx
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from ppt_lib import (Deck, rect, textbox, bullets, header, footer, table,
                     kpi, card, NAVY, ACCENT, ACCENT2, GREEN, RED, AMBER,
                     GREY, LIGHT, WHITE, BORDER, PALE_ORANGE)

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = lambda name: os.path.join(HERE, "figs", name)

deck = Deck()
SW, SH = deck.SW, deck.SH

# ================================================================ 1 封面
s = deck.slide()
rect(s, 0, 0, SW, SH, fill=NAVY)
rect(s, 0, Inches(4.62), SW, Inches(0.06), fill=ACCENT)
textbox(s, Inches(0.95), Inches(1.55), Inches(11.4), Inches(0.5),
        "AGENT 能力改进 · 受控实验", size=15, bold=True,
        color=RGBColor(0x8F, 0xB8, 0xC9))
textbox(s, Inches(0.95), Inches(2.05), Inches(11.4), Inches(1.0),
        "让 AI Agent 真正“会证明”", size=46, bold=True, color=WHITE)
textbox(s, Inches(0.95), Inches(3.15), Inches(11.4), Inches(1.2),
        "以 Aztec 钻石铺砌定理为试金石，改造 Moonshine 研究智能体",
        size=21, color=RGBColor(0xC8, 0xD8, 0xE4))
textbox(s, Inches(0.95), Inches(5.05), Inches(6.0), Inches(1.4),
        "中期汇报\n2026 年 11 月", size=15,
        color=RGBColor(0x9F, 0xB6, 0xC6), line_spacing=1.5)
textbox(s, Inches(7.6), Inches(5.05), Inches(4.8), Inches(1.4),
        "目标问题：A(n) = 2^(n(n+1)/2)\n对照组：基线 Agent vs 改进 Agent",
        size=13, color=RGBColor(0x9F, 0xB6, 0xC6), line_spacing=1.5,
        align=PP_ALIGN.RIGHT)

# ================================================================ 2 问题背景
s = deck.slide()
header(deck, s, "问题背景：Aztec 钻石是什么", "Background · The Problem", 2)
textbox(s, Inches(0.75), Inches(1.20), Inches(11.9), Inches(0.40),
        "题目：拿 2×1 的多米诺骨牌去铺满一个叫“阿兹特克钻石”的图形，问一共有多少种铺法。",
        size=13.5, color=NAVY)

# 左：形状图
textbox(s, Inches(0.75), Inches(1.66), Inches(6.6), Inches(0.32),
        "① 图形长什么样", size=13.5, bold=True, color=ACCENT)
s.shapes.add_picture(FIG("aztec_shapes.png"),
                     Inches(0.62), Inches(2.00), width=Inches(6.60))
textbox(s, Inches(0.75), Inches(4.42), Inches(6.6), Inches(0.85),
        "从中心一格开始，一层层向外“走楼梯”：第 k 层往上下左右各伸出 k 格。\n"
        "n 层叠完就是钻石形。格子数 = 2n(n+1)：n=1 有 4 格，n=2 有 12 格，n=3 有 24 格。",
        size=11, color=GREY, line_spacing=1.3)

# 右：定理 + 铺法图
textbox(s, Inches(7.55), Inches(1.66), Inches(5.2), Inches(0.32),
        "② 要证明的结论", size=13.5, bold=True, color=ACCENT2)
rect(s, Inches(7.55), Inches(2.00), Inches(5.2), Inches(1.18), fill=PALE_ORANGE)
rect(s, Inches(7.55), Inches(2.00), Inches(0.07), Inches(1.18), fill=ACCENT2)
textbox(s, Inches(7.85), Inches(2.12), Inches(4.7), Inches(0.5),
        "A(n) = 2^(n(n+1)/2)", size=25, bold=True, color=ACCENT2)
textbox(s, Inches(7.85), Inches(2.64), Inches(4.7), Inches(0.42),
        "A(n) 就是 n 阶钻石的铺法总数", size=11, color=GREY)

s.shapes.add_picture(FIG("aztec_tiling.png"),
                     Inches(8.62), Inches(3.30), width=Inches(3.05))

textbox(s, Inches(7.55), Inches(3.34), Inches(1.0), Inches(2.1),
        "n=1 → 2\nn=2 → 8\nn=3 → 64\nn=4 → 1024",
        size=12, bold=True, color=NAVY, line_spacing=1.7)
textbox(s, Inches(7.55), Inches(5.52), Inches(5.2), Inches(0.5),
        "每加一层，铺法数就乘 2^n —— 这就是定理的内容。",
        size=11, color=GREY, line_spacing=1.3)

# 下：为什么难
rect(s, Inches(0.75), Inches(5.42), Inches(6.6), Inches(1.55), fill=LIGHT)
textbox(s, Inches(1.0), Inches(5.56), Inches(6.1), Inches(0.32),
        "③ 为什么这题“好猜、难证”", size=12.5, bold=True, color=NAVY)
bullets(s, Inches(1.0), Inches(5.92), Inches(6.1), Inches(0.95), [
    (1, "好猜：算出前 4 项 2, 8, 64, 1024，规律一眼就看出来"),
    (1, "难证：要说明“为什么恰好是这个数”，得构造双射或算行列式"),
], size=11, gap=4)
footer(deck, s)

# ================================================================ 3 正确的证明思路
s = deck.slide()
header(deck, s, "正确的证明思路：为什么恰好是 2^(n(n+1)/2)", "The Proof Route", 3)
textbox(s, Inches(0.75), Inches(1.18), Inches(11.9), Inches(0.40),
        "1996 年 Elkies–Kuperberg–Larsen–Propp 给出证明。核心不是“数出来”，而是找到一条把 n 阶铺法变成 n+1 阶铺法的规则。",
        size=13, color=NAVY)

# 主推路线：domino shuffling
rect(s, Inches(0.62), Inches(1.66), Inches(12.1), Inches(2.62), fill=WHITE, line=BORDER)
rect(s, Inches(0.62), Inches(1.66), Inches(12.1), Inches(0.40), fill=ACCENT)
textbox(s, Inches(0.85), Inches(1.70), Inches(11.6), Inches(0.32),
        "主推路线：多米诺洗牌（domino shuffling / urban renewal）—— 一步递推搞定",
        size=13.5, bold=True, color=WHITE)

steps = [
    ("①", "删", "把 n 阶铺法里\n“朝外”的骨牌删掉"),
    ("②", "滑", "剩下的骨牌\n沿对角线滑进空位"),
    ("③", "补", "空出来的 2^n 个\n小方块各自补一张"),
]
for i, (num, t, d) in enumerate(steps):
    x = Inches(0.95) + i * Inches(2.30)
    rect(s, x, Inches(2.22), Inches(2.05), Inches(1.02), fill=LIGHT)
    textbox(s, x + Inches(0.10), Inches(2.28), Inches(1.85), Inches(0.30),
            num + "  " + t, size=13, bold=True, color=ACCENT)
    textbox(s, x + Inches(0.10), Inches(2.60), Inches(1.85), Inches(0.60),
            d, size=10.5, color=GREY, line_spacing=1.25)
    if i < 2:
        textbox(s, x + Inches(2.05), Inches(2.55), Inches(0.25), Inches(0.35),
                "›", size=18, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

textbox(s, Inches(7.85), Inches(2.24), Inches(4.7), Inches(1.0),
        "关键：每个 n 阶铺法洗牌后，恰好有 2^n 种方式补成 n+1 阶铺法；\n"
        "反过来，每个 n+1 阶铺法都能唯一地“洗回去”。",
        size=11.5, color=NAVY, line_spacing=1.35)

rect(s, Inches(0.95), Inches(3.40), Inches(11.45), Inches(0.72), fill=PALE_ORANGE)
rect(s, Inches(0.95), Inches(3.40), Inches(0.07), Inches(0.72), fill=ACCENT2)
textbox(s, Inches(1.22), Inches(3.50), Inches(11.0), Inches(0.55),
        "于是 A(n+1) = 2^n · A(n)，而 A(1) = 2  ⇒  A(n) = 2 · 2^1 · 2^2 ⋯ 2^(n−1) = 2^(n(n+1)/2)。",
        size=15, bold=True, color=ACCENT2)

# 备选路线
textbox(s, Inches(0.62), Inches(4.44), Inches(5.9), Inches(0.34),
        "另外两条等价路线（同一结论，不同工具）", size=13, bold=True, color=NAVY)
card(s, Inches(0.62), Inches(4.84), Inches(5.95), Inches(2.10),
     "备选 A", "Kasteleyn / Pfaffian 行列式", ACCENT, [
         "把铺法数写成一个“带符号邻接矩阵”的行列式",
         "|det K_n| = 铺法数，再把这个行列式算成乘积",
         "优点：一步到位；缺点：符号选取与行列式求值都很重",
     ], title_size=13.5, body_size=10.5, gap=7)
card(s, Inches(6.78), Inches(4.84), Inches(5.95), Inches(2.10),
     "备选 B", "非交路径（LGV 引理）", ACCENT2, [
         "把铺法翻译成一组互不相交的格路径",
         "用 Lindström–Gessel–Viennot 把计数写成行列式",
         "优点：组合直观；缺点：路径编码与不交性证明繁琐",
     ], title_size=13.5, body_size=10.5, gap=7)
footer(deck, s)

# ================================================================ 4 我们要解决什么问题
s = deck.slide()
header(deck, s, "我们要解决什么问题", "Problem Statement", 4)
textbox(s, Inches(0.75), Inches(1.24), Inches(11.9), Inches(0.45),
        "Moonshine 原生工作流（猜想 → 桥接 → 障碍 → 验证）在“数据归纳型”问题上存在结构性短板：",
        size=14, color=NAVY)
rect(s, Inches(0.75), Inches(1.78), Inches(11.85), Inches(0.92), fill=PALE_ORANGE)
rect(s, Inches(0.75), Inches(1.78), Inches(0.07), Inches(0.92), fill=ACCENT2)
textbox(s, Inches(1.05), Inches(1.92), Inches(11.3), Inches(0.52),
        "猜想正确  ≠  会证明", size=25, bold=True, color=ACCENT2)
textbox(s, Inches(1.05), Inches(2.38), Inches(11.3), Inches(0.28),
        "枚举前几项后任何模型都能猜对公式，但严格证明必须走上面那条深度数学路线。",
        size=12.5, color=GREY)

textbox(s, Inches(0.75), Inches(2.88), Inches(5.6), Inches(0.38),
        "基线 Agent 的实测失败模式", size=15, bold=True, color=NAVY)
bullets(s, Inches(0.75), Inches(3.30), Inches(5.75), Inches(3.4), [
    (0, "F1 公理性虚循环", RED),
    (1, "“Let me write the file.” 重复 70+ 次，零产出"),
    (0, "F2 凭模糊回忆绕圈", RED),
    (1, "同一经典定义重构 4 次，每次被自己反例推翻"),
    (0, "F3 虚构证据（最严重）", RED),
    (1, "把不存在的“验证结果表”写成仿佛真实运行"),
    (0, "F4 验证工具全程零使用", RED),
    (1, "28 个迭代中三维度验证一次都没调用"),
    (0, "F5 终局重复声明 → 提前停机", RED),
    (1, "40 轮只用 28 轮，陷入停止声明循环"),
], size=12.5, gap=5)

rect(s, Inches(6.85), Inches(2.88), Inches(5.75), Inches(3.82), fill=LIGHT)
textbox(s, Inches(7.1), Inches(3.06), Inches(5.3), Inches(0.38),
        "本质：缺少“过程纪律”的运行时约束", size=15, bold=True, color=NAVY)
bullets(s, Inches(7.1), Inches(3.52), Inches(5.3), Inches(3.0), [
    (1, "计算断言不挂接真实脚本输出 → 幻觉可乘虚而入"),
    (1, "无强制逐引理验证节奏 → 验证基础设施被旁路"),
    (1, "无路线可行性微检查 → 迭代浪费在错误回忆上"),
    (1, "无阶段推进机制 → 上下文压缩后陷入吸收态"),
    (1, "题目本身可核验（n≤10 独立 DFS 复核），所以短板完全暴露在 Agent 一侧"),
], size=12, gap=9, bullet_color=ACCENT2)
footer(deck, s)

# ================================================================ 5 我们做了什么改造
s = deck.slide()
header(deck, s, "我们做了什么改造：四项针对性改进", "Interventions", 5)
textbox(s, Inches(0.75), Inches(1.20), Inches(11.9), Inches(0.40),
        "基线 Agent 的毛病可以归成四类，我们针对每一类各下了一味药。两组题目、模型、温度、迭代上限完全相同，唯一变量是这四项是否启用。",
        size=12.5, color=NAVY)

cards = [
    ("毛病 1", "算数靠猜，不跑程序", ACCENT, [
        "现象：直接写“我算了一下，是 1024”，其实没算",
        "",
        "药方：新增 computational-evidence 技能",
        "涉及计数、枚举的结论必须先真跑脚本",
        "脚本与输出统一存到 workspace/calculations/",
        "效果：数值有据可查，编不出来",
    ]),
    ("毛病 2", "证明一锅粥，没有步骤", ACCENT2, [
        "现象：一口气写一大段“证明”，跳步、循环论证",
        "",
        "药方：新增 proof-decomposition 技能",
        "最终定理必须拆成编号引理，一条一条证",
        "禁止伪归纳、空归纳、引用未核对的定理",
        "效果：哪一步没证完，一眼就能看出来",
    ]),
    ("毛病 3", "流程乱，想到哪做到哪", GREEN, [
        "现象：反复“我记得有个定理……”，然后自己推翻自己",
        "",
        "药方：写 rules.md + 定制 aztec-researcher",
        "固定顺序：理解→计算→猜想→小检查→引理→验证",
        "引用经典定理前必须先写清前提并核对",
        "效果：不再原地打转",
    ]),
    ("毛病 4", "自己给自己打分", AMBER, [
        "现象：验证环节形同虚设，一次都没真正调用",
        "",
        "药方：把验证强度调高",
        "每个维度两个评审各打一次分（review_count = 2）",
        "可选：验证换用另一个模型，避免同源偏差",
        "效果：单点放水的空间被压缩",
    ]),
]
for i, (tag, title, col, lines) in enumerate(cards):
    card(s, Inches(0.62) + i * Inches(3.12), Inches(1.72), Inches(2.92),
         Inches(4.90), tag, title, col, lines, title_size=14.5, body_size=10.5,
         gap=6)
footer(deck, s)

# ================================================================ 6 效果总览
s = deck.slide()
header(deck, s, "目前达成的效果：基线组 vs 改进组", "Results at a Glance", 6)

kpis = [
    ("✅", "计算脚手架", GREEN),
    ("0 → 0", "verify_overall 通过", RED),
    ("11 → 13", "记录在案的失败路线", ACCENT),
    ("更近一步", "从“原地打转”到“逼近引理”", ACCENT2),
]
for i, (big, label, col) in enumerate(kpis):
    kpi(s, Inches(0.62) + i * Inches(3.12), Inches(1.38), Inches(2.92),
        Inches(1.24), big, label, color=col, big_size=26)

cmp = [
    ["对比维度", "基线组（Run 1）", "改进组（Run 2）"],
    ["迭代使用", "28 / 40（提前停）", "40 / 40（用满）"],
    ["失败路线记录", "11 条（多为重复）", "13 条（更具体）"],
    ["verify_overall 调用", "0 次", "0 次"],
    ["计算脚本产出", "少量、零散", "成体系、可复现"],
    ["自我纠错", "几乎无", "主动推翻自身旧结论"],
    ["最终证明", "❌ 未完成", "❌ 未完成（但更接近）"],
]
table(s, Inches(0.62), Inches(2.86), Inches(12.1), Inches(3.05), cmp,
      col_widths=[2.6, 4.4, 5.1], size=12.5, row_h=Inches(0.40),
      cell_colors={(3, 2): PALE_ORANGE, (6, 1): PALE_ORANGE, (6, 2): PALE_ORANGE})
textbox(s, Inches(0.62), Inches(6.06), Inches(12.1), Inches(0.5),
        "结论：改进让“过程”显著变好，但尚未跨过“最终证明”这道坎——这正是下一步要攻的点。",
        size=13, bold=True, color=ACCENT2)
footer(deck, s)

# ================================================================ 7 尚未解决 + 关键洞察
s = deck.slide()
header(deck, s, "尚未解决的问题（诚实记录）", "What Still Fails", 7)
prob = [
    ["编号", "问题", "表现"],
    ["M1", "幻觉带更长", "改进后仍有一段“自说自话”的推理期"],
    ["M3", "验证纪律仅停留在叙述", "口头说“已验证”，实际未调用验证工具"],
    ["M4", "双评审结果未被消费", "评审意见生成了，但没有回灌到下一步"],
    ["M6", "证明缺口未跨过", "引理链条仍缺关键一环，最终定理未闭合"],
]
table(s, Inches(0.62), Inches(1.42), Inches(12.1), Inches(2.50), prob,
      col_widths=[1.1, 3.4, 7.6], size=12.5, row_h=Inches(0.44),
      cell_colors={(1, 0): PALE_ORANGE, (2, 0): PALE_ORANGE,
                   (3, 0): PALE_ORANGE, (4, 0): PALE_ORANGE})

textbox(s, Inches(0.62), Inches(4.06), Inches(5.9), Inches(0.34),
        "改进确实生效的地方", size=13.5, bold=True, color=GREEN)
bullets(s, Inches(0.62), Inches(4.46), Inches(5.9), Inches(2.3), [
    (1, "计算脚手架：从“心算编数”转为“先写脚本再下结论”"),
    (1, "自我纠错：主动推翻自己此前“已证”的结论"),
    (1, "失败路线：从“重复空转”变为“可复用的负面知识”"),
], size=11.5, gap=8, bullet_color=GREEN)

rect(s, Inches(6.78), Inches(4.06), Inches(5.95), Inches(2.70), fill=LIGHT)
textbox(s, Inches(7.02), Inches(4.22), Inches(5.5), Inches(0.36),
        "关键洞察", size=14.5, bold=True, color=ACCENT2)
bullets(s, Inches(7.02), Inches(4.64), Inches(5.5), Inches(2.0), [
    (1, "软约束（写在 rules.md / 技能里的“应该”）在上下文压缩后会被稀释甚至失效。"),
    (1, "真正稳定的改进需要“运行时强制”——把关键步骤做成不可跳过的工具调用，而非文字提醒。"),
], size=11.5, gap=8, bullet_color=ACCENT2)
footer(deck, s)

# ================================================================ 8 Lemma 4 现状
s = deck.slide()
header(deck, s, "当前进展：Lemma 4 攻坚现状", "Lemma 4 Status", 8)

# 顶部：什么是引理 + Lemma 4 在说什么
rect(s, Inches(0.62), Inches(1.14), Inches(12.1), Inches(1.02), fill=LIGHT)
textbox(s, Inches(0.85), Inches(1.20), Inches(11.7), Inches(0.30),
        "先解释两个词：什么是“引理”，Lemma 4 又在说什么", size=12, bold=True, color=NAVY)
textbox(s, Inches(0.85), Inches(1.50), Inches(11.7), Inches(0.62),
        "引理（Lemma）= 为了证明最终定理，先单独证好、再拿来当工具用的小结论。"
        "数学证明通常拆成 Lemma 1 → 2 → 3 → 定理，每条单独验证，哪一步错了就能定位。\n"
        "Lemma 4 是 Agent 自创矩阵路线上的关键垫脚石：|det B_n| = 2^n · |det B_{n−1}|。"
        "它一旦成立，配合 |det B_1| = 2，立刻得到 A(n) = 2^(n(n+1)/2)。",
        size=10, color=GREY, line_spacing=1.3)

lem = [
    ["引理", "内容", "状态"],
    ["Lemma 1", "AZ(n) 的计数 / 结构基础", "✅ 已验证"],
    ["Lemma 2", "双邻接矩阵的构造", "◐ 待整理成文"],
    ["Lemma 3", "行列式递推的表述", "◐ 需改为带符号矩阵重述"],
    ["Lemma 4a", "张量结构 B_n = U⊗Uc + L⊗Lc + L⊗Uc − U⊗Lc", "✅ 逐项验证 n≤5"],
    ["Lemma 4b", "SNF(B_n) = (1^{n²}, 2,4,…,2^n)", "◐ 猜想，n≤5 成立"],
    ["Lemma 4c", "环 / Schur 归约，det(Schur) = (−1)^n 2^n", "✅ 验证 n=2..7"],
    ["Lemma 4", "|det B_n| = 2^n |det B_{n−1}|", "❌ 仍未闭合"],
]
table(s, Inches(0.62), Inches(2.28), Inches(12.1), Inches(3.10), lem,
      col_widths=[1.5, 7.6, 3.0], size=11, row_h=Inches(0.34),
      cell_colors={(1, 2): RGBColor(0xE3, 0xF1, 0xE4), (4, 2): RGBColor(0xE3, 0xF1, 0xE4),
                   (6, 2): RGBColor(0xE3, 0xF1, 0xE4), (2, 2): PALE_ORANGE,
                   (3, 2): PALE_ORANGE, (5, 2): PALE_ORANGE, (7, 2): RGBColor(0xF8, 0xE1, 0xE1)})
textbox(s, Inches(0.62), Inches(5.48), Inches(12.1), Inches(0.90),
        "卡点很具体：4a、4c 已验证，但 4b（Smith 标准形猜想）未证，所以 Lemma 4 整体未闭合。"
        "两条最有希望的路线：① 由张量结构直接做幺模对角化，证明 SNF 猜想（可彻底绕开递推）；"
        "② 证明 Schur 补行列式 = (−1)^n 2^n，从而闭合递推。",
        size=11, color=NAVY, line_spacing=1.35)
footer(deck, s)

# ================================================================ 9 改造的局限
s = deck.slide()
header(deck, s, "改造的局限：只有流程约束，没有领域知识", "Limitation of Our Interventions", 9)
textbox(s, Inches(0.75), Inches(1.18), Inches(11.9), Inches(0.42),
        "复盘四项改进，它们回答的都是“该怎么干活”，而不是“该知道什么”。这是 Lemma 4 卡住的真正原因。",
        size=13, color=NAVY)

# 左：四项改进的性质判定
textbox(s, Inches(0.62), Inches(1.66), Inches(6.0), Inches(0.34),
        "① 四项改进的实际性质", size=13.5, bold=True, color=NAVY)
audit = [
    ["产物", "实际内容", "针对性"],
    ["computational-evidence", "写脚本、DFS 枚举、存档比对", "泛"],
    ["proof-decomposition", "拆引理、逐条 verify、禁 P1–P4", "半泛"],
    ["aztec-researcher", "阶段顺序 + 三条路线名", "较有针对性"],
    ["rules.md 第 4 条", "Kasteleyn 前提核对", "最有针对性"],
]
table(s, Inches(0.62), Inches(2.04), Inches(6.05), Inches(1.95), audit,
      col_widths=[2.05, 2.95, 1.05], size=10.5, header_size=10.5,
      row_h=Inches(0.36),
      cell_colors={(1, 2): RGBColor(0xF8, 0xE1, 0xE1), (2, 2): RGBColor(0xFD, 0xF3, 0xE7),
                   (3, 2): RGBColor(0xE3, 0xF1, 0xE4), (4, 2): RGBColor(0xE3, 0xF1, 0xE4)})
textbox(s, Inches(0.62), Inches(4.10), Inches(6.05), Inches(0.55),
        "四项全部是“过程纪律”（process discipline）：先算再猜、拆引理、按序走、双评审。",
        size=11, color=GREY, line_spacing=1.3)

# 左下：症状
rect(s, Inches(0.62), Inches(4.72), Inches(6.05), Inches(2.05), fill=PALE_ORANGE)
rect(s, Inches(0.62), Inches(4.72), Inches(0.07), Inches(2.05), fill=ACCENT2)
textbox(s, Inches(0.88), Inches(4.86), Inches(5.6), Inches(0.32),
        "② 症状：流程全对，数学没进去", size=12.5, bold=True, color=ACCENT2)
bullets(s, Inches(0.88), Inches(5.22), Inches(5.6), Inches(1.45), [
    (1, "改进组 40 轮跑满、脚本规范、失败路线记录详尽"),
    (1, "但 verify_overall 通过次数 = 0"),
    (1, "卡点不是“不会按流程走”，而是“不知道 Kasteleyn 矩阵长什么样”"),
], size=10.5, gap=5, bullet_color=ACCENT2)

# 右：缺什么
textbox(s, Inches(6.95), Inches(1.66), Inches(5.8), Inches(0.34),
        "③ 真正缺的四块领域知识", size=13.5, bold=True, color=ACCENT)
gaps = [
    ("缺 1", "Aztec 钻石的领域知识", ACCENT, [
        "正确的格子定义（半整数中心 |x|+|y| ≤ n，2n(n+1) 格）",
        "棋盘染色与黑白格数相等（可铺的必要条件）",
        "四条已知证明路线的骨架，而非仅路线名",
    ]),
    ("缺 2", "矩阵 / 行列式的计算技能", ACCENT2, [
        "算 SNF、算 Schur 补、取行列式的标准做法",
        "强制小 n 数值验证后再谈一般结论",
    ]),
    ("缺 3", "rules.md 的路线级约束", GREEN, [
        "禁止未做小 n 验证就声称一般结论",
        "每条路线必须先跑通 n≤3 的最小实例",
    ]),
    ("缺 4", "已知答案的对照锚", AMBER, [
        "答案密钥在磁盘上缺失，评阅无客观基准",
    ]),
]
yy = Inches(2.04)
for tag, title, col, lines in gaps:
    h = Inches(0.30) + Inches(0.235) * len(lines) + Inches(0.10)
    rect(s, Inches(6.95), yy, Inches(5.8), h, fill=WHITE, line=BORDER)
    rect(s, Inches(6.95), yy, Inches(0.055), h, fill=col)
    textbox(s, Inches(7.12), yy + Inches(0.05), Inches(5.5), Inches(0.26),
            tag + "  " + title, size=11.5, bold=True, color=col)
    textbox(s, Inches(7.12), yy + Inches(0.30), Inches(5.5),
            Inches(0.235) * len(lines), "\n".join("· " + t for t in lines),
            size=9.5, color=GREY, line_spacing=1.15)
    yy = yy + h + Inches(0.09)
footer(deck, s)

# ================================================================ 10 今后方向
s = deck.slide()
header(deck, s, "今后的努力方向", "Next Steps", 10)
textbox(s, Inches(0.75), Inches(1.18), Inches(11.9), Inches(0.40),
        "从“只加流程约束”升级为“流程约束 + 领域知识注入”，这是下一阶段的主线。",
        size=13, color=NAVY)
steps = [
    ("方向 1", "注入领域知识（最高优先）", GREEN, [
        "新建 aztec-diamond-domain 技能",
        "写入正确格子定义、棋盘染色、四条证明路线骨架",
        "新建 matrix-invariant-computation 技能",
        "教它用 sympy 算 SNF / Schur / 行列式，并强制小 n 验证",
    ]),
    ("方向 2", "证明 SNF 猜想 / 闭合 Schur 递推", ACCENT, [
        "从张量结构 B_n = U⊗Uc + L⊗Lc + L⊗Uc − U⊗Lc 出发",
        "构造显式幺模变换，对角化为 (1^{n²}, 2,4,…,2^n)",
        "或证 det(S − Q B_{n−1}^{-1} P) = (−1)^n 2^n",
        "两条互为备份，任一成立即可闭合 Lemma 4",
    ]),
    ("方向 3", "把软约束升级为硬约束", ACCENT2, [
        "“先计算再下结论”做成不可跳过的工具门禁",
        "双评审结果强制回灌到下一步",
        "补回答案密钥，作为评阅的客观基准",
        "目标：让关键步骤“绕不过去”",
    ]),
]
for i, (tag, title, col, lines) in enumerate(steps):
    card(s, Inches(0.62) + i * Inches(4.12), Inches(1.70), Inches(3.9),
         Inches(4.75), tag, title, col, lines, title_size=15, body_size=11,
         gap=9)
footer(deck, s)

# ================================================================ 保存
out = os.path.join(HERE, "Moonshine_中期汇报.pptx")
deck.save(out)
print("saved:", out)
print("slides:", len(deck.prs.slides._sldIdLst))
