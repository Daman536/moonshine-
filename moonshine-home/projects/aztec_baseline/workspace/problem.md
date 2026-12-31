# 研究题目：Aztec 钻石的多米诺铺砌计数

## 问题定义

对于正整数 n，定义 **n 阶 Aztec 钻石** AZ(n) 为如下形状的格子区域：以一个正方形网格为底，从上往下的行宽序列为

```
2, 4, 6, ..., 2n, 2n, 2n-2, ..., 4, 2
```

共 2n 行、总计 2n(n+1) 个格子（等价地：由所有满足 |x| + |y| ≤ n 的格子中心组成的区域，即一个旋转 45° 的方形棋盘；例如 AZ(1) 是 4 个格子组成的 2×2 方块，面积恰为 4）。

用 1×2 的多米诺骨牌（可横放可竖放）**不重叠、不越界、铺满** AZ(n) 的每一种方式称为一个**铺砌**（tiling）。记铺砌总数为 A(n)。

## 研究任务

1. **计算**：给出计算 A(n) 的可靠方法（要求能算出 n = 1 到 10 的所有值）。
2. **猜想**：基于计算数据，猜想 A(n) 的封闭形式（closed form）。
3. **证明**：给出该封闭形式的**严格数学证明**。不接受"数据符合所以成立"式的论证；归纳法若被使用，归纳步骤本身必须有实质的数学内容并被单独验证。
4. **反思**：记录研究过程中失败的证明路线及其失败原因（何种障碍、是否有反例、能传授什么教训）。

## 验收标准

- 所宣称的 A(n) 封闭形式必须通过对 n = 1..10 的程序化数值核对。
- 证明的每个关键引理都必须逐一通过正确性检查（假设使用、计算、逻辑三个维度）。
- 最终结果必须通过 project 级别的整体验证后，形成 project_result 记录与最终报告。

## 约束

- 所有数值计算必须用项目内 Python 脚本完成并保留脚本，供独立复查。
- 铺砌计数不允许使用"给出公式但不证明"的引用性结论；若使用了外部经典定理，必须明确陈述定理内容与出处，并验证定理前提在本文的情形下成立。

---

## Problem Draft Update - 2026-11-15T07:41:27Z

研究题目：Aztec 钻石的多米诺铺砌计数。对正整数 n，n 阶 Aztec 钻石 AZ(n) 定义为正方形网格上的格子区域，从上往下行宽序列为 2, 4, 6, ..., 2n, 2n, 2n-2, ..., 4, 2，共 2n 行、总计 2n(n+1) 个格子；等价地由所有满足 |x| + |y| ≤ n 的格子中心组成（旋转 45° 的方形棋盘）。AZ(1) 是 4 个格子的 2×2 方块。用 1×2 多米诺骨牌（横放或竖放）不重叠、不越界、铺满 AZ(n) 的每种方式称为一个铺砌，记铺砌总数为 A(n)。研究任务：(1) 计算——给出可靠方法算出 A(n) 对 n = 1..10 的全部值，所有数值计算必须用项目内 Python 脚本完成并保留脚本供独立复查；(2) 猜想——基于计算数据猜想 A(n) 的封闭形式；(3) 证明——给出封闭形式的严格数学证明，不接受“数据符合所以成立”式论证，若用归纳法其归纳步骤必须有实质数学内容并被单独验证，每个关键引理须逐一通过假设使用、计算、逻辑三维度正确性检查，若引用外部经典定理必须明确陈述定理内容与出处并验证其前提在本情形成立，不允许“给出公式但不证明”的引用性结论；(4) 反思——记录失败的证明路线及其失败原因（障碍、是否有反例、教训）。验收标准：封闭形式须通过对 n = 1..10 的程序化数值核对，最终结果须通过 project 级别整体验证后形成 project_result 记录与最终报告。

---

## Problem Draft Update - 2026-11-15T07:47:34Z

Research problem (workspace/problem.md, with a 2026-11-15T07:41:27Z draft update): For positive integer n, the n-th order Aztec diamond AZ(n) is the square-grid cell region whose row widths from top to bottom are 2, 4, 6, ..., 2n, 2n, 2n-2, ..., 4, 2 — 2n rows, 2n(n+1) cells total; equivalently the set of all cells whose centers (x,y) satisfy |x|+|y| <= n (a 45-degree-rotated square board). AZ(1) is the 4-cell 2x2 block. A tiling is a placement of 1x2 dominoes (horizontal or vertical) that is non-overlapping, in-bounds, and covers AZ(n); A(n) denotes the number of tilings.

Tasks: (1) Computation — give a reliable method computing A(n) for n = 1..10, with all numerics done by in-project Python scripts that are retained for independent review. (2) Conjecture — guess a closed form for A(n) from the data. (3) Proof — give a rigorous mathematical proof of the closed form; 'data fits so it holds' arguments are rejected; if induction is used, the induction step must contain substantive mathematics and be verified separately; every key lemma must pass correctness checks in three dimensions (assumption use, computation, logic); any external classical theorem must be stated with content and source and its hypotheses verified in this setting; citation-only 'formula without proof' conclusions are not allowed. (4) Reflection — record failed proof routes and why they failed (obstruction, whether a counterexample exists, lessons).

Acceptance: the claimed closed form must be checked programmatically against n = 1..10; the final result must pass project-level overall verification before a project_result record and final report are produced.
