---
title: RSI 项目调研：结合 404 篇文献综述的项目全景与证据分析
domain: agent-framework
subdomain: output-optimization
type: research
tags: [rsi, survey, harness, program-evolution, automated-research, model-self-improvement]
created: 2026-10-12
updated: 2026-10-12
sources:
  - raw/agent-framework/rsi-survey/2026-10-12/github-metadata.json
  - raw/agent-framework/rsi-survey/2026-10-12/manifest.json
  - raw/agent-framework/rsi-survey/2026-10-12/official-pages.json
  - raw/agent-framework/rsi-survey/2026-10-12/official-pages-extracted.txt
  - raw/agent-framework/rsi-survey/2026-10-12-survey-integration/manifest.json
  - raw/agent-framework/rsi-survey/2026-10-12-survey-integration/provided-media-review.pdf
  - raw/agent-framework/rsi-survey/2026-10-12-survey-integration/original-survey-excerpts.txt
  - raw/agent-framework/rsi-survey/2026-10-12-survey-integration/github-metadata.json
---

# RSI 项目调研：结合综述的代码演化、科研产物优化与模型自演进

> **面向当前 Agent RSI 框架目标，请优先看 [专项筛选与架构参考](agent-rsi-framework-selection-2026-10-12.md)。** 专项将 Beagle、Proteus、RRSI、Meta-Harness 列为首批框架/引擎参考，DGM、HyperAgents、ModularRSI 为算法与模块化参考；在线反馈交付需要时加入 Reef。本页保留为全景资料。

> 调研截点：2026-10-12。重点关注 GitHub 高关注度项目，以及大厂、高校和科研机构的公开工作。
>
> 已排除以 Skill 文档、提示词、上下文 playbook、经验记忆更新为主要优化对象的项目。保留可执行 Agent/Harness 代码演化、程序和科研产物优化、模型权重更新，以及改进机制自身演化。
>
> Star/Fork 为当日 GitHub REST API 快照；项目机制与开放状态依据官方 README、项目页和论文披露。本次没有运行项目或独立复现效果。“代码公开”不代表完整实验可一键复现。
>
> 本版结合用户提供的中文解读，并核对其所引原始综述 **Recursive Self-Improvement in AI: A Survey**（2026-09-30，DOI: 10.20944/preprints202609.2680.v1）。新增路线映射、遗漏项目与改进器证据分析；继续排除 Skill、提示词优化项目。

## 1. 核心结论

去掉 Skill 与提示词优化后，值得重点关注的项目可以沿三条工程主线和一条研究主线组织：

| 主线 | 主要项目 | 研究价值 |
|---|---|---|
| **Agent / Harness 可执行代码演化** | RRSI、Meta-Harness、DGM、HyperAgents、HGM、SICA | 改变 Agent 的执行逻辑、工具实现、控制流和上下文处理程序；研究候选隔离、评测和晋级 |
| **程序与科研产物优化** | OpenEvolve、ShinkaEvolve、autoresearch、Arbor、MLEvolve、SkyDiscover、AI Scientist | 搜索更好的算法、训练代码、实验方案和科研产物；研究线性、树、图、种群等搜索组织方式 |
| **模型与训练过程自演进** | SEAL、Absolute Zero、R-Zero、Agent0、AgentEvolver、OpenRSI、MASS、DiscoRL | 让执行经验、自生成任务或搜索轨迹进入训练，产生持久的模型权重或学习算法变化 |
| **改进机制自身的演化** | STOP、HyperAgents、Bilevel Autoresearch、Dream-RSI、AIDE² | 检验系统是否能改善“如何产生下一次改进”；各项目实现范围和证据强度不同 |

**工程调研优先读 RRSI、Meta-Harness、OpenEvolve、ShinkaEvolve；递归机制优先读 STOP、DGM、HyperAgents，再对照 Bilevel Autoresearch；模型方向优先读 SEAL、Absolute Zero 和 OpenRSI。** ADAS 补充“自动设计 Agent”的重要前序路线；Metaⁿ 作为固定元操作下递归代码构建的边界案例单列。Dream-RSI 与 AIDE² 值得跟踪，但需将方法披露与完整代码开放区分。

目前不宜把这些项目合并理解为一个已经成熟的“通用 RSI 产品”：它们的候选对象、评测协议、训练依赖和递归程度差别很大。

结合综述后，判断重点进一步明确：**任务得分变好、既有能力保留下来、改进器更擅长产生后继系统，是三种需要分别验证的结论。** 代码可编辑证明了修改空间，持续上涨的历史最佳分数证明了某种搜索收益，两者都不能单独证明改进器已经变强。依据：原综述 §3.4、§7.4–7.6、Figure 7–8、Table 7。

## 2. 调研范围与判断标准

### 2.1 本文保留什么

- **代码级改进**：Agent 能修改可执行代码，变化经过运行、验证和选择，进入下一版本。
- **产物级改进**：围绕算法、Kernel、训练程序或研究实验进行可测量的迭代优化。
- **模型级改进**：经验、生成数据或反馈导致模型权重更新，更新后的模型参与后续任务或训练。
- **元层改进**：探索策略、修改程序或负责改进的 Agent 自身也能被优化。

项目包含提示词或 `SKILL.md` 不自动构成排除条件。例如 CUDA-Agent 的交付物包含工作流程说明，但本文关注其 CUDA 程序验证环境和 Agentic RL 方法；Meta-Harness 也会改变上下文，但优化对象是可执行 Harness 程序。

### 2.2 本文使用的递归程度描述

| 描述 | 判断依据 |
|---|---|
| **产物优化** | 目标程序或实验产物变好，但优化器本身没有明确更新 |
| **系统自改进** | Agent/Harness 本身更新，更新后的系统参与后续执行 |
| **模型自演进** | 模型权重或训练数据生成策略更新，形成多轮训练反馈 |
| **元层自改进** | 产生改进的机制本身可改变，并有相应实验或实现披露 |

这些描述是本文的分析口径，不是各论文共同采用的正式等级。固定优化器反复改代码、模型自主训练后继模型、改进者改进自身，是不同的问题；不能仅因存在迭代循环就认定严格 RSI 已实现。

### 2.3 综述来源与适用边界

