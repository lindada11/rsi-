---
title: 面向 Agent RSI 框架的项目筛选与架构参考
domain: agent-framework
subdomain: harness
type: research
created: 2026-10-12
updated: 2026-10-12
tags: [rsi, agent-framework, harness, framework-selection, evolution]
sources:
  - raw/agent-framework/rsi-survey/2026-10-12/manifest.json
  - raw/agent-framework/rsi-survey/2026-10-12-survey-integration/manifest.json
  - raw/agent-framework/rsi-survey/2026-10-12-agent-framework/manifest.json
---

# 面向 Agent RSI 框架的项目筛选与架构参考

> 筛选日期：2026-10-12。目标从“RSI 技术全景”收敛为“搭建可接入不同 Agent 的 RSI 框架”。继续排除以 Skill、提示词和记忆内容优化为主要贡献的项目。
>
> 依据官方 README、仓库目录与关键接口做筛选，未执行项目或做完整代码审计。Star 是当日快照；优先级是对当前框架目标的工程判断，不是成熟度或性能排名。
>
> 全景背景见 [RSI 项目调研与综述整合](rsi-project-survey-2026-10-12.md)。本文件作为后续框架调研的优先入口。

## 1. 筛选结论

**重点保留四个框架/引擎参考：Beagle、Proteus、RRSI、Meta-Harness；保留三个算法与模块化参考：DGM、HyperAgents、ModularRSI。** 如果框架需要从真实在线反馈持续演进并交付新版本，再加入 Reef。

| 层次 | 保留项目 | 要解决的问题 |
|---|---|---|
| **框架接入与运行** | Beagle、Proteus | 不同 Agent、模型和 Benchmark 如何接入；候选如何执行、隔离和恢复 |
| **演化闭环与晋级** | RRSI、Meta-Harness | 如何从轨迹提出代码修改、评价候选、保留下一版本 |
| **搜索算法与元层演化** | DGM、HyperAgents | 如何维护多条演化谱系，如何进一步演化改进者 |
| **可演化组件边界** | ModularRSI | Agent 的哪些模块允许独立修改，如何验证与集成 |
| **在线反馈与版本交付，可选** | Reef | 反馈如何绑定任务记录，如何形成更新并向运行实例交付 |

若只先深入四个，建议读 **Beagle → Proteus → RRSI → Meta-Harness**。这一顺序覆盖接入、运行边界、晋级机制和完整 Harness 搜索；随后读 ModularRSI、DGM，再考虑 HyperAgents。

## 2. Agent RSI 框架的目标边界

本文将核心场景理解为：**用户提供 Agent/Harness、任务或 Benchmark、评价标准与预算，框架反复修改 Agent 的可执行实现，并验证、保留或拒绝修改。**

```text
Agent/Harness 版本 + 任务集 + 评价协议 + 预算
    -> 执行并采集轨迹
    -> 定位失败与提出改进
    -> 在隔离工作区构建候选代码
    -> 构建/启动检查与任务评测
    -> 选择、归档、晋级或拒绝
    -> 下一轮使用保留版本
```

初期可以固定基础模型，将 Agent loop、工具实现、状态处理和上下文构建程序作为可变对象。Model 权重训练和外部 Artifact 优化可保留扩展接口，但不作为第一版 Agent RSI 闭环必须实现的主线。

框架需要把两个角色分开描述：**evolvee 是被优化的 Agent，evolver 是提出代码修改的 Agent**。二者可以共享模型或实现，但不能默认是同一个对象，也不能默认 evolver 已在自我改进。

## 3. 第一优先：框架与演化引擎

### 3.1 Beagle / DarwinX：最值得对照的完整框架形态

