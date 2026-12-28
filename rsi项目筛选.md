# RSI 项目调研

有公开源码的项目统一使用 `code/` 入口；只有论文或没有公开实现的项目明确标注源码状态。每个项目都有 `项目调研报告.md`。新报告从 [项目调研报告模板.md](%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A%E6%A8%A1%E6%9D%BF.md) 开始，按“流程 → 逐步说明 → 一个走完全程的例子 → 追问记录”阅读和编写。后续生成约定见 [AGENTS.md](AGENTS.md)。

## 分类与阅读推荐

更新：2026-10-30（本次调整分类与推荐，官方资料上次核对为 2026-10-29）。覆盖本目录 **23 个已有调研文档的外部项目**；尚未立项的候选另列。内部自研资料保留在原目录，不参与本页分类、推荐及商用对比。机构与实现细节以各报告的固定版本为依据。这里的推荐是阅读与实现参考顺序，不是论文性能榜。

### 如何看这三项信息

- **机构**：列实际发布团队或论文合作方；独立团队和高校项目按实现价值参与推荐，不再混入“代码不完整”一档。无法确认的机构明确写待核实。
- **代码**：分别标记“有许可证且主循环可读”“局部实现/未深研”“代码可见但许可证未明确”“未取得完整实现”。有 GitHub 页面、公开模型权重或材料仓库，都不自动算完整开源；许可证与数据、模型资产的条件分别看。
- **商用落地**：区分具名客户生产案例、公开产品/云部署方案、研究演示。本表的“未见项目级案例”指各报告和本次查阅的官方材料未提供可核实案例，不等于证明没有客户。具名案例若只属于相关产品，不算目标 RSI 方法已落地。

### 建议先看这 5 个外部项目

默认目标是搭建可审计、可验证、能接入现有 Agent 的 RSI 框架。先综合实现开放程度、流程可借鉴性、机构来源和部署证据，再考虑论文新旧。**P1** 表示通用框架优先，**P2** 表示按专题深入，**P3** 表示基础或背景阅读；它们不表示成熟度认证。

