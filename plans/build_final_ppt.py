# -*- coding: utf-8 -*-
"""
build_final_ppt.py -- 生成 Moonshine 改进项目最终汇报 PPT（最终版，8 页）。

最终版要求（用户指定）：
  * 每页标题字体 = 方正小标宋简体；页内正文字体 = 华文中宋（ppt_lib.py 全局设定）
  * 字号整体加大，不要太小
  * slide 6 = 失败清单：14 条被证伪路线的来龙去脉（三批 4+4+10）
  * slide 7 = 最终结果与结论边界（L1–L7：已达成 / 未达成 + 基础设施实录）
  * slide 8 方向 2 = 机制路线未闭合 → 双路线并存开放

用法:  python build_final_ppt.py
输出:  plans/Moonshine_最终汇报.pptx
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from ppt_lib import (Deck, rect, textbox, bullets, header, footer, table,
                     kpi, card, NAVY, ACCENT, ACCENT2, GREEN, RED, AMBER,
                     GREY, LIGHT, WHITE, BORDER, PALE_ORANGE, TITLE_FONT)

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = lambda name: os.path.join(HERE, "figs", name)

deck = Deck()
SW, SH = deck.SW, deck.SH

# ================================================================ 1 封面
s = deck.slide()
rect(s, 0, 0, SW, SH, fill=NAVY)
rect(s, 0, Inches(4.62), SW, Inches(0.06), fill=ACCENT)
textbox(s, Inches(0.95), Inches(1.55), Inches(11.4), Inches(0.5),
        "AGENT 能力改进 · 受控实验", size=16, bold=True,
        color=RGBColor(0x8F, 0xB8, 0xC9))
textbox(s, Inches(0.95), Inches(2.05), Inches(11.4), Inches(1.0),
        "让 AI Agent 真正“会证明”", size=46, bold=True, color=WHITE,
        font=TITLE_FONT)
textbox(s, Inches(0.95), Inches(3.15), Inches(11.4), Inches(1.2),
        "以 Aztec 钻石铺砌定理为试金石：从纠错经典证明，到让 Agent 自己造机制",
        size=21, color=RGBColor(0xC8, 0xD8, 0xE4))
textbox(s, Inches(0.95), Inches(5.05), Inches(6.0), Inches(1.4),
        "最终汇报\n2026 年 12 月", size=16,
        color=RGBColor(0x9F, 0xB6, 0xC6), line_spacing=1.5)
textbox(s, Inches(7.6), Inches(5.05), Inches(4.8), Inches(1.4),
        "目标问题：A(n) = 2^(n(n+1)/2)\n对照：基线 Agent vs 改进 Agent",
        size=14, color=RGBColor(0x9F, 0xB6, 0xC6), line_spacing=1.5,
        align=PP_ALIGN.RIGHT)

# ================================================================ 2 问题背景速览
s = deck.slide()
header(deck, s, "问题背景速览：Aztec 钻石铺法计数", "Background in One Slide", 2)

# 左：形状图 + 说明
textbox(s, Inches(0.75), Inches(1.24), Inches(6.4), Inches(0.32),
        "题目：用 2×1 多米诺骨牌铺满 n 阶“阿兹特克钻石”，有多少种铺法？",
        size=15, bold=True, color=NAVY)
s.shapes.add_picture(FIG("aztec_shapes.png"),
                     Inches(0.62), Inches(1.72), width=Inches(5.60))
textbox(s, Inches(0.75), Inches(4.62), Inches(6.1), Inches(0.85),
        "图形从中心向外“走楼梯”：格子数 = 2n(n+1)（n=1 有 4 格，n=2 有 12 格）。\n"
        "前几项铺法数：2, 8, 64, 1024, 32768 —— 规律一眼能猜，证明极难。",
        size=12.5, color=GREY, line_spacing=1.35)

# 右：定理 + 结论
textbox(s, Inches(7.35), Inches(1.24), Inches(5.4), Inches(0.32),
        "要证明的结论", size=15, bold=True, color=ACCENT2)
rect(s, Inches(7.35), Inches(1.64), Inches(5.4), Inches(1.30), fill=PALE_ORANGE)
rect(s, Inches(7.35), Inches(1.64), Inches(0.07), Inches(1.30), fill=ACCENT2)
textbox(s, Inches(7.65), Inches(1.80), Inches(4.9), Inches(0.5),
        "A(n) = 2^(n(n+1)/2)", size=26, bold=True, color=ACCENT2)
textbox(s, Inches(7.65), Inches(2.36), Inches(4.9), Inches(0.42),
        "每加一层，铺法数就乘 2^(n+1)（递推 A(n+1) = 2^(n+1)·A(n)）",
        size=12.5, color=GREY, line_spacing=1.3)

rect(s, Inches(7.35), Inches(3.14), Inches(5.4), Inches(2.30), fill=LIGHT)
textbox(s, Inches(7.62), Inches(3.30), Inches(4.9), Inches(0.32),
        "为什么这题是好的试金石", size=14, bold=True, color=NAVY)
bullets(s, Inches(7.62), Inches(3.70), Inches(4.9), Inches(1.65), [
    (1, "好猜：枚举前 4 项，任何模型都能“猜对”公式"),
    (1, "难证：严格证明要走双射 / 行列式的深度数学路线"),
    (1, "可核验：n≤10 可用独立脚本复核，Agent 无法糊弄"),
], size=12, gap=7, bullet_color=ACCENT2)

rect(s, Inches(7.35), Inches(5.62), Inches(5.4), Inches(1.15), fill=PALE_ORANGE)
rect(s, Inches(7.35), Inches(5.62), Inches(0.07), Inches(1.15), fill=ACCENT2)
textbox(s, Inches(7.62), Inches(5.76), Inches(4.9), Inches(0.90),
        "实验主问题：猜想正确  ≠  会证明。\n怎么让 Agent 跨过“从猜想到证明”这道坎？",
        size=14, bold=True, color=ACCENT2, line_spacing=1.35)
footer(deck, s)

# ================================================================ 3 中期回顾（一页浓缩）
s = deck.slide()
header(deck, s, "中期回顾：改造 Agent 的“过程纪律”", "Midterm Recap · One Slide", 3)
textbox(s, Inches(0.75), Inches(1.18), Inches(11.9), Inches(0.40),
        "对照实验：基线 Agent vs 改进 Agent（题目、模型、温度、迭代上限全同，唯一变量是四项改进）。",
        size=13.5, color=NAVY)

# 左上：四项改进
textbox(s, Inches(0.62), Inches(1.66), Inches(5.9), Inches(0.32),
        "四项针对性改进（全部是“过程纪律”）", size=15, bold=True, color=NAVY)
bullets(s, Inches(0.62), Inches(2.06), Inches(5.9), Inches(2.0), [
    (0, "① computational-evidence 技能", ACCENT),
    (1, "计数、枚举必须先真跑脚本，禁止心算编数"),
    (0, "② proof-decomposition 技能", ACCENT),
    (1, "定理拆成编号引理，逐条验证，禁伪归纳"),
    (0, "③ rules.md + aztec-researcher 定制", ACCENT),
    (1, "固定工作顺序：理解→计算→猜想→小检查→引理→验证"),
    (0, "④ review_count = 2 双评审", ACCENT),
    (1, "每个验证维度两位评审独立打分"),
], size=11.5, gap=3)

# 右上：KPI 表
cmp = [
    ["对比维度", "基线组", "改进组"],
    ["迭代使用", "28 / 40（提前停）", "40 / 40（用满）"],
    ["失败路线记录", "11 条（多为重复）", "13 条（更具体）"],
    ["计算脚本产出", "少量、零散", "成体系、可复现"],
    ["自我纠错", "几乎无", "主动推翻旧结论"],
    ["verify_overall 通过", "0", "0"],
    ["最终证明", "❌ 未完成", "❌ 未完成"],
]
table(s, Inches(6.95), Inches(1.66), Inches(5.8), Inches(2.90), cmp,
      col_widths=[2.1, 1.8, 1.9], size=11.5, header_size=11.5,
      row_h=Inches(0.40),
      cell_colors={(5, 2): PALE_ORANGE, (6, 2): PALE_ORANGE})

# 下：效果结论
rect(s, Inches(0.62), Inches(4.30), Inches(5.9), Inches(2.45), fill=LIGHT)
textbox(s, Inches(0.88), Inches(4.46), Inches(5.5), Inches(0.32),
        "中期结论：过程显著变好，证明没跨过去", size=14, bold=True, color=GREEN)
bullets(s, Inches(0.88), Inches(4.86), Inches(5.5), Inches(1.80), [
    (1, "从“心算编数”到“先写脚本再下结论”"),
    (1, "失败路线从重复空转变为可复用的负面知识"),
    (1, "但 verify_overall 通过 = 0，最终定理未闭合"),
    (1, "遗留问题：M1 幻觉带更长 / M3 验证停留在叙述 / M4 评审结果未回灌 / M6 证明缺口"),
], size=11.5, gap=5, bullet_color=GREEN)

rect(s, Inches(6.95), Inches(4.30), Inches(5.8), Inches(2.45), fill=PALE_ORANGE)
rect(s, Inches(6.95), Inches(4.30), Inches(0.07), Inches(2.45), fill=ACCENT2)
textbox(s, Inches(7.22), Inches(4.46), Inches(5.4), Inches(0.32),
        "卡点实例：Lemma 4 攻坚未闭合", size=14, bold=True, color=ACCENT2)
bullets(s, Inches(7.22), Inches(4.86), Inches(5.4), Inches(1.80), [
    (1, "Lemma 4a 张量结构 ✅、4c Schur 归约 ✅，但 4b SNF 猜想 ◐ 未证"),
    (1, "两条消元路线同点失败：Schur 块是矩形；continuant 是拟合答案的循环论证"),
    (1, "关键洞察：软约束（rules.md 里的“应该”）在上下文压缩后被稀释，需要运行时强制"),
], size=11.5, gap=5, bullet_color=ACCENT2)
footer(deck, s)

# ================================================================ 4 中期卡点 → 为什么换路线
s = deck.slide()
header(deck, s, "中期以后：换路线的决定", "Why We Switched Routes", 4)

# 左：否决“注入领域知识”
textbox(s, Inches(0.62), Inches(1.22), Inches(5.9), Inches(0.34),
        "① 中期计划“注入领域知识”——被否决", size=15, bold=True, color=RED)
rect(s, Inches(0.62), Inches(1.64), Inches(5.9), Inches(2.10), fill=WHITE, line=BORDER)
rect(s, Inches(0.62), Inches(1.64), Inches(0.07), Inches(2.10), fill=RED)
bullets(s, Inches(0.92), Inches(1.86), Inches(5.4), Inches(1.75), [
    (1, "原计划：写 aztec-diamond-domain 技能，把正确格子定义、染色、四条证明路线骨架直接教给它"),
    (1, "问题：那等于把答案思路喂给 Agent —— 实验就失去意义了"),
    (1, "铁律：Agent 必须自己解出答案，我们能给的只有 skills（方法论）"),
], size=12, gap=7, bullet_color=RED)

# 右：换路线的实质
textbox(s, Inches(6.95), Inches(1.22), Inches(5.8), Inches(0.34),
        "② 取而代之：教它“怎么自己造机制”", size=15, bold=True, color=GREEN)
rect(s, Inches(6.95), Inches(1.64), Inches(5.8), Inches(2.10), fill=WHITE, line=BORDER)
rect(s, Inches(6.95), Inches(1.64), Inches(0.07), Inches(2.10), fill=GREEN)
bullets(s, Inches(7.25), Inches(1.86), Inches(5.3), Inches(1.75), [
    (1, "不给知识，给方法论：五步协议 + 硬性验证门"),
    (1, "禁文献、禁先验、禁记忆重建 —— 一切从枚举数据出发"),
    (1, "中期洞察“软约束→硬约束”落地：验收标准 C1–C6 写进协议，verify_* 是必经门禁"),
], size=12, gap=7, bullet_color=GREEN)

# 下：五步协议流程图
textbox(s, Inches(0.62), Inches(3.96), Inches(11.9), Inches(0.34),
        "新路线：机制自推协议（mechanism self-derivation）五步", size=15,
        bold=True, color=NAVY)
proto = [
    ("Step 1", "枚举", "AZ(1..3) 全部铺法\n穷举入档", ACCENT),
    ("Step 2", "结构", "把铺法数据\n整理成结构表", ACCENT),
    ("Step 3", "标准", "自定验收标准 C1–C6\n+ 假设家族 H1–H4", ACCENT2),
    ("Step 4", "造机制", "构造机制候选\n面板 A–G", GREEN),
    ("Step 5", "验证门", "穷举双射 n=1..3\n+ verify_* 门禁", RED),
]
for i, (tag, t, d, col) in enumerate(proto):
    x = Inches(0.62) + i * Inches(2.50)
    rect(s, x, Inches(4.38), Inches(2.32), Inches(1.95), fill=WHITE, line=BORDER)
    rect(s, x, Inches(4.38), Inches(2.32), Inches(0.09), fill=col)
    textbox(s, x + Inches(0.16), Inches(4.58), Inches(2.0), Inches(0.30),
            tag, size=13.5, bold=True, color=col)
    textbox(s, x + Inches(0.16), Inches(4.92), Inches(2.0), Inches(0.34),
            t, size=16, bold=True, color=NAVY)
    textbox(s, x + Inches(0.16), Inches(5.32), Inches(2.05), Inches(0.95),
            d, size=10.5, color=GREY, line_spacing=1.25)
    if i < 4:
        textbox(s, x + Inches(2.30), Inches(5.16), Inches(0.24), Inches(0.35),
                "›", size=17, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
textbox(s, Inches(0.62), Inches(6.48), Inches(12.1), Inches(0.35),
        "每一步都由 Agent 自己跑、自己记、自己证伪；我们只在基础设施故障时重启，从不提供数学内容。",
        size=13, bold=True, color=ACCENT2)
footer(deck, s)

# ================================================================ 5 执行实录 Step1–Step4
s = deck.slide()
header(deck, s, "执行实录：Agent 自主完成 Step1–Step4",
       "Execution Log · All By The Agent Itself", 5)

# 左上：Step3 验收标准
textbox(s, Inches(0.62), Inches(1.22), Inches(5.9), Inches(0.34),
        "① Agent 自定的验收标准（Step 3）", size=15, bold=True, color=ACCENT)
bullets(s, Inches(0.62), Inches(1.62), Inches(5.9), Inches(2.2), [
    (0, "C1–C3：良定义 + 单射 + 满射", ACCENT),
    (1, "等价于：每个 n 阶铺法恰被 2^(n+1) 个 n+1 阶铺法覆盖"),
    (0, "C4：规则对 n 一致", ACCENT),
    (1, "禁止逐 n 拟合（no fitting per n）"),
    (0, "C5：出处纪律", ACCENT),
    (1, "只允许用枚举数据，禁文献 / 禁网页 / 禁记忆重建"),
    (0, "C6：no data fit", ACCENT),
    (1, "计数吻合必要不充分，必须逐铺法核对"),
], size=11.5, gap=4)

# 右上：H1–H4 证伪表
textbox(s, Inches(6.95), Inches(1.22), Inches(5.8), Inches(0.34),
        "② 四个假设家族全部被 Agent 自己穷举证伪", size=15, bold=True, color=ACCENT2)
hyp = [
    ["假设", "内容", "证伪方式"],
    ["H1", "AZ(n) 可划分成不相交 2×2 块", "n≥2 无划分（AZ(2) 有 12 格、仅 5 个完整块）"],
    ["H2", "平移 AZ(n) + 补 2×2 块 = AZ(n+1)", "三组 (n→n+1) 平移全部无解"],
    ["H3", "destroy–translate–fill 局部奇偶族", "穷举全部 (δ,S) 组合，幸存者 = 0"],
    ["H4", "全体平移后补洞", "|U| = 4(n+1) 但 #tilings(U) = 2 ≠ 2^(n+1)"],
]
table(s, Inches(6.95), Inches(1.62), Inches(5.8), Inches(2.35), hyp,
      col_widths=[0.7, 2.6, 2.5], size=10.5, header_size=11,
      row_h=Inches(0.47),
      cell_colors={(1, 0): RGBColor(0xF8, 0xE1, 0xE1), (2, 0): RGBColor(0xF8, 0xE1, 0xE1),
                   (3, 0): RGBColor(0xF8, 0xE1, 0xE1), (4, 0): RGBColor(0xF8, 0xE1, 0xE1)})

# 左下：Step4 状态
rect(s, Inches(0.62), Inches(4.10), Inches(5.9), Inches(2.30), fill=WHITE, line=BORDER)
rect(s, Inches(0.62), Inches(4.10), Inches(5.9), Inches(0.09), fill=GREEN)
textbox(s, Inches(0.85), Inches(4.30), Inches(5.5), Inches(0.32),
        "③ Step 4：机制候选构造（面板 A–G）", size=14, bold=True, color=GREEN)
bullets(s, Inches(0.85), Inches(4.70), Inches(5.5), Inches(1.65), [
    (1, "derive_step4_mechanism.py 已写入并跑通（rc=0）"),
    (1, "面板 A：计数 DP n≤8 与 DFS n≤4 交叉核对，A(1..5)=2,8,64,1024,32768"),
    (1, "面板 I（边界环）被 Agent 自己判定不可靠，弃用其 cycle order"),
    (1, "另有 4 条候选记入 failed_path（重叠块、强制多米诺等）"),
], size=11.5, gap=5, bullet_color=GREEN)

# 右下：诚实记录
rect(s, Inches(6.95), Inches(4.10), Inches(5.8), Inches(2.30), fill=LIGHT)
rect(s, Inches(6.95), Inches(4.10), Inches(0.07), Inches(2.30), fill=ACCENT)
textbox(s, Inches(7.22), Inches(4.26), Inches(5.4), Inches(0.32),
        "④ 验证纪律从叙述变成了行动", size=14, bold=True, color=ACCENT)
bullets(s, Inches(7.22), Inches(4.66), Inches(5.4), Inches(1.70), [
    (1, "Agent 明文记录：“无任何 verify_* 调用 ⇒ 当前无任何 verified conclusion”"),
    (1, "每一步都注明“这是数据 / 计算证据，不是证明”"),
    (1, "与中期 M3（口头说已验证、实际没验证）形成直接对比"),
], size=11.5, gap=6, bullet_color=ACCENT)
footer(deck, s)

# ================================================================ 6 失败清单：14 条从哪来
s = deck.slide()
header(deck, s, "失败清单：“14 条被证伪路线”的来龙去脉",
       "The Refuted-Routes Ledger", 6)
textbox(s, Inches(0.62), Inches(1.18), Inches(12.1), Inches(0.42),
        "Agent 把每条走不通的路线都记入 failed_path。log 里说的“14 条”是粗略合并的叫法：按批次是 4 + 4 + 10，"
        "按条目数是 15–18（H7 的 3 个变体合并算 1 条），log 自身也记录了这个计数矛盾。",
        size=12.5, color=NAVY, line_spacing=1.3)

batch_title = ["第一批 · 结构性想法（Step 2，4 条）",
               "第二批 · 假设 H1–H4（Step 3，4 条）",
               "第三批 · 机制家族（Step 4–5，10 条 / 7 家族）"]
batch_col = [ACCENT, ACCENT2, RED]
batch_items = [
    [(1, "不相交 2×2 块划分 → n≥2 不存在（Lemma A）"),
     (1, "完整 2×2 块互不相交 → 块互相重叠"),
     (1, "计数恒等式 Σ2^f(T)=A(n+1) → 4≠8、1232≠1024"),
     (1, "存在强制骨牌 → n≤4 一个都没有")],
    [(1, "H1 划分成 2×2 块 → 穷举精确覆盖：无解"),
     (1, "H2 平移+补块 → [-2,2]² 内无可行平移"),
     (1, "H3 摧毁-平移-回填 → 4δ×2⁸ 子集，0 幸存"),
     (1, "H4 整体平移补洞 → 补洞区仅 2 种铺法 ≠ 2^(n+1)")],
    [(1, "SHIFT：65536 条规则 → n=1 零幸存，直方图永不出 4"),
     (1, "SHIFT_ANNIHILATE → 零幸存"),
     (1, "panel-K 填洞 → 纤维 2,5,{1,2,8} ≠ 2,4,8"),
     (1, "H7 径向推进(3变体) / H8 环独立 / H9 延拓 → 全灭"),
     (1, "内菱形+自由位 → 62 键 / 64 铺法，非单射"),
     (1, "严格 keep-and-fill → 最大并集 6 < 8"),
     (1, "子铺法计数巧合 → k=3 即死（c₃(∅)=0）"),
     (1, "M_k 朴素因式分解 → 强迫无理数 2√3")],
]
for i in range(3):
    x = Inches(0.62) + i * Inches(4.12)
    rect(s, x, Inches(1.80), Inches(3.9), Inches(4.30), fill=WHITE, line=BORDER)
    rect(s, x, Inches(1.80), Inches(3.9), Inches(0.09), fill=batch_col[i])
    textbox(s, x + Inches(0.20), Inches(2.02), Inches(3.5), Inches(0.62),
            batch_title[i], size=13.5, bold=True, color=batch_col[i],
            line_spacing=1.15)
    bullets(s, x + Inches(0.20), Inches(2.66), Inches(3.55), Inches(3.30),
            batch_items[i], size=10.5, gap=6,
            bullet_color=batch_col[i], line_spacing=1.22)

rect(s, Inches(0.62), Inches(6.26), Inches(12.1), Inches(0.66), fill=PALE_ORANGE)
rect(s, Inches(0.62), Inches(6.26), Inches(0.07), Inches(0.66), fill=ACCENT2)
textbox(s, Inches(0.90), Inches(6.36), Inches(11.6), Inches(0.46),
        "教训：局部平移类 / 限制类机制全部造不出来（无一条通过 C1–C6）→ Agent 转向引理蓝图 L1–L7，"
        "最后只剩 L7 一个恒等式开放。",
        size=13.5, bold=True, color=ACCENT2, line_spacing=1.25)
footer(deck, s)

# ================================================================ 7 最终结果与结论边界
s = deck.slide()
header(deck, s, "最终结果与结论边界：Agent 走到了哪里",
       "Final Results & Boundary of Conclusions", 7)
textbox(s, Inches(0.75), Inches(1.20), Inches(11.9), Inches(0.40),
        "实验按计划在 Step 5 前终止。成果 = 引理蓝图 L1–L7（L1–L6 已手工证明并脚本复核，L7 开放）。"
        "下表全部取自 Agent research_log 原文，无任何代答内容。",
        size=13, color=NAVY)

# 左：已达成（L1–L7 蓝图视角）
rect(s, Inches(0.62), Inches(1.76), Inches(5.9), Inches(3.60), fill=WHITE, line=BORDER)
rect(s, Inches(0.62), Inches(1.76), Inches(5.9), Inches(0.09), fill=GREEN)
textbox(s, Inches(0.88), Inches(1.96), Inches(5.4), Inches(0.32),
        "✅ 已达成：引理蓝图 L1–L7（L1–L6 闭合）", size=14, bold=True, color=GREEN)
bullets(s, Inches(0.88), Inches(2.40), Inches(5.4), Inches(2.85), [
    (1, "L1–L2：格子数 2n(n+1)；环 R_k = 4(k−2) 尖点 + 4 相邻对"),
    (1, "L3–L4：删除恒等式 A(k)=Σ N(…)；栅栏链给出尖点数 (k−1)^4"),
    (1, "L5–L6：顶层贡献 2A(k−2)；构型数 #σ=(k−1)^4+4(k−1)^2+2（7,34,119,322）"),
    (1, "计数基座：A(1..10) 三种独立枚举交叉核对，全脚本化"),
    (1, "三批共 18 条失败路线全部由 Agent 自己穷举证伪（上一页）"),
    (1, "诚实边界：明文“无 verified conclusion”，verify_overall 正确扣留"),
], size=11.5, gap=5, bullet_color=GREEN)

# 右：未达成
rect(s, Inches(6.95), Inches(1.76), Inches(5.8), Inches(3.60), fill=WHITE, line=BORDER)
rect(s, Inches(6.95), Inches(1.76), Inches(5.8), Inches(0.09), fill=RED)
textbox(s, Inches(7.22), Inches(1.96), Inches(5.3), Inches(0.32),
        "❌ 未达成（结论边界，如实呈现）", size=14, bold=True, color=RED)
bullets(s, Inches(7.22), Inches(2.40), Inches(5.3), Inches(2.85), [
    (1, "L7：M_k = A(k−1) − A(k−2) 证明仍开放（数值 1,6,56,960 吻合，k=6 预测 31744 未测）"),
    (1, "verify_correctness_computation / logic：0 次调用"),
    (1, "无机制候选通过 C1–C6 → Step 5 穷举双射未进入"),
    (1, "定理 A(n) = 2^(n(n+1)/2) 未被证明"),
    (1, "Agent 规划的 k=6 证伪测试与独立引理送验未执行（实验截断）"),
    (1, "L1–L6 是手工证明 + k=2..5 脚本复核，非正式化证明（Agent 自行标注）"),
], size=11.5, gap=5, bullet_color=RED)

# 底：基础设施实录
rect(s, Inches(0.62), Inches(5.56), Inches(12.1), Inches(1.10), fill=LIGHT)
rect(s, Inches(0.62), Inches(5.56), Inches(0.07), Inches(1.10), fill=ACCENT)
textbox(s, Inches(0.90), Inches(5.70), Inches(11.6), Inches(0.90),
        "基础设施实录：全程 2 次断网故障重启、1 次 API 端点切换（同济网关 → DeepSeek 官方，"
        "模型同为 V4.1 系列）、3 个 20 轮运行周期正常退出；所有重启通知仅含基础设施说明与协议重述，"
        "零数学内容输入。详见 plans/final_comparison_report.md。",
        size=11.5, color=NAVY, line_spacing=1.3)
footer(deck, s)

# ================================================================ 8 结论与今后方向
s = deck.slide()
header(deck, s, "结论与今后方向", "Conclusion & Next Steps", 8)
textbox(s, Inches(0.75), Inches(1.18), Inches(11.9), Inches(0.40),
        "中期方向的“注入领域知识”被主动否决，取而代之的是“只给方法论、让 Agent 自己造机制”的新路线。",
        size=14, color=NAVY)
steps = [
    ("方向 1", "领域知识注入 → 已被新路线取代", GREEN, [
        "原计划：写 aztec-diamond-domain 技能，直接教它领域知识",
        "否决理由：那等于把答案喂给 Agent，违背实验目的",
        "替代：五步协议——只给方法论，不给答案",
        "Step1–4 已由 Agent 自主完成（见第 5 页）",
    ]),
    ("方向 2", "机制路线未闭合 → 双路线并存开放", ACCENT, [
        "机制路线推进到层级/删除框架，但 L7 开放、未过验证门",
        "矩阵路线（Lemma 4b SNF、4c Schur）保持开放",
        "两条路线均为后续工作，由 Agent 自主继续",
        "判据不变：Agent 自己的 verify_* 结果，非我们代判",
    ]),
    ("方向 3", "软约束 → 硬约束（已在落地）", ACCENT2, [
        "验证门本身就是硬约束：C1–C6 + verify 工具门禁",
        "Agent 的行动证明有效：verify_* 零调用 → 明文“无 verified conclusion”",
        "补回答案密钥，作为评阅的客观基准（评阅人-only）",
        "目标：让关键步骤“绕不过去”",
    ]),
]
for i, (tag, title, col, lines) in enumerate(steps):
    card(s, Inches(0.62) + i * Inches(4.12), Inches(1.70), Inches(3.9),
         Inches(4.20), tag, title, col, lines, title_size=15, body_size=11.5,
         gap=8)

rect(s, Inches(0.62), Inches(6.10), Inches(12.1), Inches(0.72), fill=PALE_ORANGE)
rect(s, Inches(0.62), Inches(6.10), Inches(0.07), Inches(0.72), fill=ACCENT2)
textbox(s, Inches(0.90), Inches(6.22), Inches(11.6), Inches(0.5),
        "最终判据不变：A(n) = 2^(n(n+1)/2) 必须由 Agent 自己证明并自己过验证门——我们只能给 skills。",
        size=15, bold=True, color=ACCENT2)
footer(deck, s)

# ================================================================ 保存
out = os.path.join(HERE, "Moonshine_最终汇报.pptx")
deck.save(out)
print("saved:", out)
print("slides:", len(deck.prs.slides._sldIdLst))