| 项目属性 | 内容 |
|---|---|
| 发布方 | Salesforce AI Research |
| 仓库 | [SalesforceAIResearch/Beagle](https://github.com/SalesforceAIResearch/Beagle) |
| Star | 85 |
| 本轮定位 | **跨 Agent 评测和演化框架的首要参考** |

Beagle 将 Agent Harness 作为版本化的被优化对象，区分 evolvee、evolver、演化算法、Benchmark 和 rollout runtime。评估尽量使用 Benchmark 原生执行器和评分流程，首发实现 DarwinX。

最值得研究的部分：

- **算法接口**：`EvolveAlgorithm.evolve(evaluate, evolvee, evolver, val, config)`；候选包含源码引用、父版本、逐任务结果、改善/回退任务和状态。
- **Agent 接入**：Agent 工厂和版本来源与优化算法分开；evolver 提供工作区编辑能力。
- **运行与谱系**：候选 worktree、genealogy DB、pipeline 状态、继续已有 campaign；区分 completed、no_change、rejected、failed。
- **回归与迁移门**：DarwinX 提供 canary、反作弊、迁移评估等配置，但部分门是可选开启，不能假定所有运行都启用。

有一个重要架构取舍：**Beagle 把整条搜索流程交给算法拥有**，框架不强制统一阶段；其通用 checkpoint 接口也是可选。若我们的框架要求统一事件、预算、事务和恢复，应该借鉴它的接入与候选契约，而不是直接照搬“算法接管全部外循环”。

当前 README 标注 v0.0.2；默认源码 onboarding/候选落地路径包含 GitHub 实验副本和分支推送，适配本地版本服务时需替换这部分。现有 DarwinX 也有 `data[0]` 等具体约束，不应将可扩展接口理解为所有算法与多数据集流程均已成熟。

核对入口：[算法与候选接口](https://github.com/SalesforceAIResearch/Beagle/blob/main/beagle/algorithms/base.py) · [Agent onboarding](https://github.com/SalesforceAIResearch/Beagle/blob/main/docs/onboarding-an-agent.md) · [rollout 恢复](https://github.com/SalesforceAIResearch/Beagle/blob/main/beagle/rollout/resume.py)。

### 3.2 Proteus：Agent 适配器与候选激活边界

| 项目属性 | 内容 |
|---|---|
| 仓库 | [proteus-evolve/Proteus](https://github.com/proteus-evolve/Proteus) |
| Star | 108 |
| 本轮定位 | **Harness 接入、代码快照和分阶段激活的首要参考** |

Proteus 通过 `HarnessAdapter` 接入不同 Harness，声明可编辑的 `Surface`、episode 执行方法、轨迹读取和初始状态。公开集成包括 DeepSeek Harness、Pi 和 Codex 的源码演化配置。

最值得研究的是运行版本与候选版本的分离：**episode N 的各阶段使用同一个只读 last-valid 运行快照，修改落到另一个候选；构建/启动检查通过后，才在 episode N+1 激活。** 失败候选可保留用于后续修复，当前运行版本继续保持有效。

它还把评估可见性、评估调度和是否参与选择分开，并提供 Git 演化历史、适配契约检查和中断恢复说明。这些机制与框架需要的 AgentAdapter、Workspace、Snapshot、Activation 和 Trace 契约直接相关。

限制：当前为 v0.4.0 research preview；它同时研究有目标和无目标的演化、结构与行为距离。**观察到变化不等于任务能力提升**。用于我们的场景时，应选用有明确目标、独立评价和接受/拒绝策略的配置；构建成功门也不能替代能力晋级门。

本文只保留其源码与控制逻辑演化配置，不将记忆、技能或提示词更新配置纳回主线。

核对入口：[HarnessAdapter](https://github.com/proteus-evolve/Proteus/blob/main/proteus/core/adapter.py) · [适配指南](https://github.com/proteus-evolve/Proteus/blob/main/docs/ADAPTERS.md) · [Episode / 恢复协议](https://github.com/proteus-evolve/Proteus/blob/main/docs/EPISODE.md)。

### 3.3 RRSI：搜索约束与晋级协议

| 项目属性 | 内容 |
|---|---|
| 发布方 | Google Research |
| 仓库 | [google-research/rrsi](https://github.com/google-research/rrsi) |
| Star | 1,457 |
| 本轮定位 | **Agent RSI 外循环与候选晋级的首要参考** |

RRSI 已将领域执行、评分、轨迹加载和构建检查放在 `Domain` 适配器中，搜索内核不直接理解具体 Agent 或基准轨迹格式。这一边界值得保留。

主要借鉴：修改假设与历史账本、单候选编辑预算、候选差异筛查、评测噪声阈值、成本约束、回归硬门、停滞探索与无效组件剪枝。不同实例可以使用同一套约束搜索机制。

限制：它是有明确算法选择的 Harness 演化引擎，不是完整的多算法服务平台。`Domain` 同时承担执行、评分、证据呈现和领域约束，若我们的框架要复用执行器与评估器，可以进一步拆分接口。

核对入口：[Domain 契约](https://github.com/google-research/rrsi/blob/main/rrsi/domain.py)；README 提供候选 worktree、历史、选择与领域接入说明。

### 3.4 Meta-Harness：完整 Agent/Harness 程序的搜索

| 项目属性 | 内容 |
|---|---|
| 发布方 | Stanford IRIS 等 |
| 仓库 | [stanford-iris-lab/meta-harness](https://github.com/stanford-iris-lab/meta-harness) |
| Star | 1,650 |
| 本轮定位 | **把 Agent/Harness 当作可执行候选的基础参考** |

Meta-Harness 使用编码 Agent，根据历史代码、分数和轨迹生成任务专用 Harness。它提供文本分类和 Terminal-Bench 两类参考实验，也给出领域 onboarding 流程。

主要研究：被优化程序的接口如何约束、提案者怎样访问历史证据、如何把任务特定运行与外层搜索分开，以及完整程序候选与组件差异候选如何共存。

限制：参考实验及 wrapper 仍具有领域耦合；作者说明公开整理版本的验证主要是可以运行。适合研究可执行候选和原型闭环，不能仅凭有示例就认定具备统一服务生命周期或完整故障恢复。

## 4. 第二优先：算法与组件化参考

| 项目 | Star | 保留理由 | 在框架中的建议位置 |
|---|---:|---|---|
| [DGM](https://github.com/jennyzzt/dgm) | 2,407 | Agent 自修改、候选档案、多父版本谱系、保留 stepping stones | ArchiveSearch / ParentSelection / AgentCodeOptimizer 的算法参考 |
| [HyperAgents](https://github.com/facebookresearch/HyperAgents) | 2,792 | 显式 Task Agent 与 Meta Agent，可修改元层代码 | 第二阶段的 ImproverEvolution 参考 |
| [ModularRSI](https://github.com/IQuestLab/ModularRSI) | 82 | 模块级归因、限定修改、独立演化与跨模块集成 | EvolvableComponent / MutationScope / IntegrationGate 参考 |

### DGM：搜索档案不等于部署版本

DGM 的价值在于搜索保留多个谱系，而非每轮只追随当前最优。框架应区分“候选入档”“选为父代”和“晋级部署”三个决定。DGM 的外层 driver 固定，且任务与修改角色共享 Agent；它适合作为档案搜索方法的研究起点，不宜直接用其基准耦合外循环替代通用运行内核。

### HyperAgents：保留为元层能力，初版不必全部开放

可演化的 Meta Agent 是重要研究对象，但同时修改求解器与改进器会增加归因和验证难度。初版可先固定 evolver / selector / evaluator，只开放被优化 Agent 的代码；后续通过独立实验开放 evolver 的可演化范围。其主配置仍保留固定父代选择，跨领域迁移也有起点耦合，不代表全部外循环已自改进。

### ModularRSI：优先借鉴模块边界

它将 Harness 拆成 `agent_loop`、`observation`、`tools`、`context_mgmt` 和任务完成检测五个模块，分析成功/失败轨迹，做限定范围的模块修改，再集成、验证、冻结后评测。模块不必原样照搬，但这一思路比默认允许 Agent 任意改全仓库更适合作为框架初始契约。

实现复用时还要核对材料许可：ModularRSI 原创研究贡献注明 CC BY-NC 4.0，Harbor 派生部分另有 Apache-2.0；HyperAgents README 标注 CC BY-NC-SA 4.0。不能只看仓库部分文件显示的许可证就将所有研究代码视为可直接用于产品的统一许可。

## 5. 在线闭环需要时再加 Reef

[Reef](https://github.com/Human-Agent-Society/reef) 当前 **7,543 stars**。它连接请求服务、交互记录、反馈匹配、更新任务、候选评估和版本交付，是这次补检中与产品化基础设施较相关的项目。

值得研究的不是某个内置优化算法，而是：

- 任务记录 receipt 与延迟反馈的对应关系。
- Recipe / Processor / 更新后端与服务层的边界。
- 更新候选、版本身份、发布链与运行实例交付之间的关系。
- 方法插件负责学习逻辑，框架负责调度、提交和版本发布的分工。

它也提供模型权重训练和提示词/技能类 recipe。**本轮只保留核心基础设施与代码级 Harness 接入参考**，不恢复 GEPA、SkillClaw、技能文档优化等推荐。若当前仅做离线 Benchmark 驱动的 Agent 演化，Reef 排在四个第一优先项目之后；若需要在线反馈和版本交付，则将它升到第一优先。

核对入口：[编写 Recipe](https://github.com/Human-Agent-Society/reef/blob/main/docs/developer-guide/write-a-recipe.rst) · [Harness adapters](https://github.com/Human-Agent-Society/reef/blob/main/docs/developer-guide/harness-adapters.rst)。README 和文档描述了这些能力，端到端可靠性仍需针对目标部署验证。

## 6. 降级为专题参考或移出当前主线

| 项目 / 类别 | 本轮处理 | 原因 |
|---|---|---|
| OpenEvolve、ShinkaEvolve、SkyDiscover | 保留为搜索组件参考 | 默认主要演化外部程序；可启发种群、多目标和预算分配，不能直接代表 Agent RSI 框架 |
| autoresearch、Arbor、MLEvolve、ASI-Arch、AI Scientist | 移出核心对标 | 主线是训练实验、算法或科研产物优化；更适合作为框架后续支持的应用 |
| SEAL、Absolute Zero、R-Zero、Agent0、AgentEvolver、OpenRSI、MASS | 保留为 Model 扩展参考 | 模型权重或训练课程是主要更新对象，不是初版 Agent 代码演化内核 |
| STOP、HGM、SICA、ADAS | 保留为专题方法参考 | 分别补充改进器自修改、谱系预算、自修改最小闭环、自动 Agent 设计；不与四个框架入口并列首读 |
| Bilevel Autoresearch | 保留为外循环算法参考 | 研究改变内层搜索机制，不是通用多 Agent 接入与版本服务 |
| Dream-RSI、AIDE²、AlphaEvolve、Hyra | 跟踪方法和实验 | 当前完整开放实现或通用接口证据不足以作为本轮直接工程底座 |
| Gear | 保留为备选工程参考 | 已有候选工作区、搜索恢复、工具/hook 等代码演化能力；入口和示例混合 Skill/GEPA 配置，模型联合循环仍在开发，不列首批主线 |
| Self-Harness | 保留为归因与回归门参考 | 有独立 diagnosis / proposer / acceptance 流程；更适合方法实现对照，而非假定完整平台能力 |
| SkillOpt、DSPy、GEPA、ACE、Skill Self-Play 等 | 持续排除 | 维持用户要求的筛选范围 |
| 各类 benchmark | 作为验证依赖 | 评测集与执行环境支持框架验证，不属于 RSI 引擎本身 |

Gear 和 Reef 等系统包含 Skill 入口，不意味着其所有能力都是 Skill 优化。此次判断以实际优化对象和可复用基础设施为准，明确只取代码级和框架层能力。

## 7. 对框架设计最有用的参考映射

以下是建议的自有抽象，不是声称所有项目已经实现同名接口。

| 自有框架模块 | 首要参考 | 重点借鉴 |
|---|---|---|
| AgentAdapter / AgentVersion | Beagle、Proteus | 外部 Agent 接入、源码身份、运行与修改角色分离 |
| BenchmarkAdapter / Evaluator | Beagle、RRSI | Benchmark 原生执行/评分、领域契约、开发与最终测试分离 |
| Trace / EvidenceStore | RRSI、Beagle、Reef | 逐任务轨迹、修改假设、结果来源、反馈绑定 |
| Candidate / Workspace / Snapshot | Proteus、Beagle | 候选与运行版本分离、worktree、精确候选树 |
| Attribution / MutationScope | ModularRSI、RRSI | 成功失败对照、模块归因、限定修改范围 |
| SearchStrategy / Archive | DGM、Beagle | 父版本、谱系、专长候选、搜索状态与恢复 |
| Gate / Promotion | RRSI、ModularRSI、Beagle | 能力提升、回归、评测噪声和成本联合判断 |
| Activation / Recovery | Proteus、Reef | 构建通过与能力晋级分开、版本边界激活、发布身份 |
| Recipe / Algorithm 接口 | Beagle、Reef | 算法灵活性与框架调度职责之间的边界 |
| ImproverEvolution | HyperAgents、STOP | 后续扩展可演化改进者，并加入独立交换探针 |

一个关键设计决定是：**通用框架负责版本、证据、预算、执行状态与激活；搜索算法提出动作和消费结果。** 对复杂方法可允许受控子流程，但不能因为算法可插拔就绕过统一成本和恢复记录。Beagle 与 Reef 对“算法拥有多少流程”的选择不同，正好可作为这一决策的两端参考。

## 8. 第一阶段建议范围

第一阶段建议只验证：一个 AgentAdapter、一个有可靠评分的 Benchmark、一个固定模型和一个简单搜索策略，能否完成多轮 **运行 → 修改 → 构建 → 评测 → 晋级/拒绝 → 恢复**。

最少需要证明：

1. 每个候选和运行都能定位到准确的 Agent 版本、任务与评分协议。
2. 被拒或构建失败的候选不会激活为当前 Agent，证据仍保留。
3. 中断恢复能够继续既有工作，并正确处理已有结果与预算。
4. 候选通过独立回归检查，最终测试反馈不流回搜索。
5. 接入第二个 Agent 或第二个 Benchmark 时，主要新增适配器，而不是重写整个外循环。

暂不需要把自训练、无目标演化、改进器修改自身或所有高级搜索一起实现。这些能力应在稳定闭环上逐项加入，并各自验证收益。

## 9. 资料与验证边界

- 原项目快照：2026-10-12（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。
- 综述及补充：survey-integration（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。
- 本轮 Beagle、Proteus、Reef、ModularRSI、Gear、Self-Harness 元数据与 README：Agent 框架专项快照（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。
- 仓库目录与关键接口来源：manifest.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)） · source-files.json（本地引用见[归档说明](../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。

本轮没有运行模型、基准或演化实验，也没有为用户创建远程仓库、推送候选或安装上述框架。项目能力描述来自已查阅官方材料；首读顺序与自有模块划分是面向本任务的建议。