| 顺序 | 项目 | 机构与开放情况 | 项目特点与亮点 | 为什么优先 | 阅读时重点核实 |
|---|---|---|---|---|---|
| 1 | [Harness²](Harness2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | Google Research / Cloud AI Research；Apache-2.0 | **任务内改进 + 跨任务经验**：从通用机制和领域知识两路提案，用执行证据探测、合成改动，再把教训存入同域经验库。 | 适合先看完整的“执行—提案—验证行为—合成—积累经验”链路；本目录已有官方离线测试和 demo 验证。 | 循环内没有真实评分晋升门；评分另外进行，经验可迁移性仍需验证。 |
| 2 | [RRSI](RRSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | Google Cloud AI Research 等；Apache-2.0 | **给自进化加约束**：固定模型改 Harness，把泄漏审查、噪声容忍、token 成本、预算和结构剪枝纳入候选筛选。 | 适合参考怎样防止只追优化集分数，以及怎样记录候选、控制改动和成本。 | 接受规则与正则化参数如何影响搜索；当前公开配置与论文消融有差异。 |
| 3 | [AutoSaddler](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 微软；MIT | **轨迹诊断到持久修改**：在同一训练批上配对比较父子，固化不可变候选并记录反思，再按开发集表现选最终版。 | 优化、接受与最终选版的工程边界清楚；本目录已实际跑过官方 fake 一轮。 | 发布版 V2 与论文 V1 不兼容；fake 跑通只验证链路，不代表 benchmark 达标。 |
| 4 | [Hermit](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | CMU InfiniAI Lab；Apache-2.0 | **在现有 Agent 外部加可学习适配器**：原模型与宿主不动，统一适配器规格、Evolver、检查和评测，并导出到宿主工作区。 | 适合参考如何接入已有产品，并在同一任务管线上比较不同学习方法；官方离线教学配置已跑通。 | 规格检查不等于效果提升；实际选版取决于 Evolver，真实任务与生产效果未验证。 |
| 5 | [RSIHub](RSIHub/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | Simple Agent Lab；Apache-2.0 | **多算法共用可审计底座**：recipe 配置各阶段，冻结评测器、声明可改路径，用完整评测记录和 Git 谱系追踪每代。 | 适合参考通用 RSI 编排、算子接口，以及评测与修改的边界。 | 部分当前 recipe 将全部任务放 train，与论文三分实验不同；本机未跑完整闭环。 |

上述实现入口可直接对照 [Harness² 官方仓库](https://github.com/google-research/harness2)、[RRSI 官方仓库](https://github.com/google-research/rrsi)、[AutoSaddler 官方仓库](https://github.com/microsoft/AutoSaddler)、[Hermit 官方仓库](https://github.com/Infini-AI-Lab/hermit)、[RSIHub 官方仓库](https://github.com/simple-agent-lab/RSIHub)。本目录仍固定原报告的 commit，不因网页检查而自动升级本地代码。

| 专题目标 | 接着优先看 | 推荐理由与边界 |
|---|---|---|
| 模型权重与 Harness 联合改进 | [Self-HPO](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) → [Harness-Zero](Harness-Zero/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) → [Terminal-RSI](Terminal-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 分别看交替更新、行为蒸馏和 actor/critic 递归训练；需要训练资源，Terminal-RSI 的 RSR 数据管线未发布 |
| 人类反馈与“到底什么算变好” | [RSI Arena](RSI%20Arena/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) → [Model or Harness](Model%20or%20Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 前者拆开偏好/能力/安全，后者做失败归因；均不能直接作为完整开源循环使用 |
| 已有 Agent 的产品接入 | [Hermit](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) → [PenguinHarness](PenguinHarness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 前者导出适配器，后者有桌面/CLI/Web 产品和 RSI Skill；产品可安装不等于 RSI 收益有客户证明 |
| 保留历史能力与谱系搜索 | [Beagle / DarwinX](Beagle/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) → [DGM](DGM/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 前者保住已解任务并增加新解题，后者看开放式档案搜索；Beagle 的 Monet 未公开 |
| 科学发现与历史回放 | [Dream-RSI](Dream-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) → [AIDE²](AIDE%C2%B2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | Dream-RSI 官方源码已发布，值得优先补代码深研；AIDE² 仍主要按论文研究 |
| 视频记忆与多模态 | [VideoHarness-RSI](VideoHarness-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 专题相关时提前；数据 manifest 有非商业条款，不能把代码许可证覆盖到全部资产 |

### 23 个外部项目的特点与亮点速览

**特点**说明它主要改什么、怎样形成改进；**亮点**说明最值得借鉴的设计。以下按已有报告的固定版本概括，涉及论文设计时明确标注，不将其视为已公开实现或本地验证结果。机构、开源和商用证据见后面的 A/B/C 分类。

| 项目 | 特点：它在做什么 | 亮点：最值得看什么 |
|---|---|---|
| [Harness²](Harness2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 在当前任务中执行“提案—探测—合成”，分别尝试通用机制和领域知识改动；完成后沉淀同域经验。 | **利用实际执行证据合并两路改动，并把教训交给后续任务**；下一题仍从公共基线开始。循环内不依靠真实评分决定采纳，评分另外进行。 |
| [RRSI](RRSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 固定模型，反复分析失败、修改 Harness、评测和选版；同时考虑性能、噪声、推理成本和改动约束。 | **把约束自进化过拟合做成具体机制**：泄漏审查、预算、噪声容忍、成本约束、结构剪枝与可追溯候选，而不只追一个更高分。 |
| [AutoSaddler](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 从执行轨迹诊断问题，生成对提示词或代码的持久修改；父子先在同一批训练题上比较，再评开发集选最终版。 | **配对比较、候选固化和实验反思的边界清楚**；只有训练批严格改善的候选才能继续当父代，支持查看和恢复实验过程。 |
| [Hermit](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 保持原模型和宿主程序不变，在外部适配器中学习指令、技能、记忆或工具，再导出到现有 Agent。 | **将“学习什么”与“怎样学习”分开**：统一适配器规格、Evolver 接口、检查、评测和部署，可在同一任务管线上比较不同方法。 |
| [RSIHub](RSIHub/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 用 recipe 配置父代选择、回放、分析、修改、评测和录取；固定评测器，声明候选允许修改的文件范围。 | **把不同自改算法放在可审计的共同底座上**；完整评测记录、受保护字段和 Git 谱系用于追踪每代为何能继续成为父代。 |
| [PenguinHarness](PenguinHarness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 将默认循环、OPRO、APE、ACE、AWM 写成 Skill，由控制器 Agent 读取后执行，改目标 Agent 的状态文件。 | **RSI 可以在桌面、Web、CLI 产品里操作**，且多种方法共用测量协议和计分板；接受规则由 Agent 遵循，并非程序强制执行。 |
| [Beagle / DarwinX](Beagle/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 分开设置被优化的 Agent 和改进者，通过突变、档案选择及分支合并演化 Harness。 | **明确要求“保住已解任务，再新解至少一题”**；允许暂时有退步的互补专家进入多样性档案，供后续合并，而不是只保存单一冠军。 |
| [Self-HPO](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 交替进行 Harness 修改和策略权重训练：先固定策略改 Harness，再固定 Harness 做 GRPO。 | **被训练后的策略还会参与下一轮 Harness 改写**，让改进者自身也可能变强；训练中始终做不对的题被送入下一轮搜索。 |
| [Harness-Zero](Harness-Zero/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 先演化学生侧 Harness，再把它改编给审查者；收集审查后被接受的轨迹，用监督微调把行为学进学生权重。 | **尝试撤掉推理时的额外脚手架**：部署只保留最小 Harness 与训练后的模型，审查者不再参与；训练只使用学生实际可见的动作轨迹。 |
| [Meta-Harness](Meta-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 编码 Agent 读取历史候选源码、分数和完整执行轨迹，提出并实现下一版 Harness，外层程序负责评测和记账。 | **把完整研究历史变成下一次修改的上下文**，可横向比较不同候选怎样成功或失败；是理解轨迹驱动 Harness 搜索的基础项目。 |
| [DGM](DGM/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 从 Agent 变体档案中选父代，让编码 Agent 修改其实现，再执行评测并继续扩展谱系。 | **保留探索的中间台阶**：不只沿单一最优版本爬坡，历史分支可被再次选择，便于理解开放式搜索与暂时无收益改动的作用。 |
| [Dream-RSI](Dream-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 将在线探索留下的发现树保存为回放世界，离线修改“下一步探索哪个节点、如何分配预算”的策略代码。 | **复用历史树比较多个探索策略，减少每个提案都重做完整在线探索的成本**；优化的是搜索策略，不是单次发现出的任务程序。新官方代码待补深研。 |
| [VideoHarness-RSI](VideoHarness-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 冻结视觉语言模型，修改视频记忆 Harness，决定如何保存、组织和读取视频信息。 | **把视频任务的优化点放在记忆组织上**；可从计数账本等具体候选看到，长期信息如何被保留并用于后续回答，而无需更新 VLM 权重。 |
| [RSI-Anything](RSI-Anything/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 用世界模型预测候选行动的后果，再挑选值得真实执行的候选；反馈用于更新策略或工作流，并按条件适配预测器。 | **同时关注行动策略和预测器是否仍然匹配**，用组件及配对检查决定保留。代码修复、GUI 等领域的更新方式不同，不能把五域当成同一套已发布循环。 |
| [Terminal-RSI](Terminal-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 将递归监督重写 RSR 与强化训练 RPR 交替：成功轨迹写成 runbook，重做后清洗监督，再进行 actor/critic 训练。 | **处理 actor 更新后 critic 失配的问题**：RSR 只改 actor，critic 权重继承到下一阶段，先校准价值再联合 PPO；受保护验证器决定任务是否真成功。RSR 数据管线未发布。 |
| [MASS](MASS/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 先搜索多 Agent 的协作工作流，再将优秀团队的执行轨迹训练进共享权重，进入下一轮。 | **把团队组织方式和模型学习连起来**；更新后的共享模型在下一轮同时参与执行、工作流优化和循环内评价。论文与当前重构实现有差别。 |
| [MetaRSI-v1 / RSI²](MetaRSI-v1/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 论文将状态分成数据、模型、Harness，由不同算子修改；再由调度者选择算子序列，元层继续修改调度策略。 | **不仅研究“怎么改”，还研究“下一步该改哪一层”**；算子策略和调度策略也进入改进对象。公开仓库仅覆盖 Genome 运行时，不能据此复现论文全循环。 |
| [Self-Harness](Self-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 从失败轨迹归因，再提议修改 Harness hook；候选和合并版本都回到同一评测器重跑。 | **归因、局部修改、合并和回归的关系直观**；接受条件是 train 与 heldout 都不降且至少一侧提升，注意这里的 heldout 已参与选版。 |
| [RSI Arena](RSI%20Arena/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 固定的前沿研究 Agent 自主训练独立助手，第一轮后拿到真人匿名对战反馈，再继续训练并重新评测。 | **把真人偏好引入模型研发，并与能力、安全分开评价**，还能审计数据、作业、提名和资源使用；没有让新助手接管下一轮研究。 |
| [AIDE²](AIDE%C2%B2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 外层研究 Agent 改写内层研究 Agent 的搜索与上下文逻辑，再看内层能否在固定预算下产出更好的任务解。 | **直接优化“做研究的能力”**，按私有评分选候选、另做外部泛化评测，并单独测试改进后的内层能否胜任外层；后者的自我加速证据仍不确定。 |
| [Qwen-Planner-Agent](Qwen-Planner-Agent/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 面向真实手机任务，将数据构造、Planner 训练和 Harness 指令改进连接起来；线上执行与线下更新分开。 | **把模型和 Harness 的协同改进放进完整开发流程**，结合工具、Skill、记忆与执行反馈，并在进入新版本前做规则检查和人工复核。 |
| [Model or Harness](Model%20or%20Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 建立失败分类，让 Judge 先取证，再定位最早未恢复的故障，判断责任在模型、Harness 还是环境/评分器。 | **帮助决定“应该改哪一层”**；将交互边、责任侧和具体故障模式分开标注，可作优化前的诊断参考，本身不执行修复。 |
| [HarnessDev](HarnessDev/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 分别测试模型从弱种子创建 Harness，以及根据执行反馈继续维护 Harness 的能力，最终用未反馈的任务评价。 | **把“会做一道题”与“会造做题系统”区分开**；通过固定执行模型、限制反馈集和独立留出评测，观察 Harness 改动能否迁移到新任务。 |

### A. 有明确许可证、可沿源码阅读主流程：11 项

这一档包括企业、高校和独立团队；“能读主流程”不表示完整复现了论文每项实验。

| 项目 / 优先级 | 机构或发布团队 | 是否开源代码及范围 | 商用落地证据 | 首要用途 |
|---|---|---|---|---|
| [Harness²](Harness2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P1 | Google Research / Cloud AI Research | 是，Apache-2.0；`1cfe254` | 未见项目级案例 | 任务内与跨任务两层改进 |
| [RRSI](RRSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P1 | Google Cloud AI Research 等 | 是，Apache-2.0；`be50316` | 未见项目级案例 | 预算、审查、接受、剪枝 |
| [AutoSaddler](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P1 | 微软 | 是，MIT；`e841543`；当前 V2 与论文 V1 不兼容 | 未见项目级案例 | 从轨迹诊断到持久修改 |
| [Hermit](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P1 | 卡内基梅隆大学 InfiniAI Lab | 是，Apache-2.0；`2056e43` | 有宿主部署接口与教学演示；未见客户案例 | 可学习外部适配器与部署 |
| [RSIHub](RSIHub/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P1 | Simple Agent Lab | 是，Apache-2.0；`d655429` | 未见项目级案例 | 固定评测器和多 recipe 底座 |
| [PenguinHarness](PenguinHarness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | PrismShadow / 清和动力 | 是，Apache-2.0；`v0.2.16` | **有桌面、CLI、Web 产品发行**；客户生产案例未核实 | Agent State、Skill 与交互产品 |
| [Beagle / DarwinX](Beagle/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | Salesforce AI Research | 是，Apache-2.0；`c0fd348`；Monet 不在仓库 | 未见项目级案例；专有 Harness 的 benchmark 不算客户落地 | 保住旧能力并扩展任务集合 |
| [Self-HPO](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | 微软研究院、UVA、CMU | 是，MIT；`3c3d0bd` | 未见项目级案例 | Harness 与策略权重交替改进 |
| [Harness-Zero](Harness-Zero/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | MetaEvo AI | 是，Apache-2.0；`8697d54`；演化由技能驱动，各阶段需分别运行 | 未见项目级案例；最小 Harness 部署是实验设置 | 把 Harness 行为蒸馏进权重 |
| [Meta-Harness](Meta-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P3 | Stanford IRIS、KRAFTON、MIT | 是，MIT；`8123cca` | 未见项目级案例 | 理解历史源码/分数/轨迹驱动的外循环 |
| [DGM](DGM/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P3 | UBC、Sakana AI | 是，Apache-2.0；`a565fd2`，2025-08-13 快照 | 未见项目级案例 | 理解档案、父代和开放式代码演化 |

机构补证：[CMU InfiniAI Lab](https://www.infini-ai-lab.cmu.edu/)、[Self-HPO 官方项目页](https://weizhepei.com/blog/self-hpo/)、[Sakana 对 DGM 合作方的说明](https://sakana.ai/rsi-lab/)。其余机构与固定版本见各项目报告的官方来源。

### B. 实现部分开放、资产受限或源码仍待核对：7 项

逐项说明缺口，不将这一档一概称为“未开源”。

| 项目 / 优先级 | 机构或发布团队 | 是否开源代码及范围 | 商用落地证据 | 为什么没有放入 A 档 |
|---|---|---|---|---|
| [Dream-RSI](Dream-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2，优先补源码 | Google / DeepMind 等合作方；官方代码由 Google Research 发布 | **已发布 Apache-2.0 实现**：[新官方仓库](https://github.com/google-research/dream-rsi)，`8ec35bd`；本地旧报告尚未做这版代码深研 | 未见项目级案例；官方定位为研究代码 | 缺本地源码核对，且新 README 明确未包含论文 §4.4 Harness 优化和一项消融；外部 SimpleTES 任务为 AGPL-3.0 |
| [VideoHarness-RSI](VideoHarness-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | 腾讯 | 自有代码 Apache-2.0，派生循环 MIT；`3facc34`；`manifests/` 为 CC-BY-NC-SA-4.0 | 未见项目级案例 | **代码已开源**，但完整使用需另查数据资产条款；视频、完整搜索轨迹未全部发布 |
| [RSI-Anything](RSI-Anything/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | PhAI Labs / Gen-Verse 等 | 自有代码 Apache-2.0；`8ba44cd`；共享循环覆盖代码修复/GUI，其他领域开放不齐 | 未见项目级案例；科学实验不等于客户生产部署 | 论文五域与已发布可执行闭环不一一对应；模型/资产另有条款 |
| [Terminal-RSI](Terminal-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | 论文作者团队；正式机构名单待核实，不凭邮箱认定 | Apache-2.0；`8f1e700`；有 RPR 配方、奖励与 critic 交接 | 未见项目级案例 | RSR 数据管线未发布；论文 HTML 未列机构 |
| [MASS](MASS/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | Sakana AI、UC Berkeley | **代码公开可读，但 MASS 专属代码无公共开源许可证**；`fb403581` | 未见项目级案例 | 公开阅读不能推定可商用复用；当前重构与论文机制也有差别 |
| [MetaRSI-v1 / RSI²](MetaRSI-v1/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P3 | CosmosMind | MIT 的 Genome / RSI-Harness 运行时；`7bf09774` | 未见项目级案例 | 论文 Data-RSI、Model-RSI 等核心算子未随仓库公开 |
| [Self-Harness](Self-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P3 | 上海人工智能实验室 | 代码可读；`2720dbb`；固定快照未找到 LICENSE | 未见项目级案例 | 不能推定商用再分发许可；开放调用口与论文整体实验也需区分 |

**Dream-RSI 状态更正（2026-10-29）：**旧材料仓库已把 full codebase 和 reproduction scripts 指向 [google-research/dream-rsi](https://github.com/google-research/dream-rsi)。本次核对了新仓库 README、许可证与提交 `8ec35bd2538220517ce1bfca4282db21b8c518db`，未克隆/运行或重写项目报告。旧报告的“尚未发布”只代表原调研时点，本 README 采用更新状态。[原仓库发布计划](https://github.com/zhengkid/Dream-RSI#release-plan)

### C. 未取得目标项目完整实现，主要按论文阅读：5 项

| 项目 / 优先级 | 机构或发布团队 | 是否开源代码及范围 | 商用落地证据 | 优先读什么 |
|---|---|---|---|---|
| [RSI Arena](RSI%20Arena/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | Bake AI，合作方含 Hugging Face、Scale AI 及高校；参赛模型提供商不是平台发布方 | 未取得完整平台/训练源码；公开 20 个模型及配置，权重条款单独看 | 有公开真人 Arena 研究；未见项目级客户生产案例 | 人类反馈如何进入训练，偏好/能力/安全为何分离；未闭合研究者自我替换 |
| [AIDE²](AIDE%C2%B2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | Weco AI | 未取得完整 AIDE² / AIDE85 实现；旧 aideml 不代替目标源码 | **相关 Weco 产品有具名客户 Vardera 案例**；未证实使用 AIDE²/AIDE85 | 双层研究循环、私有评价和 ignition 的证据边界 |
| [Qwen-Planner-Agent](Qwen-Planner-Agent/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | 阿里 Token Hub / Tongyi-MAI | 网站与技术报告公开；权重、训练和 Agent 实现未发布 | 有真实手机任务演示及内部评测；未见该框架客户生产案例 | 模型与 Harness 协同改进、上线前审阅 |
| [Model or Harness](Model%20or%20Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P2 | Scale AI | 未取得官方 Judge 实现；已归档论文与 LaTeX，后者不是可执行代码 | 未见项目级案例 | 失败归因、Judge 取证与标签；它本身不是自动修复循环 |
| [HarnessDev](HarnessDev/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) · P3 | ByteDance Seed、SUTD、Georgia Tech、M-A-P、TokenWave.AI 等 | 未取得完整评测/演化实现 | 未见项目级案例 | Harness 创建/演化能力的评测设计 |

### 商用证据怎么影响推荐

外部项目中，目前值得单独跟进的有两类证据，归属和证明范围不同：

| 项目关联 | 已核实的公开材料 | 能支持什么 | 仍不能据此认定什么 |
|---|---|---|---|
| PenguinHarness | [官方安装与产品发行](https://github.com/Prism-Shadow/penguin-harness#install) | 有可安装产品及分发链路，适合看用户如何操作 RSI | 未核实具名客户、付费规模或 RSI 收益 |
| AIDE² 的相关 Weco 产品 | [Weco 产品文档](https://docs.weco.ai/)及 [Vardera 生产反欺诈案例](https://www.weco.ai/blog/autoresearch-fraud-detection-pipeline) | 厂商公布了具名生产客户与优化流程，适合调研商业化形态 | 客户案例未证明用了论文 AIDE²/AIDE85；指标为厂商披露，未独立验证 |

如果重点是**商业化案例研究**，先看 Weco 案例，再看 PenguinHarness 产品；如果重点是**复用实现搭自己的 RSI**，按上面五个 P1 外部项目阅读。不能仅因某机构有商业产品，就将它所有研究项目标成已商用。

## 文件组织

```text
rsi调研/
├── README.md                         项目索引与使用说明
├── AGENTS.md                         后续生成报告的约定
├── 项目调研报告模板.md                 统一模板
├── Meta-Harness/
│   ├── code/                         源码入口，链接到 src/meta-harness/
│   ├── 项目调研报告.md                 按统一模板重写，含端到端教学 benchmark 案例
│   └── 参考资料/                      原代码级详细报告
├── RRSI/
│   ├── code/                         源码入口，链接到 src/rsi/rrsi/
│   ├── 项目调研报告.md                 原技术调研报告
│   ├── 汇报版.md                      按流程、关键点、全程例子和追问记录重写
│   └── 参考资料/                      提示词原文、旧版汇报稿、项目中文解读 PDF
├── DGM/
│   ├── code/                         指向作者 jennyzzt/dgm 官方源码快照的相对符号链接
│   ├── 项目调研报告.md                 按统一模板重写；源码版本 a565fd2
│   └── 参考资料/                      官方源码快照、初始日志相对链接、提示词/tool 协议、旧版报告与来源核验
├── Self-Harness/
│   ├── code/                         原 Self-Harness 源码，含 .git
│   ├── 项目调研报告.md                 按模板写成的实现报告
│   └── 参考资料/                      做题、诊断、提案提示词原文
├── MetaRSI-v1/
│   ├── code/                         RSI-Harness 源码快照，commit 7bf09774
│   └── 项目调研报告.md                 论文 RSI² 循环与公开 Genome 运行时分开核对
├── Model or Harness/
│   ├── 项目调研报告.md                 失败归因 taxonomy 与 Agent-as-a-Judge 流程
│   └── 参考资料/                      arXiv PDF 和 LaTeX 源码包；无公开实现仓库
├── RSI-Anything/
│   ├── code/                         Gen-Verse/RSI-Anything 官方克隆，commit 8ba44cd
│   ├── 项目调研报告.md                 按统一模板编写；论文循环与五个领域的已发布实现分开核对
│   └── 汇报版.md                      GUI 两代闭环的汇报版
├── PenguinHarness/
│   ├── code/                         Prism-Shadow/penguin-harness 官方克隆，tag v0.2.16
│   ├── 项目调研报告.md                 按统一模板编写；五套 RSI Skill 与固定 Agent loop 分开核对
│   └── 参考资料/                      提示词与工具原文、外部资料核对
├── AIDE²/
│   ├── 项目调研报告.md                 双层研究 Agent 优化、私有评价与 ignition test；完整实现未公开核实
│   └── 参考资料/                      固定论文 v1、资料清单和来源核对
├── MASS/
│   ├── code/                         SakanaAI/mass 官方克隆，commit fb403581
│   ├── 项目调研报告.md                 工作流搜索、轨迹自评、LoRA 学习；区分论文与当前重构实现
│   └── 参考资料/                      固定论文 v1、协议与来源核对、本地验证记录
├── Dream-RSI/
│   ├── 项目调研报告.md                 历史树回放、策略开发与重新部署；新官方源码待深研
│   └── 参考资料/                      固定论文 v2、官方材料仓库快照、接口核对与教学算分脚本
├── AutoSaddler/
│   ├── code/                         microsoft/AutoSaddler 浅克隆，commit e841543
│   ├── =.md                           当前主报告文件；V2 与 fake 一轮验证
│   └── 参考资料/                      来源核对
├── VideoHarness-RSI/
│   ├── code/                         Tencent/VideoHarness-RSI 浅克隆，commit 3facc34
│   ├── 项目调研报告.md                 冻结 VLM 上的视频记忆 Harness 搜索
│   └── 参考资料/                      来源核对
├── Harness2/
│   ├── code/                         google-research/harness2 浅克隆，commit 1cfe254
│   ├── 项目调研报告.md                 任务级 Propose–Probe–Compose 与同域经验库
│   └── 参考资料/                      来源核对
├── Beagle/
│   ├── code/                         SalesforceAIResearch/Beagle 浅克隆，commit c0fd348
│   ├── 项目调研报告.md                 DarwinX：保底并扩展的 Harness 演化
│   └── 参考资料/                      来源核对
├── Qwen-Planner-Agent/
│   ├── 项目调研报告.md                 论文中的模型–Harness 协同修改；无实现，不设 code/
│   └── 参考资料/                      来源核对
├── HarnessDev/
│   ├── 项目调研报告.md                 论文中的 Creation / Evolution 评测；无实现，不设 code/
│   └── 参考资料/                      来源核对
├── Self-HPO/
│   ├── code/                         MSR-Orchard/Self-HPO 浅克隆，commit 3c3d0bd
│   ├── 项目调研报告.md                 H-step 追加机制与 P-step GRPO 交替；晋升脚本已用教学数据跑过
│   └── 参考资料/                      来源核对与教学算例
├── RSIHub/
│   ├── code/                         simple-agent-lab/RSIHub 浅克隆，commit d655429
│   ├── 项目调研报告.md                 固定评测器上的 recipe 循环；Hill Climb 离线一代按源码说明
│   └── 参考资料/                      来源核对
├── Harness-Zero/
│   ├── code/                         metaevo-ai/harness-zero 浅克隆，commit 8697d54
│   ├── 项目调研报告.md                 演化学生侧 Harness 后，用审查者把行为蒸馏进权重
│   └── 参考资料/                      来源核对
├── Hermit/
│   ├── code/                         Infini-AI-Lab/hermit 浅克隆，commit 2056e43
│   ├── 项目调研报告.md                 外部适配器的训练、检查、留出评测和宿主部署
│   └── 参考资料/                      来源核对与官方离线教学样例
├── RSI Arena/
│   ├── 项目调研报告.md                 两阶段自主后训练与真人反馈；完整平台源码未找到
│   └── 参考资料/                      论文 v1、四个固定版本模型卡/服务配置/训练证据
├── Terminal-RSI/
│   ├── code/                         jyyang26/Terminal-RSI 浅克隆，commit 8f1e700
│   ├── 项目调研报告.md                 RSR 只改 actor，RPR 继承并校准 critic；RSR 数据管线未随仓库发布
│   └── 参考资料/                      来源核对
├── 综述与对比/                        跨项目调研、筛选与综合案例
└── 参考资料/                          共用综述、中文解读 PDF
```

AutoSaddler 的主报告当前文件名为 [`=.md`](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md)，本页已按实际文件修正入口；其余 22 个外部项目使用 `项目调研报告.md`。本次不改动既有报告文件名。

`code/` 可以是实际源码目录，也可以是指向工作区现有源码的相对目录链接。项目的论文、长提示词、工具 schema、运行记录和历史报告按需放入本项目的 `参考资料/`。

## 待补调研的候选

### 2026-10-26 检索到、尚未写报告

2026-10-26 对照本目录已有项目报告，以及 [近期 RSI 论文调研报告（2026-10-15）](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E8%BF%91%E6%9C%9FRSI%E8%AE%BA%E6%96%87%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A-2026-10-15.md) 已列论文，检索尚未写入的 Harness / RSI 工作。分数都是作者报告，本次未复现，也未新建项目目录或 `code/`。检索所见最新 arXiv 提交日为 2026-10-23；10 月 24 日及之后的新稿不在本次结果里。

Self-HPO 已写成 [项目调研报告](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md)。其余仍建议按这个顺序补报告：

| 候选 | 提交 | 发布方 | 代码 | 先看什么 |
|---|---|---|---|---|
| [VERSE](https://arxiv.org/abs/2610.02616) | 2026-10-02 | MIT、Amazon | MIT，[wzekai/VERSE](https://github.com/wzekai/VERSE) | 权重冻结。优化器同时改执行 Harness 和自己的提示、技能、工具、hook。留出任务 42.3% 对最强基线 39.2%，分布外 37.7% 对 29.3%。作者写明：没有执行验证时，优化器自我演化未变好 |
| [Harmony Harness](https://arxiv.org/abs/2610.15150) | 2026-10-10 | Google Cloud AI Research | 论文未给仓库 | 与 RRSI、Harness² 同组。功能与安全分目标，通用机制与基准适配分开演化。SecRepoBench 留出集的功能且安全通过率为 86.7 和 66.7，基线为 50.0 和 36.7。划分约 30 题，三次运行均值 |
| [RiseHarness](https://arxiv.org/abs/2610.27435) | 2026-10-20 | 腾讯 HY | 未找到公开仓库 | 权重冻结，分析同一配置下既成功又失败的任务，并向其他 Harness 框架借鉴实现。作者报告相对 Terminus-2，GPT-6-sol 的 Pass@1 提高 5.25 和 3.09 个百分点；DeepSeek-V4-Flash 四次都成功的任务比例提高 14 个百分点 |
| [CoEvo-RSI](https://arxiv.org/abs/2610.25078) | 2026-10-18 | 机构本次未逐一核对 | 未找到公开仓库 | Harness 变化后，从共享档案选择或合并模型检查点，再用监督微调对齐 |
| [HarnessPro](https://arxiv.org/abs/2610.26770) | 2026-10-19 | 清华、Z.AI、可灵等 | MIT，[pzs19/HarnessPro](https://github.com/pzs19/HarnessPro) | 优化时用生成测试打分，按通过率和成本留下轻、中、重三档。作者报告 heavy 相对其前作 RHO，三基准平均通过率高 2.0 个百分点，单任务成本低 26.1%。仓库放出的是选出的 Harness，搜索循环未逐文件核对 |

下面这些适合当作证据边界来读，本次不单独立项：

| 论文 | 提交 | 读它的原因 |
|---|---|---|
| [VideoHarness-SRSI](https://arxiv.org/abs/2610.19424) | v2，2026-10-16 | Meta。与本地腾讯 VideoHarness-RSI 并行，作者已写明。把验证结论拆成真实提升、验证集拟合、冠军膨胀和噪声。等权留出分相对提高 6.2%，验证–测试落差平均缩小 37.9%。[项目页](https://zihaolinqz.github.io/VHarness-SRSI/) |
| [Elicitation or Expansion?](https://arxiv.org/abs/2610.27889) | 2026-10-20 | 区分 Harness 增益是让已能做的题更稳，还是扩大可解任务集合 |
| [Are Self-Evolving Agents Continual Learners?](https://arxiv.org/abs/2610.25858) | 2026-10-19 | 在会漂移的任务流上比较 ReasoningBank、GEPA 和 Meta-Harness |
| [HGM-Dual](https://arxiv.org/abs/2610.30042) | 2026-10-21 | 把 HGM 式谱系搜索从编程转到长程规划，用诊断约束评测预算 |
| [Evolving Together, Failing Apart](https://arxiv.org/abs/2610.20845) | 2026-10-14 | 技能库与策略一起演化后，技能一换，策略会变脆 |

早前看过、仍不进入优先名单：阿里 Qoder 的 Better Harness（MIT，工作流诊断，未形成自动接受的搜索循环）、IQuest 的 ModularRSI（自有研究代码为 CC BY-NC）、Meta 的 HyperAgents（CC BY-NC-SA）、KRAFTON 的 WHALE（Apache-2.0，[krafton-ai/WHALE](https://github.com/krafton-ai/WHALE)，论文 [2609.00196](https://arxiv.org/abs/2609.00196) 仍为 2026-08-31 的 v1），以及 Recuris（[2608.24876](https://arxiv.org/abs/2608.24876) 仍为 2026-08-25 的 v1）。

## 项目索引

这里保留各项目报告的写作和本地验证状态；机构、开放范围、商用证据与推荐以页首分类为准。Meta-Harness、Self-Harness、MetaRSI-v1、RSI-Anything 与 PenguinHarness 已按模板写完；DGM 已按模板基于作者官方源码重写；RRSI 的既有报告保留原有结构。2026-10-15 新增 AIDE²、MASS、Dream-RSI 三份模板报告，分别展开持续研究效率改进、工作流与权重学习、历史树回放；公开范围、官方实验与教学案例分开标注。2026-10-16 新增 AutoSaddler、VideoHarness-RSI、Harness²、Beagle、Qwen-Planner-Agent 与 HarnessDev。前四个有可再分发实现；后两个只有论文和项目页面，未创建 `code/`。2026-10-26 新增 Self-HPO 的模板报告；同日检索到的其余候选仍记在上方阅读顺序末尾，尚未创建项目目录。2026-10-29 新增 RSIHub、Harness-Zero、Hermit 与 Terminal-RSI 的模板报告。Hermit 固定 `Infini-AI-Lab/hermit@2056e43`，官方离线教学配置已在本机跑通。Terminal-RSI 固定 `jyyang26/Terminal-RSI@8f1e700`，奖励单测已通过；RSR 数据管线不在这次发布里，论文分数未复现。同日完成 RSI Arena 报告，归档论文与固定版本模型制品；未复现训练。分类与推荐见页首。

各项目汇报稿面向领导汇报，2026-10-15 统一重写为“证据说明 → 0. 一句话结论（优化对象 / 改进信号 / 保留规则 / 结果）→ 1. 整体流程图 → 2. 各流程详解 → 3. 一个例子走完全部流程 → 附录”。流程图节点用 ①②③ 编号，第 2 节小节与第 3 节案例步骤使用同一编号；每个流程写输入、内部逻辑、输出，每个 Agent 在首次出现处给一张卡片（调用者/模型、系统提示要点、Query 构造、工具、输出格式、结束条件）。正文不用表格，免责说明集中在开头。完整提示词、工具 schema 和输入模板逐字移到各项目 `参考资料/汇报版提示词原文.md`，重写前的整份旧稿保存在 `参考资料/汇报版-旧版-2026-10-15.md`。MetaRSI-v1 汇报稿主线只讲论文 RSI² 循环，公开的 Genome author 单列为“开源代码现状”；`Model or Harness` 汇报稿明确它是失败归因研究，外部修复闭环另标为设想。

| 项目 | 源码 | 主报告 | 当前报告状态 |
|---|---|---|---|
| Meta-Harness | [code/](https://github.com/stanford-iris-lab/meta-harness/tree/8123ccabe2b19fa1123090b2e5f1bacc20963ce8) | [项目调研报告](Meta-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板重写；含单一 benchmark 从基线到候选复评的教学案例；[代码级报告](Meta-Harness/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/Meta-Harness%E4%BB%A3%E7%A0%81%E7%BA%A7%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) 归入参考资料 |
| RRSI | [code/](https://github.com/google-research/rrsi/tree/be50316e1db05914068a973f322770ef08ed7ba1) | [项目调研报告](RRSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 既有技术报告，含后续补充问答 |
| DGM | [code/](https://github.com/jennyzzt/dgm/tree/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2) | [项目调研报告](DGM/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板重写，基于作者仓库 `jennyzzt/dgm` 最新 `main` 快照 `a565fd2`（2025-08-13）；端到端案例以真实 initial Django 失败轨迹为起点，并逐步展示源码机制下的教学模拟，模型回复与 child 分数均明确标注；本机未运行模型/benchmark。LeMoZ ZIP 属独立实现，不作为官方源码依据 |
| Self-Harness | [code/](https://github.com/qzzqzzb/Self-Harness/tree/2720dbb3f52283684f4b85a1065d642df1779dd8) | [项目调研报告](Self-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按模板完成。2026-10-15 主报告与汇报版补充轨迹切分的作用和限制：全部阶段一次调用、无工具、字段截断、粗粒度边界与校验范围；模拟客户端验证调用行为，未验证切分收益。诊断到验收的库函数用教学数据跑过；Harbor 未跑。简介仍见[七项目报告第 2 节](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E4%B8%83%E4%B8%AA%E8%87%AA%E6%BC%94%E8%BF%9BAgent%E4%B8%8EHarness%E9%A1%B9%E7%9B%AE%E6%8A%80%E6%9C%AF%E8%B0%83%E7%A0%94-2026-10-14.md#2-self-harness归因提案回归验证) |
| MetaRSI-v1 / RSI² | [code/](https://github.com/CosmosMind-ai/RSI-Harness/tree/7bf09774bbe205956ec5a46e5f934602224cc437) | [项目调研报告](MetaRSI-v1/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板编写。论文循环与 RSI-Harness `7bf09774` 源码分开核对；算子实现未公开，未本地复现。2026-10-15 [汇报版](MetaRSI-v1/%E6%B1%87%E6%8A%A5%E7%89%88.md) 补充三算子关系、调度职责、Harness 多组件修改范围及 100 个 case 教学闭环；80/20 划分、数据量和成绩均为假设，持平的精简候选不发布 |
| Model or Harness | 无公开代码仓库 | [项目调研报告](Model%20or%20Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 按模板完成。详解 Judge 三轮的输入、取证工具、根因与标签判断、反思规则、输出交接及人工 gold 的使用时机；E24 展示 dossier→暂定归因→最终标签；逐轮对话为教学重构，外部优化闭环另标为扩展；未运行实验 |
| RSI-Anything | [code/](https://github.com/Gen-Verse/RSI-Anything/tree/8ba44cd73ec6f57b151ec06e2f71a0726adfb687) | [项目调研报告](RSI-Anything/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板编写，源码为官方仓库 `8ba44cd`（2026-10-13）。共享 `rsi` 只编排代码修复和 GUI；实验室与反应优化是冻结推理，免疫科学实现未发布。案例按 GUI 第 1 代源码走通，页面观测为教学构造，100 实例端点引自仓库结果表。本机只跑了不依赖模型的工作流与选择测试，未下载资产或运行 benchmark |
| PenguinHarness | [code/](https://github.com/Prism-Shadow/penguin-harness/tree/2b8116ce278656cbc184f7c40ceff1d358a87394) | [项目调研报告](PenguinHarness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板编写，源码为官方仓库 tag `v0.2.16`（`2b8116ce`，2026-10-14）。默认循环、OPRO、APE、ACE、AWM 都是 Skill，改 Agent State 文件，模型权重不动。案例为默认循环在内置 GDPevo Train 上走三轮（基线 → v2 接受 → v3 拒绝 → v4 平分拒绝），操作顺序来自官方教程与 Skill 原文，分数、Trace 与改动为教学构造。本机未运行模型、Harbor 或 benchmark。Sec A–E 的 32.7% 引自 benchmark 仓库 v0.2.13 结果页，是 stock agent 的一次通过率 |
| AIDE² | 完整官方实现未找到；旧 aideml 不作为 AIDE² 源码 | [项目调研报告](AIDE%C2%B2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板完成，依据论文 `2609.26457v1`。展开外层改 Harness、内层固定预算解搜索、Reviewer、私有 grade 与独立 ignition；自我加速未获确证。案例为教学构造，未运行模型或 benchmark |
| MASS | [code/](https://github.com/SakanaAI/mass/tree/fb403581bed2c974b3f99e7236224169da643079) | [项目调研报告](MASS/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板完成；官方 `SakanaAI/mass@fb403581`，论文 `2610.12176v1`。区分论文 elite 比较与当前 fixed-reference/champion 实现；覆盖 Agent 协议、18 次收集、15/1 划分和 LoRA。离线测试 11 项通过、1 项缺依赖跳过；未训练或复现 benchmark |
| Dream-RSI | [新官方实现](https://github.com/google-research/dream-rsi)已发布；本地仍仅有[旧材料快照](https://github.com/zhengkid/Dream-RSI/tree/4149ea9181ab1db80f85717ffda2c9f0f130e85b)，未接入 `code/` | [项目调研报告](Dream-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 旧报告已按统一模板完成，依据论文 `2609.14858v2`，作者材料仓库 `4149ea91`；2026-10-29 查到新官方实现 `8ec35bd`（Apache-2.0），代码深研待补。展开 prefix-only 回放、质量–成本评分、策略选优与在线再部署；六节点案例的数值计算已本地核验，非官方实验复现 |
| AutoSaddler | [code/](https://github.com/microsoft/AutoSaddler/tree/e841543ce6cf6bdf690e65134b12a829ec9f66d1) | [项目调研报告](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-19 深化流程并新增末尾 Agent 详解：三类优化会话、任务 ReAct Agent、子任务抽取/语义 judge、可选 hook；逐项说明系统指令、工具、输入和输出。固定 `e841543`，补充配置固定的 Meta-ARE 源码。官方 fake 已实际执行一轮（54 事件、3 会话、8 rollout，开发分 1.0），完成态重入一致；脱敏真实失败 fixture 已正规化，相关 41 项测试通过。未调用付费模型或复现论文实验。共用模板新增第 5 栏 |
| VideoHarness-RSI | [code/](https://github.com/Tencent/VideoHarness-RSI/tree/3facc34db426310e27e2f50770e165920131ddc8) | [项目调研报告](VideoHarness-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板编写，源码为 `Tencent/VideoHarness-RSI@3facc34`（2026-09-07）。冻结 Qwen3-VL-8B，搜索改 `VideoMemoryHarness`；外层循环派生自 Meta-Harness。案例使用仓库提交的 AKS 种子账本：49.7% 到 `cardinality_ledger` 的 58.3%（204/350）。held-out 54.8% 引自 README，本机未下载视频、未启动 VLM |
| Harness² | [code/](https://github.com/google-research/harness2/tree/1cfe254e8d25b15f37048c3730134686abe60335) | [项目调研报告](Harness2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-17 按模板深度重写，固定 `google-research/harness2@1cfe254`。10 节流程逐项核对真实数据流、双模式预算、校验回退、仅合成结果采纳及经验结构验收；公开完整阶段提示词。Python 3.12.14 下官方 5 项测试通过；k=1/2 两题两模式 demo 实跑并归档，含匿名映射及下一题读库证据。论文成绩与本机验证分列，未复现专业 benchmark；追问 4.2 新增退款账单案例，归档 16 次完整 mission、输入和脚本返回，明确 system/query 实际角色。2026-10-30 追加追问 4.8–4.15，并在第 5 节按会话写清解题、提案、合并、选择、反思的职责、query 与可见文件 |
| Beagle / DarwinX | [code/](https://github.com/SalesforceAIResearch/Beagle/tree/c0fd3482d7e1d0f69a9b4b9936d989eb80fe53bd) | [项目调研报告](Beagle/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按统一模板编写，源码为 `SalesforceAIResearch/Beagle@c0fd348`（2026-10-14）。DarwinX 要求子代保住已解决任务并至少新解决一题。案例是官方 OpenCode 烟测配置，未运行。README 的 Monet 与 OSWorld 成绩是作者结果，Monet 源码不在仓库内 |
| Qwen-Planner-Agent | 无实现仓库；网站仓库不作为 `code/` | [项目调研报告](Qwen-Planner-Agent/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按论文 `2609.29892` 编写。阿里 Token Hub。线上 Harness 组装上下文，模型和指令的修改在线下审阅后版本化。表 2 的内部集由 82.67 到 88.50 是作者结果。未复现 |
| HarnessDev | 无公开实现 | [项目调研报告](HarnessDev/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 已按论文 `2609.01437` 编写。ByteDance Seed 等。Creation 从零分弱种子搭 Harness，Evolution 只用指定反馈集改代码。表 6 的分数是作者结果。未复现 |
| Self-HPO | [code/](https://github.com/MSR-Orchard/Self-HPO/tree/3c3d0bd93a8a5a72399c855783460b141ea27d49) | [项目调研报告](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-26 按模板写成。固定 `MSR-Orchard/Self-HPO@3c3d0bd`（2026-10-19），论文 `2610.22791` v1。H-step 由当前策略经 Claude Code 追加一个机制，门槛和 +1 个百分点规则决定父代；P-step 冻住 Harness 做 50 次 GRPO。教学两题跑过 `record_result.py` 与 `parent_check.py`。未调用模型、沙箱或复现 README 的 64.8% |
| RSIHub | [code/](https://github.com/simple-agent-lab/RSIHub/tree/d6554299c58bf0fe2db04ddda0277f9db67ea680) | [项目调研报告](RSIHub/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-29 按模板写成。固定 `simple-agent-lab/RSIHub@d655429`（2026-10-27），论文 `2610.32253`。`evolve run` 在冻结评测器上循环 select 到归档；recipe 只换算子和可变表面。案例按官方离线夹具说明 Hill Climb 的一代，测试要求 Linux seccomp，本机未跑。论文最大总体增益 13.5 个百分点是作者结果 |
| Hermit | [code/](https://github.com/Infini-AI-Lab/hermit/tree/2056e435d4be138358872208c3b233890cecf74c) | [项目调研报告](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-29 按模板写成。固定 `Infini-AI-Lab/hermit@2056e43`（2026-10-28），Apache-2.0，版本 0.1.0。训练改外部适配器，规格检查后提交；GEPA、SkillOpt 等在 Evolver 内选版本。官方 Quick Start 已实际跑完：留出均分由 0 到 1，并部署到 Codex 与 Claude Code 工作区。未启动这两个宿主，未复现 benchmark |
| Harness-Zero | [code/](https://github.com/metaevo-ai/harness-zero/tree/8697d54462e45caaa239b0a999acacd36399435b) | [项目调研报告](Harness-Zero/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-29 按模板写成。固定 `metaevo-ai/harness-zero@8697d54`（2026-10-26），论文 `2609.24974`。三轮演化只改学生侧银行；收集时学生用固定的最小 Harness，审查者在执行前通过或整段替换。案例用 `uspto-train-000` 的题目走查已提交的答案文件守卫，审查回复是教学构造。未调用模型或复现 README 的 44.3% |
| RSI Arena | 完整平台/训练源码未找到；公开模型与配置 | [项目调研报告](RSI%20Arena/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-29 按模板完成两阶段自主后训练与真人反馈调研；论文 `2610.33624v1`，已归档四个固定版本模型卡/配置。区分研究 Agent、被训练助手与裁判；未运行训练、推理或独立评测 |
| Terminal-RSI | [code/](https://github.com/jyyang26/Terminal-RSI/tree/8f1e700fa1a68b1deb5cf350c2dafc7dc6fe00e8) | [项目调研报告](Terminal-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | 2026-10-29 按模板写成。固定 `jyyang26/Terminal-RSI@8f1e700`（2026-10-25），论文 `2610.22192` v1。RSR 只更新 actor，critic 权重带过监督后再校准。仓库含 RPR 配方；RSR 数据管线未发布。奖励单测 8 项通过。论文四套等权平均 50.58% 是作者结果 |

### 汇报版

| 项目 | 汇报稿 |
|---|---|
| DGM | [汇报版](DGM/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| Meta-Harness | [汇报版](Meta-Harness/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| MetaRSI-v1 / RSI² | [汇报版](MetaRSI-v1/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| Model or Harness | [汇报版](Model%20or%20Harness/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| RRSI | [汇报版](RRSI/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| Self-Harness | [汇报版](Self-Harness/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| RSI-Anything | [汇报版](RSI-Anything/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| PenguinHarness | [汇报版](PenguinHarness/%E6%B1%87%E6%8A%A5%E7%89%88.md) |
| AIDE² | 暂无汇报版，见[项目调研报告](AIDE%C2%B2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| MASS | 暂无汇报版，见[项目调研报告](MASS/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Dream-RSI | 暂无汇报版，见[项目调研报告](Dream-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| AutoSaddler | 暂无汇报版，见[项目调研报告](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| VideoHarness-RSI | 暂无汇报版，见[项目调研报告](VideoHarness-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Harness² | 暂无汇报版，见[项目调研报告](Harness2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Beagle / DarwinX | 暂无汇报版，见[项目调研报告](Beagle/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Qwen-Planner-Agent | 暂无汇报版，见[项目调研报告](Qwen-Planner-Agent/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| HarnessDev | 暂无汇报版，见[项目调研报告](HarnessDev/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Self-HPO | 暂无汇报版，见[项目调研报告](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| RSIHub | 暂无汇报版，见[项目调研报告](RSIHub/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Hermit | 暂无汇报版，见[项目调研报告](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Harness-Zero | 暂无汇报版，见[项目调研报告](Harness-Zero/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| RSI Arena | 暂无汇报版，见[项目调研报告](RSI%20Arena/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |
| Terminal-RSI | 暂无汇报版，见[项目调研报告](Terminal-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) |

## 模板与维护约定

报告以 [项目调研报告模板.md](%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A%E6%A8%A1%E6%9D%BF.md) 和 [AGENTS.md](AGENTS.md) 为准，依次写“1. 流程 → 2. 逐步说明 → 3. 一个例子走完全部流程 → 4. 追问记录 → 5. 流程涉及的 Agent 详解”。流程图、逐步说明和案例使用相同节点名；实际调用的 Agent 单独说明 system、工具、输入、输出及消费方，长原文归档到参考资料。没有实现的部分明确写未公开或未核实。

新增或更新项目时：

1. 创建项目目录与主报告；源码用 `code/` 或相对符号链接接入，避免重复克隆。只有材料或模型制品时不创建伪源码入口。
2. 固定代码 commit/tag 或论文版本，分别标注源码事实、作者结果、本地验证和教学构造。
3. 同步本页分类表中的机构、代码开放范围、许可证、商用证据、阅读优先级及下方报告状态；每个项目只放入一个主分类。
4. 商用结论附官方来源，并区分本项目与相关产品；未找到证据时写“未见项目级案例”，不直接写“没有商用”。
5. 新发布代码与旧报告不一致时注明新旧时点和待补项；更新链接并核对本地文件可达。

## 综述与共用资料

- [Harness 优化的共性（2026-10-15）](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/RSI%E9%80%9A%E7%94%A8%E6%B5%81%E7%A8%8B%E4%B8%8E%E9%A1%B9%E7%9B%AE%E5%B7%AE%E5%BC%82-2026-10-15.md)：用「任务执行 → 归因器 → 实现 Harness」概括当前 Harness 优化的公共循环，并列出各项目在写什么、怎样留下。权重更新、探索策略和纯归因研究单独标出。
- [近期 RSI 论文调研报告（2026-10-15）](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E8%BF%91%E6%9C%9FRSI%E8%AE%BA%E6%96%87%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A-2026-10-15.md)：12 篇精选论文，重点覆盖 2026 年 8—10 月；已完成版本核对、方法与实验比较，含阅读顺序和证据边界，未独立复现实验。2026-10-26 的新增候选记在本页 [尚未写报告](#2026-10-26-检索到尚未写报告) 一节，尚未另写综述。
- [面向 Agent RSI 框架的项目筛选与架构参考](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/agent-rsi-framework-selection-2026-10-12.md)
- [RSI 项目全景调研与综述整合](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/rsi-project-survey-2026-10-12.md)
- [七个自演进 Agent 与 Harness 项目技术调研](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E4%B8%83%E4%B8%AA%E8%87%AA%E6%BC%94%E8%BF%9BAgent%E4%B8%8EHarness%E9%A1%B9%E7%9B%AE%E6%8A%80%E6%9C%AF%E8%B0%83%E7%A0%94-2026-10-14.md)
- [共用参考资料目录](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/)