用户提供的 [中文解读 PDF](../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%9C%80%E6%96%B0%EF%BC%8158%E9%A1%B5RSI%E7%BB%BC%E8%BF%B0%EF%BC%8C%E7%B3%BB%E7%BB%9F%E6%A2%B3%E7%90%86AI%E8%87%AA%E6%88%91%E8%BF%9B%E5%8C%96%E7%9A%84%E6%8A%80%E6%9C%AF%E5%85%A8%E6%99%AF.pdf) 实际为 **11 页媒体文章导出件**，发表于 2026-10-08；标题中的“58 页”指其所引英文论文。文章文末提供原文下载地址，本次已沿链接核对 [原始综述](https://www.preprints.org/manuscript/202609.2680) 与相关章节。

| 信息 | 核对结果 |
|---|---|
| 原始标题 | Recursive Self-Improvement in AI: A Survey |
| 作者与机构 | Hao Wu 等，作者来自清华、北大、CMU、Berkeley、复旦、上海 AI Lab 等多家机构 |
| 版本 | 2026-09-30 发布的 v1 预印本；原页面明确标注尚未经同行评审 |
| 页数 | 下载件共 58 页，含平台封面；论文正文及参考文献页码共 57 页 |
| 文献规模 | 404 项去重后的参考文献，并非 404 个都已实现 RSI 的项目 |
| 检索截点 | 主要覆盖截至 2026-09-12 的近期工作；9 月 20 日补充的是历史文献，不代表近期检索延长 |
| 综述方法 | 叙述性综述；不同文献的全文审阅深度不同，不是对所有工作做统一复现或元分析 |

因此，本报告以综述补充机制和证据框架，以 10 月 12 日官方仓库快照补充工程状态。RRSI、Dream-RSI、MASS 等包含检索截点之后的公开工作，不能因为它们没有出现在综述的代表样本中就认定价值或证据不足。来源：原综述 §2.2、Figure 4。

### 2.4 将综述的六条研究路线映射到本次筛选范围

综述 Figure 4 按六条研究路线组织代表工作；本文将其与工程优化对象交叉对应，而不是将六条路线当作能力等级。

| 综述研究路线 | 本轮处理 | 保留的项目或研究对象 |
|---|---|---|
| 数据与训练 | 保留 | SEAL、Absolute Zero、Agent0、OpenRSI、MASS；STaR、ReST 等作为历史背景 |
| 任务与课程 | 补强 | R-Zero、AgentGym / AgentEvol、AgentEvolver；与训练路线交叉 |
| 记忆与技能 | 排除重点项目 | 按用户要求，不恢复 Voyager、ExpeL、A-MEM、ACE 等推荐 |
| 代码与工作流 | 保留可执行程序优化 | ADAS、DGM、Meta-Harness、RRSI；不恢复 DSPy、GEPA、OPRO 等文本参数优化项目 |
| 反馈与判官 | 补充训练型评估器 | Self-Taught Evaluators、Self-Rewarding、Meta-Rewarding；区分 Judge 权重训练与 Judge 提示词修改 |
| 元层改进 | 优先研究 | STOP、HyperAgents、Bilevel Autoresearch；Metaⁿ 作为固定元操作案例，Dream-RSI / AIDE² 为近期补充 |

综述另外区分两类工程目标：**设计新的 AI 基础设施**，以及**修复和优化现有系统**。前者例如 ADAS 设计 Agent、ASI-Arch 发现架构；后者例如 DGM 改进已有 Agent、RRSI 优化已有 Harness。两个目标可使用同样的搜索操作，也可出现在同一系统中，不能据此区分谁“更递归”。来源：原综述 §4.1、§5–6。

### 2.5 用“求解器状态”和“改进器状态”重新描述项目

原综述 §3.3 将跨轮保留的状态写作 `X_t = (S_t, I_t)`：`S_t` 支持完成任务，`I_t` 负责产生或选择后续更新。两种角色可以共享代码和权重，不要求工程上一定是两个 Agent。

本文据此为项目增加五个问题：

| 问题 | 需要具体说明的内容 |
|---|---|
| **改什么** | 外部程序、执行 Harness、模型权重、生成课程、Judge，还是改进器代码 |
| **靠什么反馈** | 编译与测试、真实环境结果、训练验证集、模型打分或人工判断；反馈用于提案、训练还是晋级 |
| **保留什么** | 哪个代码版本、checkpoint、实验档案或搜索策略进入下一轮；跨任务或重新启动是否仍生效 |
| **什么保持固定** | 基础模型、任务目标、父代选择、外层调度、独立评测与资源规则 |
| **证据验证到哪一步** | 任务增益、跨轮保留、改进器增益；分别使用什么对照和预算 |

例如 OpenEvolve 默认主要改变外部程序，DGM 改变共享的任务/自修改 Agent 代码，HyperAgents 允许专门的 Meta Agent 改变；这些配置的反馈路径不同，不能只凭“都在写代码”归为同一种 RSI。

## 3. GitHub 高关注度项目清单

以下为筛选后的主要项目，按 Star 排序；不是整个领域的穷尽排名。Star 表示累计关注度，不表示近期增速或生产成熟度。

| 项目 / 官方仓库 | Star | Fork | 优化对象 | 本文定位 |
|---|---:|---:|---|---|
| [autoresearch](https://github.com/karpathy/autoresearch) | 97,705 | 13,572 | 模型训练代码、架构与超参数 | 自动研究 / 产物优化 |
| [AI Scientist](https://github.com/SakanaAI/AI-Scientist) | 14,697 | 2,058 | 研究想法、实验、论文 | 科研流程自动化 |
| [OpenEvolve](https://github.com/algorithmicsuperintelligence/openevolve) | 7,527 | 1,182 | 程序与算法 | 程序演化框架 |
| [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | 7,300 | 998 | 研究假设、实验树、论文 | 开放式研究 / 产物优化 |
| [HyperAgents](https://github.com/facebookresearch/HyperAgents) | 2,792 | 364 | Task Agent 与 Meta Agent 代码 | 元层自改进 |
| [Darwin Gödel Machine](https://github.com/jennyzzt/dgm) | 2,407 | 451 | 编码 Agent 自身代码 | 系统自改进 |
| [Absolute Zero Reasoner](https://github.com/LeapLabTHU/Absolute-Zero-Reasoner) | 1,915 | 300 | 自生成任务、求解策略、模型权重 | 模型自演进 |
| [SEAL](https://github.com/Continual-Intelligence/SEAL) | 1,871 | 326 | 自适应数据、更新指令、模型权重 | 模型自演进 |
| [Meta-Harness](https://github.com/stanford-iris-lab/meta-harness) | 1,650 | 164 | 完整任务专用 Harness 程序 | Harness 搜索 |
| [ADAS](https://github.com/ShengranHu/ADAS) | 1,645 | 240 | Agent 程序、系统架构 | 固定 Meta Agent 的自动设计 |
| [AgentEvolver](https://github.com/modelscope/AgentEvolver) | 1,577 | 173 | 任务生成、探索轨迹、模型策略 | 自演进训练框架 |
| [AIDE](https://github.com/WecoAI/aideml) | 1,568 | 236 | 机器学习工程方案与代码 | 自动 MLE；不是 AIDE² 开源证明 |
| [RRSI](https://github.com/google-research/rrsi) | 1,457 | 141 | Harness 代码与组件 | 带搜索约束的系统改进 |
| [ShinkaEvolve](https://github.com/SakanaAI/ShinkaEvolve) | 1,442 | 290 | 科学计算程序与算法 | 程序种群演化 |
| [rStar](https://github.com/microsoft/rStar) | 1,430 | 133 | 推理搜索、训练数据及模型能力 | 模型自演进相关工作 |
| [Dream-RSI](https://github.com/zhengkid/Dream-RSI) | 1,415 | 124 | 搜索过程的探索策略 | 元层自改进；完整代码待发布 |
| [CUDA-Agent](https://github.com/BytedTsinghua-SIA/CUDA-Agent) | 1,342 | 140 | CUDA Kernel 及生成模型能力 | 专项产物优化 / 模型训练 |
| [Agent0](https://github.com/aiming-lab/Agent0) | 1,275 | 149 | 课程生成、工具求解、模型权重 | 模型与课程共同演进 |
| [ASI-Arch](https://github.com/GAIR-NLP/ASI-Arch) | 1,193 | 219 | 模型架构，尤其线性注意力 | 自动架构发现 |
| [FunSearch](https://github.com/google-deepmind/funsearch) | 1,132 | 183 | 数学与算法程序 | 程序演化前序工作 |
| [Arbor](https://github.com/RUC-NLPIR/Arbor) | 1,106 | 128 | 研究假设、实验方案、代码 | 假设树组织的自主研究 |

较小但机制值得研究的项目：

| 项目 | Star | 主要关注点 |
|---|---:|---|
| [R-Zero](https://github.com/Chengsong-Huang/R-Zero) | 857 | Challenger 与 Solver 共同训练，任务难度随模型能力变化 |
| [AgentGym](https://github.com/WooooDyy/AgentGym) | 850 | 多环境平台、轨迹数据、评测与 AgentEvol 自演进算法；须分别评价平台和训练机制 |
| [OpenRSI](https://github.com/FrontisAI/OpenRSI) | 802 | OpenMLE 环境、演化搜索、训练与 Frontis-MA1 模型共同组成 AI4AI 研究栈 |
| [DiscoRL](https://github.com/google-deepmind/disco_rl) | 739 | 自动发现强化学习算法，研究学习机制本身 |
| [SkyDiscover](https://github.com/skydiscover-ai/skydiscover) | 709 | 自适应程序优化，以及端到端系统发现 |
| [MLEvolve](https://github.com/InternScience/MLEvolve) | 448 | 渐进式图搜索结合实验经验，自动设计和优化机器学习算法 |
| [Huxley-Gödel Machine](https://github.com/metauto-ai/HGM) | 438 | 估计整个后代子树的潜力，选择继续展开的自修改谱系 |
| [SICA](https://github.com/MaximeRobeyns/self_improving_coding_agent) | 406 | 评测当前 Agent、归档结果、让 Agent 修改自己的代码、再次评测 |
| [Gödel Agent](https://github.com/Arvid-pku/Godel_Agent) | 232 | 自引用、自修改、任务评估与动态代码替换 |
| [Bilevel Autoresearch](https://github.com/EdwardOptimization/Bilevel-Autoresearch) | 207 | 外层读取内层代码和轨迹，生成并注入新的搜索机制 |
| [MASS](https://github.com/SakanaAI/mass) | 72 | 多 Agent 工作流搜索与模型后训练交替进行 |
| [STOP](https://github.com/microsoft/stop) | 55 | 程序改进器应用于自己的代码，以下游改进效用评价改进器 |
| [Metaⁿ](https://github.com/minnesotanlp/meta-n) | 34 | 固定元操作 Ω，从代码和轨迹构建可执行辅助层；作为边界案例 |

元数据原始快照见 github-metadata.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。OpenEvolve 当前仓库位于 `algorithmicsuperintelligence/openevolve`，早期资料可能仍引用 `codelion/openevolve`。

本轮新增项目的元数据另存于 综述补充快照（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。STOP 的 Star 较少，但其直接研究改进器自修改，研究优先级不能仅由热度决定。

## 4. 重点机制分析

### 4.1 RRSI：约束演化过程，改进可执行 Harness

**发布方：Google Research。** 基础模型冻结，系统修改外围 Harness 的代码与组件。重点不是限制只能改某个提示词，而是在开放修改空间中约束搜索过程：控制单个候选的修改数量、记录已被证伪的假设、筛查基准特定逻辑、考虑评测噪声与推理成本，并删除不再有效的组件。

候选在独立 Git worktree 中生成和评估，通过选择后进入当前版本；不同领域通过 Domain adapter 接入。公开实例覆盖终端任务、文档工作和工程设计。

**最值得借鉴的是候选生命周期与证据协议**：每次修改绑定假设、差异、评分、成本和接受结论。其改进对象主要是被优化的 Harness，不能自动推导为整个外层优化器也持续自我升级。

开放状态：核心代码、领域适配器、运行命令和测试已公开；完整实验仍依赖各基准环境。[官方仓库](https://github.com/google-research/rrsi) · [论文](https://arxiv.org/abs/2609.24972)

### 4.2 Meta-Harness：将整个任务专用执行程序作为候选

**发布方：Stanford IRIS 等研究团队。** 优化固定模型周围的可执行代码，包括存储什么、检索什么、何时显示信息以及如何组织执行。与纯文本参数优化相比，候选的表达空间覆盖实际程序逻辑。

提案 Agent 读取历史候选、分数和执行材料，提出新的 Harness，再通过评测反馈继续搜索。仓库包含文本分类记忆系统和 Terminal-Bench scaffold 演化参考实验；最终 Terminal-Bench Harness 另有产物仓库。

**适合研究通用外循环如何接入领域专用 Harness。** 它与 RRSI 形成互补：Meta-Harness 展示程序级搜索空间，RRSI 更强调搜索纪律与泛化约束。作者注明公开版本经过整理，验证范围主要是能够运行，因此仍需按目标领域补充验证。[官方仓库](https://github.com/stanford-iris-lab/meta-harness) · [论文](https://arxiv.org/abs/2603.28052)

### 4.3 DGM、HGM 与 SICA：Agent 修改自己的代码

**DGM** 让编码 Agent 修改自己的代码，并通过编码基准验证变化。系统保留多个历史版本，允许从历史分支继续产生后代，使暂时不占优的候选也可能成为后续改进的起点。改进编码能力可以同时帮助完成下一次自修改，这是其递归关联的核心。[仓库](https://github.com/jennyzzt/dgm) · [Sakana 官方介绍](https://sakana.ai/dgm/)

**HGM** 在这一方向上进一步关注如何选择演化谱系：不仅看单个候选当下表现，还估计整个后代子树的潜力。适合研究如何给不同自修改分支分配预算。[仓库](https://github.com/metauto-ai/HGM)

**SICA** 提供更直观的最小循环：评测当前版本 → 归档 → 当前 Agent 在自身代码库上实现改进 → 重新评测。适合先理解自修改机制，再研究种群和谱系搜索。[仓库](https://github.com/MaximeRobeyns/self_improving_coding_agent)

这些工作展示的是受评测约束的代码自改进实验；性能随轮次提升，不等于已经证明无界、持续加速的能力增长。综述 Table 5、Table 7 特别注明 **DGM 的外层 driver 保持固定**，任务执行与自修改共享 Agent 角色；其部分总体评估还包含搜索阶段任务，因此不能将所有分数解释为完全独立的测试结果。

### 4.4 HyperAgents：把负责改进的 Meta Agent 也放入可编辑程序

**发布方：Meta 等研究者。** HyperAgents 包含执行任务的 Task Agent，以及修改 Task Agent 和自身的 Meta Agent。其区别在于，元层修改过程本身也可以改变。

这使研究问题从“怎样搜索更好的 Agent”推进到“怎样搜索更好的 Agent 改进过程”。官方披露在编码、论文评审、机器人奖励设计和数学解答评分等领域进行实验，并研究元层改进的跨领域迁移。

**它是本清单中研究严格递归机制的优先项目。** 阅读时应区分：元层代码确实可编辑、修改经过任务评估、改进效率持续提高，是三个不同强度的结论。[官方仓库](https://github.com/facebookresearch/HyperAgents) · [Meta 官方说明](https://ai.meta.com/research/publications/hyperagents/)

结合原综述 §6.5、§7.6，应进一步限定：主实验中父代选择仍由手工设计机制承担；跨领域迁移同时带入了演化后的 Task Agent 与 Meta Agent，不能完全隔离 Meta Agent 的贡献。综述还指出，部分与 DGM 变体的比较未达到原论文声明的统计显著阈值。它提供有价值的元层转移实验，不代表所有外层机制均已自主改进，或已排除起点状态差异。

### 4.5 OpenEvolve 与 ShinkaEvolve：可直接研究的程序演化引擎

两者均围绕“程序变体 → 执行评分 → 选择 → 再变异”组织搜索，主要更新外部程序，基础 LLM 通常不变。

| 维度 | OpenEvolve | ShinkaEvolve |
|---|---|---|
| 发布方 | 社区 / Algorithmic Superintelligence | Sakana AI |
| 主要对象 | 可由评估器评分的程序与算法 | 科学代码与算法 |
| 重点机制 | 程序历史库、多岛演化、多目标选择 | 程序种群、LLM 变异、样本效率 |
| 工程入口 | Python 包、评估器、配置和多类示例 | Python 包、统一 Runner、CLI 与文档 |
| 优先研究内容 | 领域评估器如何接入通用搜索循环 | 如何减少昂贵评估下的无效变异 |

**如果目标是构建程序产物优化能力，这两者比从完整科研 Agent 入手更直接。** 它们通常属于程序演化；只有将搜索器或改进程序本身作为目标并验证反馈，才进一步触及元层 RSI。[OpenEvolve](https://github.com/algorithmicsuperintelligence/openevolve) · [ShinkaEvolve](https://github.com/SakanaAI/ShinkaEvolve)

### 4.6 autoresearch、Arbor 与 MLEvolve：自主实验的三种组织方式

| 项目 | 搜索组织 | 核心反馈 | 值得研究的内容 |
|---|---|---|---|
| autoresearch | 默认沿当前保留版本继续迭代 | 固定训练时间下的验证指标 | 小而清楚的实验预算、指标和保留/丢弃规则 |
| Arbor | 假设树、协调器与执行器 | 实验结果对研究假设的支持程度 | 研究方向与实验实现分离，保留多条探索路线 |
| MLEvolve | 渐进式图搜索与经验利用 | 机器学习任务执行和评测结果 | 跨分支借鉴、历史实验经验、搜索预算分配 |

autoresearch 默认由人维护研究指令 `program.md`，Agent 修改 `train.py`，在固定五分钟训练预算内比较 `val_bpb`。因此，默认实现主要是训练程序自动研究；训练程序内部运行权重更新，不等于外层研究 Agent 已经自主更新自己的模型。

Arbor 和 MLEvolve 更适合长时间、多方向的实验探索。选择时应依据目标是否需要保留竞争假设、跨分支组合方案，以及评测成本，而非默认认为树或图一定优于简单迭代。[autoresearch](https://github.com/karpathy/autoresearch) · [Arbor](https://github.com/RUC-NLPIR/Arbor) · [MLEvolve](https://github.com/InternScience/MLEvolve)

### 4.7 SEAL、Absolute Zero 与 Agent0：从反馈进入模型权重

**SEAL（MIT CSAIL）** 训练模型生成 self-edit：针对输入构造微调数据和更新指令，执行更新后，以任务表现作为外层学习信号。它同时关注“学到什么”和“怎样准备自己的学习材料”。[官方仓库](https://github.com/Continual-Intelligence/SEAL)

**Absolute Zero Reasoner（清华 LeapLab 等）** 通过自生成、可执行验证的任务组织推理训练。重点在于任务提出、验证和模型求解形成反馈，减少对外部人工构造任务数据的依赖；已有预训练模型和执行环境仍是重要前提。[官方仓库](https://github.com/LeapLabTHU/Absolute-Zero-Reasoner)

**Agent0（UNC、Salesforce Research、Stanford）** 采用课程 Agent 和执行 Agent 的共同演进，结合工具执行和模型训练；其多模态扩展进一步研究求解与验证角色。[官方仓库](https://github.com/aiming-lab/Agent0)

三者适合 Model 优化方向，候选应包含训练数据、策略 checkpoint、更新配置和评测证据，不能直接复用代码演化中“一个文件差异就是一个候选”的假设。

### 4.8 OpenRSI 与 MASS：将搜索和模型训练连接起来

**OpenRSI（FrontisAI）** 发布 OpenMLE-Gym、OpenMLE-RL、OpenMLE-Evo，以及 Frontis-MA1 模型和相关数据。Draft、Improve、Debug、Crossover 等程序演化操作同时用于训练和推理搜索，目标是让研究经验进入改进者模型。官方将其定位为面向 RSI 的有界研究栈，没有声称通用递归自我改进已解决。[官方仓库](https://github.com/FrontisAI/OpenRSI)

**MASS（Sakana AI 等，2026-10-08 提交论文）** 交替进行多 Agent 工作流搜索和后训练：冻结权重时寻找更好的工作流，收集选中流程的轨迹进行模型训练，再以更新后的模型启动下一轮。它保留在本文，是因为核心闭环包含模型权重更新，而非 Skill 文档优化。[论文](https://arxiv.org/abs/2610.12176) · [官方仓库](https://github.com/SakanaAI/mass)

MASS 的公开结果同时显示科研任务改善和部分软件工程基准回退；不同任务的收益不能合并表述为全面提升。仓库也注明部分完整评测适配器及论文实验未包含，当前实现与论文算法存在差异。它适合跟踪混合闭环，尚不适合作为成熟通用方案。

### 4.9 综述补充的代码与元层项目

**STOP：直接把程序改进器作为优化对象。** Microsoft Research 的种子改进器接受程序和效用函数，调用冻结的 LLM 提出候选；再将该改进器自身作为待优化程序。评价关键不是其代码是否看起来更复杂，而是它能否在下游任务上产生更好的程序。原综述 Table 7 总结其未见实例、重复运行和跨效用设置的测试，同时指出较弱模型配置可能退化。适合与 DGM、HyperAgents 对照阅读。[官方仓库](https://github.com/microsoft/stop) · [原论文](https://arxiv.org/abs/2310.02304)

**ADAS：自动设计 Agent，不等于 Meta Agent 自改进。** UBC / Vector Institute 团队的 Meta Agent Search 用代码表达候选 Agent，结合历史档案生成新架构。综述将其作为独立验证/测试、Agent 迁移的重要实例，同时明确外层 Meta Agent 固定。应保留在“代码级自动设计”方向，不能因名称中包含 Meta 就归入已验证的改进器自改进。[官方仓库](https://github.com/ShengranHu/ADAS) · [原论文](https://arxiv.org/abs/2408.08435)

**Bilevel Autoresearch：外层改内层搜索机制。** 独立研究者发布的双层流程，读取内层实验轨迹，生成可注入的 Python 搜索机制。原论文 v2 §5.4 明确：每组仅三次重复、单一 GPT 预训练任务，外层消耗额外推理和墙钟预算。实验支持一次“外层改善内层”的机制探索；将发现的机制反馈到外层自身仍是后续目标。不能将报告的五倍指标改善理解为总成本归一后的五倍研究效率。[官方仓库](https://github.com/EdwardOptimization/Bilevel-Autoresearch) · [原论文](https://arxiv.org/html/2603.23420v2)

**Metaⁿ：元操作固定，递归对象是输入与生成代码层。** Ω 读取底层代码和轨迹，构建 `pre_process` 与 `code_library` 等可执行辅助层；Ω 的实现保持固定。本文只将其代码构建配置作为边界案例保留，不将提示词任务或技能积累纳回推荐范围。更多层数、更多候选和更多评估也会增加计算量，需分别控制；综述强调 archive-best 与最佳单条链可能给出不同排序。[官方仓库](https://github.com/minnesotanlp/meta-n) · [原论文](https://arxiv.org/abs/2608.24735)

### 4.10 综述补充的课程与反馈项目

**R-Zero** 通过 Challenger–Solver 共同演进生成处于能力边界的任务，使用模型共识等信号组织训练。它补充了本报告原先偏少的“任务与课程”路线；伪标签可靠性和多轮退化仍应独立评测。[官方仓库](https://github.com/Chengsong-Huang/R-Zero)

**AgentGym / AgentEvol** 是复旦团队的多环境平台及演进算法，公开环境、数据、评测和模型材料。平台本身提供反馈和训练条件，AgentEvol 才是其中的更新机制；使用平台不能自动证明 RSI。[官方仓库](https://github.com/WooooDyy/AgentGym) · [团队项目页](https://agentgym.github.io/)

**AgentEvolver** 是 ModelScope 发布的训练框架，将自主出题、经验指导探索和长轨迹信用分配连接到策略训练。保留理由是其主要闭环包含任务生成与模型训练；仍需区分经验管理组件和最终权重学习的各自贡献。[官方仓库](https://github.com/modelscope/AgentEvolver)

**反馈与评估器训练也是本轮应补充的一支。** Self-Rewarding 使用模型反馈形成训练信号，Meta-Rewarding 进一步对判断行为产生反馈；二者研究的是模型训练，不是提示词优化。Meta 的 Self-Taught Evaluators 还公开了合成判断数据、SFT/DPO 配置、模型及评估脚本，官方代码位于 RAM 的子目录。[Self-Rewarding 论文](https://arxiv.org/abs/2401.10020) · [Meta-Rewarding 论文](https://arxiv.org/abs/2407.19594) · [Self-Taught Evaluators 官方材料](https://github.com/facebookresearch/RAM/tree/main/projects/self_taught_evaluator)

RAM 仓库整体为 **393 stars**，不能视为 Self-Taught Evaluators 子项目独立热度。评估器在固定候选池上判断更准，也不自动证明其反馈能持续训练出更好的后继系统；必须另用外部任务标准验证，不能让修改后的内部奖励同时定义“进步”。

## 5. 大厂与机构发布全景

| 机构 / 团队 | 主要项目 | 公开内容与定位 | 关注建议 |
|---|---|---|---|
| **Google Research** | RRSI | 核心代码、领域适配与 Harness 演化流程 | 优先研究泛化、成本和晋级规则 |
| **Google DeepMind** | AlphaEvolve、FunSearch、DiscoRL | AlphaEvolve 公开论文及结果材料；FunSearch、DiscoRL 有研究代码 | 分别研究程序演化、算法发现和学习算法优化 |
| **Google / DeepMind / UMD / UVA** | Dream-RSI | 论文、项目页与交互展示；完整代码、发现程序和复现脚本仍待发布 | 跟踪探索策略自改进，暂不按完整开放引擎评估 |
| **Meta** | HyperAgents、Self-Taught Evaluators、AIRA-dojo | 分别覆盖可修改元层、评估器模型训练、研究 Agent 开发评测 | 区分改进器、训练型 Judge 与评测基础设施 |
| **Microsoft Research** | STOP、rStar | 前者直接研究程序改进器自修改；后者涉及推理搜索与自演进训练 | 补充低 Star 但机制重要的 STOP；本轮排除 SkillOpt |
| **Sakana AI** | DGM、ShinkaEvolve、AI Scientist/v2、MASS | 覆盖 Agent 代码演化、程序演化、科研流程和模型/工作流混合循环 | 公开路线最丰富的团队之一，需分项目判断递归程度 |
| **字节跳动 / 清华** | CUDA-Agent | 当前 README 重点承诺数据集、Agent 工作区及环境；不能据此认定完整 RL 训练流水线已公开 | 关注正确性验证和真实性能评测 |
| **腾讯混元** | Hyra | 结果仓库发布科学、数学、工程和 AI4AI 产物，部分有复现脚本 | 作为机构实践和结果证据，不视为完整 Agent 引擎 |
| **腾讯** | VideoHarness-RSI | 长视频 VLM 外围可执行上下文构建程序的搜索与复现材料 | 领域化 Harness 演化案例 |
| **Stanford IRIS 等** | Meta-Harness | 可复用搜索流程与两个参考实验 | 优先研究代码级 Harness 候选和接口 |
| **MIT CSAIL** | SEAL | 数据、代码、文档与模型自适应实验 | 优先研究模型生成自身更新材料 |
| **清华 LeapLab 等** | Absolute Zero | 模型自生成任务与执行反馈训练 | 研究可验证课程和自训练 |
| **UBC / Vector Institute 等** | ADAS | Meta Agent Search 生成可执行 Agent 设计 | 自动设计的重要前序，外层 Meta Agent 固定 |
| **复旦大学** | AgentGym / AgentEvol | 多环境平台、任务、轨迹、模型和演进算法 | 分开比较环境基础设施与模型更新机制 |
| **ModelScope / 魔搭** | AgentEvolver | 自主出题、探索和信用分配组成的策略训练框架 | 关注课程到权重更新的闭环 |
| **Minnesota NLP 等** | Metaⁿ | 固定 Ω 下生成辅助代码层与递归策略链 | 作为递归条件化边界案例，不等同于修改 Ω |
| **上海人工智能实验室** | MLEvolve | 机器学习算法发现与优化系统 | 研究图搜索和实验经验复用 |
| **UC Berkeley** | SkyDiscover | 自适应程序优化和端到端系统发现框架 | 对比固定搜索与可演进搜索策略 |
| **人大 RUC-NLPIR 等** | Arbor | 基于假设树的自主研究框架 | 研究长周期、多方向实验管理 |
| **Weco AI** | AIDE、AIDE² | AIDE 有开源仓库；AIDE² 有独立论文和官方实验披露 | 不把旧 AIDE 仓库当作完整 AIDE² 的开放实现 |
| **独立研究者** | Bilevel Autoresearch | 已公开内外层代码和实验材料 | 检查新增外层成本，避免将内层迭代数视为总成本相同 |

### 5.1 AlphaEvolve：结果仓库不等于系统源码

AlphaEvolve 结合 Gemini、自动评估和演化搜索，针对算法、数学与计算基础设施优化。官方说明它也被用于 AI 训练基础设施，这体现 AI 辅助 AI 开发，但仍需与自主训练后继模型的完整闭环区分。[官方发布](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/)

其 [alphaevolve_results](https://github.com/google-deepmind/alphaevolve_results) 仓库在调研时为 **302 stars**，主要承载结果材料。OpenEvolve 是独立社区实现，不能替代对 Google 官方完整引擎开放状态的判断。

### 5.2 Dream-RSI 与 AIDE²：重点研究效率如何改善

Dream-RSI 将历史发现树转换为可回放模拟器，在历史记录中比较不同分支选择、并行分组和停止策略，再把改进的探索策略部署回在线发现过程。其反馈重点是搜索效率，底层编码 Agent 保持不变。历史回放依赖已记录的搜索空间，对未出现分支的收益仍需真实在线实验验证。[官方仓库](https://github.com/zhengkid/Dream-RSI) · [项目页](https://dream-rsi.com/)

AIDE² 由外层研究 Agent 优化内层研究 Agent，披露固定预算下的多轮改进、跨任务测试和研究效率分析。Weco 官方同时明确：更高阶的“改进后的 Agent 成为更好外层改进者”的证据尚不充分，不能将其表述为已实现自我加速。[官方技术文章](https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement) · [论文](https://arxiv.org/abs/2609.26457)

### 5.3 OpenAI 与 Anthropic：公开研发测量和评测与 RSI 引擎分开看

OpenAI 的 [MLE-bench](https://github.com/openai/mle-bench)（约 1.8k stars）和包含 PaperBench 的 [Frontier Evals](https://github.com/openai/frontier-evals)（约 1.3k stars）可用于评估机器学习工程、论文复现等能力，属于评测基础设施。Anthropic 公开了 [内部 AI 研发自动化的测量方法与结果](https://www.anthropic.com/institute/measuring-pace-of-ai-development)。

本次资料核查未找到可直接等同于上述完整开放 RSI 引擎的两家公司官方项目；这一结论仅描述本次检索到的公开材料，不评价其内部研发进度。

## 6. 工程对比与调研优先级

### 6.1 如何按目标选择

| 目标 | 第一优先 | 第二优先 | 选择依据 |
|---|---|---|---|
| 自动改进 Agent / Harness 代码 | **RRSI、Meta-Harness** | DGM、HGM | 前者适合接入领域执行程序；后者重点研究自修改与历史谱系 |
| 搜索更好的程序与算法 | **OpenEvolve、ShinkaEvolve** | SkyDiscover、FunSearch | 有明确程序对象和可执行评估器，便于比较搜索效率 |
| 建立自动训练实验循环 | **autoresearch** | Arbor、MLEvolve、ASI-Arch | 从小预算实验扩展到假设树、图搜索和架构发现 |
| 自动完成科研产物 | **AI Scientist-v2** | Arbor、AI Scientist-v1 | 关注实验到报告/论文的完整流程及验证，而非仅看文本生成 |
| 将经验转成模型能力 | **SEAL、Absolute Zero、OpenRSI** | Agent0、MASS | 需要跟踪数据、训练配置和 checkpoint，成本高于代码/产物优化 |
| 研究改进机制自身演化 | **STOP、HyperAgents** | DGM、Bilevel Autoresearch、Dream-RSI、AIDE² | 判断元层是否可修改，以及更新是否提升后续改进效率 |
| 自动设计 Agent 程序 | **ADAS、Meta-Harness** | HyperAgents | 将候选程序的设计收益与外层改进者收益分开测试 |
| 自生成课程与反馈训练 | **Absolute Zero、R-Zero、AgentEvolver** | AgentGym、Self-Taught Evaluators | 区分数据/环境、Judge 和 Solver 的各自更新及作用 |

### 6.2 最值得借鉴的共性

1. **把候选对象定义清楚。** 程序文件、完整 Harness、模型 checkpoint、搜索策略应采用各自的候选表示和验证过程。
2. **将搜索集与独立评测分开。** 搜索分数变高，只说明系统更适应该评分过程；需要保留集和跨任务评测判断迁移。
3. **给每次改进绑定预算。** 增加推理调用、训练时间或硬件资源后的分数提升，不能直接视为单位成本能力提升。
4. **保存可恢复的版本和证据。** 代码差异、运行轨迹、数据来源、模型版本、成本和晋级结论需要相互关联。
5. **区分任务进步与改进效率进步。** 如果声称元层 RSI，应进一步测试更新后的系统能否以相同预算产生更好的下一代。

这些是基于项目机制的工程归纳，并非已经通过本地实验验证的统一最优设计。

### 6.3 结合综述后的阅读顺序

- **代码与产物工程线**：autoresearch → OpenEvolve / ShinkaEvolve → ADAS / Meta-Harness → RRSI。依次理解实验闭环、程序搜索、系统设计与搜索约束。
- **递归机制研究线**：STOP → DGM → HyperAgents，再对照 Bilevel Autoresearch、Metaⁿ、Dream-RSI。重点比较改进器代码、共享 Agent 状态、固定元操作与探索策略各自改变了什么。
- **模型与课程研究线**：SEAL / Absolute Zero → R-Zero / Agent0 / AgentEvolver → OpenRSI / MASS。补充 Self-Taught Evaluators，研究模型反馈是否能够支持多轮训练。

这是一组按机制学习的顺序，不是论文性能排名。若当前目标是工程接入，仍优先选择已有领域适配和可执行评估入口的项目，而不是直接追求更深的递归层数。

## 7. 配套评测项目

### 7.1 可复用的评测资源

以下项目不计入 RSI 引擎清单，适合用于设计验证协议：

| 项目 | Star | 用途与边界 |
|---|---:|---|
| [RSI-Exam](https://github.com/aiming-lab/RSI-Exam) | 181 | 长周期、可执行研究任务；用于研究自改进能力的测量 |
| [Scale RSI Bench](https://github.com/scaleapi/rsi-benchmark) | 80 | 评估 Agent 推进 AI 研发所需的能力；能力得分不自动证明递归循环 |
| [METR RE-Bench](https://github.com/METR/RE-Bench) | 170 | AI 研发工程任务与预算下表现 |
| [OpenAI MLE-bench](https://github.com/openai/mle-bench) | 约 1.8k | 机器学习工程能力；比较时需保持任务、时限和模型条件一致 |
| [OpenAI Frontier Evals / PaperBench](https://github.com/openai/frontier-evals) | 约 1.3k | 论文复现等前沿能力；PaperBench 的 Star 不单独计算 |

### 7.2 综述要求分开的三类证据

| 证据 | 要回答的问题 | 合适的验证方式 | 容易误判的现象 |
|---|---|---|---|
| **任务增益** | 更新后求解器是否更好 | 独立任务、相同推理限制下比较前后版本 | 只看搜索集、内部奖励或按任务挑出的历史最佳 |
| **能力保留** | 新变化是否保住以前的有效能力 | 按预定 checkpoint 回放旧任务组，报告新增成功和回退 | 只展示最终平均分，掩盖旧能力丢失 |
| **改进器增益** | 新改进器是否更擅长产生后继系统 | 对相同未见起点，给新旧改进器相同反馈和预算，比较产生的后继系统 | 新求解器与新改进器同时迁移，无法归因 |

原综述 §3.4、§7.4 提出的核心探针可直观写成：

```text
同一批未见求解器起点 S*，同样反馈、同样总预算 B：
I_initial(S*, B) -> successor_initial
I_evolved(S*, B) -> successor_evolved
用不回流的独立评测比较两组 successor。
```

如果改进器与求解器共享不可分离的代码或权重，不能强行声称完全隔离；需要报告耦合，并选择接口兼容的最小干预。改进器的历史获得成本也要另计，不能只算这次探针调用成本。

### 7.3 主要项目的证据应怎样解读

下面依据原综述 Table 5、Table 7、§7.6，以及近期项目各自官方材料做配置级对照。它不构成共同基准下的排名；“尚需验证”也不表示作者完全没有相关实验。

| 项目 | 改变的关键对象 | 保持固定或未被隔离的部分 | 可以支持的较窄结论 / 需保留的限制 |
|---|---|---|---|
| OpenEvolve / ShinkaEvolve | 目标程序、候选种群 | 默认外层搜索实现、基础模型 | 程序搜索有用；不自动证明改进器自身升级 |
| ADAS | 生成的 Agent 程序 | Meta Agent / 搜索 driver | 搜索到的设计可以迁移；迁移求解器不等于迁移改进器 |
| RRSI / Meta-Harness | 可执行 Harness | 外层提案、评价与搜索机制并非都纳入演化 | Harness 适配和泛化可测；应另测改进器是否变化 |
| DGM | 共享任务/自修改 Agent 代码 | 外层 driver 固定；部分评分包含搜索任务 | 自修改与档案机制有贡献；总体分数并非全部独立 holdout |
| STOP | 程序改进器实现 | 冻结 LM、外部效用与调用约束 | 有下游改进器转移测试；有限设置，较弱模型配置可能退化 |
| HyperAgents | Task Agent / Meta Agent 代码 | 主配置父代选择固定；迁移起点和改进器共同变化 | 有元层转移探针，但起点耦合限制归因，不能说所有外层机制均自主升级 |
| Bilevel Autoresearch | 内层搜索机制 | 外层自身未证明递归升级；额外计算开销 | 支持一次双层改进，尚不证明外层自我引导的持续递归收益 |
| Metaⁿ | 可执行层、代码库、上下文链 | Ω 固定；部分成本匹配仅覆盖选定设置 | 递归条件化有贡献；不等于 Ω 自修改，archive-best 与单链应分别报告 |
| Dream-RSI | 探索策略 | 底层编码 Agent、回放中已观测的结果 | 探索效率改进；对新分支仍需真实实验，完整代码待发布 |
| SEAL / Absolute Zero / R-Zero | 模型权重、任务/数据生成行为 | 外层训练算法、外部目标与部分验证机制 | 模型和课程可以自演进；不直接证明训练规则本身学会改进 |
| MASS / OpenRSI | 训练后的模型与搜索/工作流相关组件 | 多个组件共同变化，需分别消融 | 可研究训练与搜索耦合；跨领域收益和退化必须分开报告 |
| Self-Taught / Meta-Rewarding Evaluators | Judge 或共享模型的权重 | 外部任务标准应保护；生成、判断和训练角色可能耦合 | Judge 更准与 Judge 反馈能产生更强后继系统是两项实验 |

### 7.4 把综述的评估建议转为工程验证方案

原综述 Figure 7 是作者提出的实验设计，不是所有项目已经遵循的统一标准。用于后续验证时可以具体化为：

1. **声明可变范围和固定锚点**：任务目标、评估器版本、数据边界、资源上限；记录基础模型和工具版本。
2. **划分开发、晋级和密封测试**：开发反馈用于生成；验证集用于接受；独立测试在实验完成后按事先规定的 checkpoint 执行，不向修改、停止或版本选择反馈。
3. **比较三种对照**：完整改进循环；改进器冻结但仍允许求解器更新；同预算内允许推理搜索、却没有跨轮持久更新的对照。不要把“冻结改进器”误做成“系统什么都不许改”。
4. **单独做改进器交换探针**：从相同未见起点启动，比较新旧改进器产生的后继系统；检查接口、记忆格式和工具依赖兼容。
5. **统计完整成本**：提案、训练、验证、执行、失败重试和被拒候选；独立审计成本另列。GPU 时间、API 费用和墙钟时间不可无依据相加。
6. **分别报告三条轨迹**：archive-best、实际部署版本和最终版本；补充回退、接受率、多随机种子波动与恢复成本。

探索档案可以保存暂时较弱的候选作为未来父代；这与生产版本的晋级不同。**入档、选作父代、部署接受是三个决定**，不应强制用同一阈值。分阶段筛选导致不同候选被评测的任务量不同，未评测项与真实失败也应分开记录。依据：原综述 §7.2–7.5。

### 7.5 六类挑战对当前选型的影响

| 综述挑战 | 本报告中的具体检查点 |
|---|---|
| 反馈质量 | Judge 校准、自生成任务有效性、伪标签噪声；对照真实执行结果 |
| 经验管理 | 实验轨迹和候选的选择、刷新与复用；避免只增加档案而不检查贡献 |
| 更新稳定性 | 多轮回放旧任务，区分局部改善、格式修复和既有能力回退 |
| 评估完整性 | 保护测试与评估器，禁止测试平均分指导搜索；记录可修改边界 |
| 计算成本 | 搜索和验证如何分配预算；获益是否能摊销到未来部署任务 |
| 跨任务迁移 | 分别改变任务、模型、工具与反馈，区分求解器迁移与改进器迁移 |

保留实验档案、版本和反馈证据不意味着重新引入本轮排除的“记忆/技能优化项目”；它们在这里承担可复现和实验管理的作用。

## 8. 本轮排除项

为符合本次范围，以下方向不进入重点项目和推荐排序：

| 排除方向 | 代表项目 / 系列 |
|---|---|
| Skill 文档与技能库优化 | SkillOpt、Memento-Skills、Skill-RSI、Ratchet / Double Ratchet |
| 提示词或文本参数优化 | DSPy、GEPA、Promptbreeder、OPRO 等 |
| 上下文 playbook 与经验记忆积累 | ACE、ReasoningBank，以及主要依靠技能/记忆更新的通用 Agent |
| 以技能演化为核心的训练框架 | Skill Self-Play 等；虽包含模型训练，本次仍按用户筛选要求排除 |
| 主要展示通用 Agent 托管、编排或自演进愿景，代码级 RSI 证据不足 | 本次不将 Hermes、Prime Agent、Raven、EvoAgentX、Exo 纳入重点排序 |

这是一项范围筛选，不表示被排除项目没有技术价值。尤其 Exo 的仓库描述与当前 README 所强调的 Agent 托管运行时存在侧重点差异，本次不把其作为已验证代码自改进闭环案例。

## 9. 资料溯源与局限

### 9.1 原调研资料

- GitHub 元数据：github-metadata.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。
- 官方 README 地址与本地文件映射：manifest.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。
- 官方发布页面提取文本：official-pages-extracted.txt（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。通过浏览检索工具保存，属于页面提取结果，未承诺完整 HTML 镜像。
- 直接 HTML 抓取尝试记录：official-pages.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。直接连接超时后改用浏览检索工具取证；该 JSON 保留失败记录，不作为已成功保存 HTML 的证明。
- 本地材料目录：raw/agent-framework/rsi-survey/2026-10-12/（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。只新增本次快照，不改写既有原始材料。

### 9.2 本轮综述与补充资料

- 用户提供的媒体解读：见 §2.3；其本地原样快照为 provided-media-review.pdf（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)），文字提取为 provided-media-review.txt（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。
- 原始论文：[Preprints.org v1](https://www.preprints.org/manuscript/202609.2680) · [原 PDF](https://www.preprints.org/frontend/manuscript/4e16224884c3c631713345bf88a7d037/download_pub)。重点核对 §2.2、§3.3–3.4、§4、§6.5、§7 与 Figure 7–8、Table 5/7。
- 原论文浏览提取材料：original-survey-excerpts.txt（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。直接下载返回 403，故本地不宣称已保存原始 58 页 PDF；已保存的是用户提供的 11 页解读与原文相关章节提取。
- 新增官方仓库及 README：github-metadata.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)），包含 STOP、ADAS、Metaⁿ、Bilevel Autoresearch、R-Zero、AgentEvolver、AgentGym 与 RAM 八个仓库。
- 文件身份与来源：manifest.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)），包含用户文件 SHA-256、原论文版本和已核对章节。

综述提供的是跨工作分析和拟议评估方法；本报告的项目推荐顺序是结合它与官方发布状态后的工程判断。两者都不是统一实测性能排行榜。未恢复用户排除的 Skill 与提示词优化项目。

本次使用官方仓库、作者项目页和论文识别机制与开放状态。累计 Star 没有提供近期增速；API 的 `pushed_at` 只表示仓库推送时间，不能直接解释为最近有效研发时间。论文中的效果为作者报告，未做独立复现，也未依据不同评测条件的绝对分数建立跨项目性能排名。

后续最有价值的验证，是在同一个领域、同一基础模型、相同调用或训练预算和锁定评测集下，对比简单实验循环、种群演化、Harness 搜索及元层改进，衡量各自的实际增益。
