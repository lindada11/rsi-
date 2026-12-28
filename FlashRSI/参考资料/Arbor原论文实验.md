# Arbor 原论文实验与优化曲线

[返回 FlashRSI 调研报告](../%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md#64-arbor-自身的公开实验) · [FlashRSI 中的 Arbor 实现详解](Arbor%E7%AE%97%E6%B3%95%E8%AF%A6%E8%A7%A3.md)

## 为什么 FlashRSI 的曲线里没有 Arbor

FlashRSI 的公开对照研究在 Claude Code 和 MiniAgent 上评测了 12 种方法。官方项目页明确说明 Arbor 没有纳入这项研究。固定提交 `42d2a30d` 已注册 `arbor`，还提供 MiniAgent Target、Claude Code Worker、HotpotQA 的小样例，配置最多派发两次实验。现有对照表和历史运行归档均无这个组合的公开成绩。 [FlashRSI 项目结果页](https://ruc-nlpir.github.io/FlashRSI/project.html#results) · [样例配置](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/examples/quickstarts/arbor.yaml) · [历史实验索引](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/docs/experiments/index.md)

Arbor 的实测结果在其独立论文 *Toward Generalist Autonomous Research via Hypothesis-Tree Refinement* 中。论文用 Arbor 原版作为优化器和 Codex、Claude Code 对比，三者分别修改相同的初始工件。对 Harness 工程而言，工件分别是 Terminal-Bench 2.0 的 terminal-agent 和 BrowseComp 的最小搜索 Harness。论文把留出复核用于合并门槛，FlashRSI 移植则用 train 筛选、dev 采纳，最后才跑 test。下表沿用论文的 dev/test 命名。 [原论文任务定义 §5.1](https://arxiv.org/html/2606.11926v1#S5.SS1) · [实验设置 §5.2](https://arxiv.org/html/2606.11926v1#S5.SS2) · [FlashRSI 移植说明](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/docs/arbor.zh-CN.md)

## 六项自主优化实验及原论文曲线

**直接看[论文图 5 的六项优化曲线](https://arxiv.org/html/2606.11926v1#S5.F5)。** 每个任务一张小图。纵轴记录迄今最佳的 dev 增益，以 Arbor 在该任务的最终 dev 增益归一化。Arbor 为实线，Claude Code 为虚线。星标是论文给出的留出 test 成绩点。原论文曲线和下表来自作者实验，本次未重跑或估读坐标。 [图 5 所在的搜索成本章节](https://arxiv.org/html/2606.11926v1#S5.SS8) · [论文 PDF](https://arxiv.org/pdf/2606.11926)

以下为论文表 2 的留出测试值。训练步数和损失越低越好，其他指标越高越好。数据合成的 gap 是下游模型 `pass@4 − pass@1` 的均值，单位为百分点。 [论文表 2](https://arxiv.org/html/2606.11926v1#S5.T2)

| 类别 | 任务及指标 | 初始值 | Codex | Claude Code | Arbor |
|---|---|---:|---:|---:|---:|
| 模型训练 | Optimizer Design，训练步数 | 3325 | 3325 | 3287.5 | **3237.5** |
| 模型训练 | Architecture Design，验证损失 | 1.098 | 1.083 | 1.033 | **1.028** |
| Harness 工程 | Terminal-Bench 2.0，通过率 | 69.81% | 73.59% | 71.70% | **77.36%** |
| Harness 工程 | BrowseComp，准确率 | 45.33% | 50.00% | 53.33% | **67.67%** |
| 数据合成 | Search-Agent，gap（百分点） | 5.00 | 9.00 | 12.00 | **18.00** |
| 数据合成 | Math-Reasoning，gap（百分点） | 1.04 | 6.25 | 8.33 | **20.83** |

两项 Harness 工程里，Terminal-Bench 2.0 使用 36 道 dev、53 道 test，提升 **7.55 个百分点**。BrowseComp 使用 50 道 dev、300 道 test，提升 **22.34 个百分点**。公开节点统计分别是 **17 个总节点、7 个 dev 提升节点、3 个合并节点**，以及 **26、10、3**。总节点数包含假设树节点。一次 Coordinator 调度可能创建多个节点，默认预算是 20 次协调循环，三种优化器均有 48 小时墙钟上限。 [实验设置](https://arxiv.org/html/2606.11926v1#S5.SS2) · [节点统计表 5](https://arxiv.org/html/2606.11926v1#S5.T5)

BrowseComp 的研究过程也有独立图。早期尝试对候选答案做更严格的核验，随后发现正确答案往往只出现在少数检索轨迹中。最终改成跨独立轨迹汇集候选及证据。论文图 6 画出支撑这次假设转移的实验节点。 [BrowseComp 假设变化图](https://arxiv.org/html/2606.11926v1#S6.F6)

## 其他论文实验

| 实验 | 作者报告的结果 | 原文 |
|---|---|---|
| MLE-Bench Lite | Arbor 用 Gemini-3-Flash 获得 81.82% Any Medal，用 GPT-5.5 获得 86.36% Any Medal、77.27% Gold | [表 3](https://arxiv.org/html/2606.11926v1#S5.T3) |
| 更换优化器模型 | 保持协调器、评估预算、任务适配器，比较不同 backbone。作者报告 BrowseComp 上 Claude Opus 4.6 表现最好，MLE-Bench Lite 上 GPT-5.5 最好 | [图 3a](https://arxiv.org/html/2606.11926v1#S5.F3) |
| BrowseComp 冻结迁移 | 冻结优化后的搜索 Harness。HLE 从 25.50% 升到 31.50%，DeepSearchQA 从 61.00 ± 6.76% 升到 69.00 ± 6.41% | [图 3b](https://arxiv.org/html/2606.11926v1#S5.F3) |
| MLE-Bench Lite 消融 | Claude Opus 4.6 下，完整 Arbor、去掉假设树、关闭经验向上传播的 Any Medal 分别是 81.82%、63.64%、54.54% | [表 4](https://arxiv.org/html/2606.11926v1#S5.T4) |
| 搜索成本 | 六组已完成的成本日志中，Arbor 合计消耗 20.12M–43.19M tokens。按任务的预算与留出增益见图 4 | [图 4](https://arxiv.org/html/2606.11926v1#S5.F4) |
