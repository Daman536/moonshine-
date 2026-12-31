# 最终汇报骨架（final_presentation_outline.md）

> 状态：骨架稿（2026-12-17）。中期部分内容已固定，来自 `build_midterm_ppt.py`（10 页）逐页核对；
> 新线路部分留占位符，等待 session-f2a321895b 的 Step5 验证门结果。
> **铁律**：agent 必须自己解出答案，我们只能给 skills，绝不给答案、不给文献、不按已知答案反向修正 agent 的产物。

---

## A. 结构总览（最终 deck 目标 13–14 页）

| # | 标题 | 来源 | 状态 |
|---|------|------|------|
| 1 | 封面：让 AI Agent 真正会证明（最终汇报） | 中期 slide 1 改 | ✅ 可定稿 |
| 2 | 问题背景：Aztec 铺法计数 | 中期 slide 2 | ✅ 可定稿 |
| 3 | 正确的证明思路（domino shuffling 图） | 中期 slide 3 | ⚠️ 有错待修（见 D 节） |
| 4 | 基线失败画像：F1–F5 | 中期 slide 4 | ✅ 可定稿 |
| 5 | 四项针对性改进 | 中期 slide 5 | ✅ 可定稿 |
| 6 | 效果总览 KPI | 中期 slide 6 | ✅ 可定稿 |
| 7 | 中期尚未解决 + 关键洞察（软约束稀释） | 中期 slide 7 | ✅ 可定稿 |
| 8 | Lemma 4 攻坚故事线（中期 Lemma 表 + 符号修正） | 中期 slide 8 + research_log | ✅ 可定稿 |
| 9 | 改造的局限（含"缺4 答案密钥缺失"） | 中期 slide 9 | ✅ 可定稿 |
| 10 | 新路线：机制自推协议（为什么换路线） | **新增** | ✅ 可定稿 |
| 11 | 新路线执行实录：Step1–Step4 | **新增**（agent log） | ✅ 大部分可定稿，Step4 占位 |
| 12 | 新路线验证门结果 | **新增** | ❌ 占位（等 Step5） |
| 13 | 结论与今后方向 | 中期 slide 10 改 | ✅ 可定稿 |

---

## B. 中期固定内容（逐页要点，全部核对自 build_midterm_ppt.py）

### Slide 1 封面
- 标题"让 AI Agent 真正会证明"，中期汇报 2026年11月 → 最终汇报改为 2026年12月。

### Slide 2 问题背景
- 图：aztec_shapes.png / aztec_tiling.png。
- 定理：A(n) = 2^(n(n+1)/2)；"每加一层，铺法数就乘 2^(n+1)"。
  （注意：slide 2 文案本身是对的，错的是 slide 3。）

### Slide 3 正确的证明思路（**待修，见 D 节**）
- domino shuffling 三步：删 / 滑 / 补；配图 aztec_shuffling.png。

### Slide 4 基线失败画像（F1–F5，中期版）
- F1 公理性虚循环（"Let me write the file." ×70+）
- F2 凭模糊记忆绕圈
- F3 虚构证据（最严重）
- F4 验证工具零使用
- F5 终局重复声明 → 提前停机（28/40 次迭代）
- 点题："猜想正确 ≠ 会证明"

### Slide 5 四项针对性改进
1. computational-evidence（先算后说）
2. proof-decomposition（Lemma 分解）
3. rules.md + aztec-researcher agent
4. review_count = 2

### Slide 6 效果总览 KPI
- 迭代 28/40 → 40/40；失败路线 11 → 13；verify_overall 0 → 0。
- 结论：过程显著变好，尚未跨过最终证明。

### Slide 7 尚未解决 + 关键洞察
- M1 幻觉带更长；M3 验证纪律停留在叙述；M4 双评审结果未被消费；M6 证明缺口未跨过。
- 关键洞察：**软约束（rules.md/skills）在上下文压缩后会被稀释 → 需要运行时强制的硬约束。**

### Slide 8 Lemma 4 攻坚（中期 Lemma 表）
| 子引理 | 内容 | 状态 |
|---|---|---|
| 4a | 张量结构 B_n = U⊗Uc + L⊗Lc + L⊗Uc − U⊗Lc | ✅ n≤5 |
| 4b | SNF(B_n) = (1^{n²}, 2, 4, …, 2^n) | ◐ 猜想 n≤5（卡点） |
| 4c | 环/Schur 归约 det(Schur) = (−1)^n 2^n | ✅ n=2..7 |
| Lemma 4 本体 | det B_n 递推 | ❌ 未闭合 |

### Slide 9 改造的局限
- 四项改进全是过程纪律，没有注入领域知识。缺四块：
  1. Aztec 领域知识
  2. 矩阵计算技能
  3. 路线级约束
  4. **答案密钥在磁盘上缺失**（plans/aztec_answer_key.md 与 verify_answer_key.py 均不存在 —— 已实测确认 ENOENT）

### Slide 10 今后方向（中期版）
- 方向1 注入领域知识（aztec-diamond-domain + matrix-invariant-computation 技能）
- 方向2 证明 SNF / 闭合 Schur
- 方向3 软约束 → 硬约束

---

## C. 新增内容：新路线（slide 10–12 素材，均来自 research_log 已记录事实）

### Slide 10 为什么换路线
- 中期结论：改造后 agent 过程变好但证明没跨过去；两个消元路线（two-level Schur、continuant）同点失败。
- 若按中期方向1"注入领域知识"，等于把答案思路喂给 agent —— 违背本项目根本目的（agent 必须自己解出）。
- 所以换路线：**mechanism-self-derivation 五步协议**——不给任何文献/先验/记忆重建，只给方法论：
  1. Step1 枚举 AZ(1..3) 全铺法（derive_step1_enumerate.py → derive_tilings_n123.json，16.5KB）
  2. Step2 结构数据（derive_step2_structure.py，rc=0）
  3. Step3 验收标准 C1–C6 + 假设家族 H1–H4（derive_step3_mechanism_search.py，rc=0）
  4. Step4 机制候选构造（derive_step4_mechanism.py 面板 A–G）
  5. Step5 验证门：穷举双射 n=1..3 + verify_correctness_computation + verify_correctness_logic

### Slide 11 执行实录（截至 2026-12-17 06:08Z，全部来自 agent 自己的 research_log 记录）
- **Step3 验收标准 C1–C6**（agent 自定）：
  - C1 良定义映射 Tilings(AZ(n))×{0,1}^{n+1} → Tilings(AZ(n+1))，n=1,2,3 穷举验证
  - C2 单射；C3 满射（等价于每个纤维恰 2^(n+1)，即 A(n+1)=2^(n+1)A(n)）
  - C4 规则对 n 一致、不逐 n 拟合；C5 出处仅限枚举数据（禁文献/网页/记忆重建）
  - C6 no data fit：计数吻合是必要不充分，须逐铺法核对
- **基线计数自校**（面板 B）：A(1..5) = 2, 8, 64, 1024, 32768；比值 = 2^(n+1) ✅
- **假设家族 H1–H4 全部被 agent 自己用穷举证伪**（这是本次汇报最大亮点：agent 学会了"提出假设→构造反例→记录 failed_path"）：
  - H1 2×2 块划分：n≥2 无划分（AZ(2) 有 12 格但只有 5 个完整 2×2 块）❌
  - H2 平移+2×2 块补全：三组 (n→n+1) 全部无解 ❌
  - H3 destroy–translate–fill 局部奇偶族：全部 (δ,S) 组合幸存者 = 0 ❌
  - H4 全体平移后补洞：|U| = 4(n+1) 但 #tilings(U) = 2 ≠ 2^(n+1) ❌
- **Step4 状态**：derive_step4_mechanism.py（14.7KB，面板 A–G）已写入并跑通（rc=0）；
  面板 I 边界环例程被 agent 自己标记为不可靠（cycle order 不可用）；
  后续记入 failed_path 的还有：无不相交 2×2 分解、full 块可重叠、sum_T 2^{f(T)} ≠ A(n+1)、n≤4 无强制多米诺。
- **诚实记录**：agent 明确写下"无任何 verify_* 调用，故当前无任何 verified conclusion"——验证纪律从叙述变成了实际行动。

### Slide 12 验证门结果（**占位，等 Step5**）
- 【占位 A】Step4 最终机制候选：__________（等 agent 在 Step4 收敛后自报）
- 【占位 B】穷举双射 n=1..3 结果：__________
- 【占位 C】verify_correctness_computation 结果：__________
- 【占位 D】verify_correctness_logic 结果：__________
- 【占位 E】verify_overall(scope=final) 是否调用 / 结论：__________
- 分支预案：通过 → 新路线成功叙事 + 用该机制重画 aztec_shuffling.png（todo 21）；不通过 → 作为 failed_path 记录进"局限"页，最终汇报以"过程纪律可量化改善 + 验证纪律落地"为核心结论。

---

## D. Slide 3 修正规范（中期遗留错误，等验证门后一并修）

- 位置1：build_midterm_ppt.py 第 111 行 "空出来的 **2^n** 个小方块各自补一张" → **2^(n+1)**。
- 位置2：第 132 行 "于是 A(n+1) = **2^n** · A(n)，而 A(1) = 2 ⇒ …" → **2^(n+1)**（A(1)=2 ⇒ A(2)=8 ✓）。
- 位置3：slide 3 "n 个 2×2 方块" 措辞 → **n+1 个**。
- 配图：aztec_shuffling.png 暂用旧图占位；**仅当验证门通过（todo 21）后用 agent 验证过的机制重画**，绝不按已知答案先改图。

## E. 答案密钥缺失问题（阻塞 todo 33）

- 计划文件 moonshine_improvement_plan.md 声称存在 plans/aztec_answer_key.md + plans/verify_answer_key.py（评阅人-only），但磁盘实测两个文件都 ENOENT。
- 处理：由我（非 agent 侧）补建，内容只用于 todo 33 的"对照答案密钥分析"和 todo 34 的最终对比报告；**绝不放进 moonshine-home，绝不以任何形式出现在 agent 的 workspace/rules/prompts 中**。
- 密钥内容基准（供补建时核对，来自已验证的计算记录）：A(n)=2^(n(n+1)/2)；A(1..5)=2,8,64,1024,32768；正确递推 A(n+1)=2^(n+1)·A(n)；|det B_n| = 2^(n(n+1)/2)（n=1..10 数值验证）。

## F. 待办联动

- 本骨架完成后，todo 4（准备1）即完成；后续：
  - todo 3：每 ~30min 轮询 Terminal 2 的 session-f2a321895b（provider_rounds.jsonl / turn_events.jsonl 尾部 + verify_* 检查 + 进程检查），死亡则按 session_restart_log.md 模板做基础设施重启（prompt 只含基础设施状态 + 协议重述 + 自审指示，零数学内容）。
  - Step5 有结果 → todo 5 审计 → 填 slide 12 占位 → todo 6/7 → todo 33/34。
