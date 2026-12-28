---
title: 七个自演进 Agent 与 Harness 项目技术调研
type: research
tags: [agent, harness, recursive-self-improvement, agent-evaluation, world-model]
created: 2026-10-14
updated: 2026-10-14
---

# 七个自演进 Agent 与 Harness 项目技术调研

调研截点：2026-10-14。本文核对论文、项目主页和可查到的公开代码，重点说明技术机制、步骤输入输出、运行方式及 Agent prompt/tool/query。论文结果是作者报告；本文没有独立复现。

## 结论先行

这七项不是七个同类自进化 Agent。Prime Agent、Self-Harness、RSI-Anything、ReHarness、ScholarEvolve、DGM 都有跨任务保留改进的机制，但修改对象和验收方法不同。Model or Harness 是失败归因 taxonomy，用于判断应修模型、Harness、环境还是评测器，本身不负责更新 Agent。

- Prime Agent 让模型使用持久 REPL 处理大上下文、递归调用子 Agent，并把轨迹中有用经验写入 typed harness state。
- Self-Harness 聚合重复失败，提出小范围 Harness 改动，再用 held-in 与 held-out 回归门决定是否保留。
- ReHarness 根据新任务结果回头修订此前取出的反思，再将更新状态用于未来任务。
- RSI-Anything 用 JEPA 世界模型预测候选行动结果，以外部反馈更新策略/工作流或预测器，并验收更新后的组合。
- ScholarEvolve 从研究论文抽取机制，把机制实现为 Harness 模块候选，并测试模块组合。
- DGM 修改 coding agent 自身代码，通过 benchmark 评测后保存仍具备自修改能力的 agent 谱系。
- 多数工作固定底座模型，只修改 prompt、memory、tools、workflow 或 Harness 代码；保留经验本身不代表模型权重更新。

| 项目 | 修改对象 | 反馈与晋级 | 公开状态 |
|---|---|---|---|
| Prime Agent | 持久 REPL / Continual Harness 状态 | 轨迹归纳为 prompt notes、memory、skills、子 Agent specs | 官方仓库与安装器 |
| Self-Harness | Agent Harness 配置和运行规程 | 同一 evaluator 下的两组回归 | 论文仓库；有 Hermes 适配 |
| Model or Harness | 失败交互边与责任组件 | trace 归因到模型、Harness、工具、环境或 grader | 论文 taxonomy，不是运行平台 |
| RSI-Anything | 策略/工作流 + world model | 预测排序、真实反馈、组件和组合验收 | 官方多领域代码 |
| ReHarness | reflection/memory 文本 | 当前任务效果反向修订已检索反思 | 论文方法；未找到官方代码链接 |
| ScholarEvolve | 五类 Harness 模块及组合 | 文献机制驱动变更，validation 配对评估 | 论文方法；未找到官方代码链接 |
| DGM | coding-agent 自身代码和 archive | benchmark 分数、父代抽样、保留可自修改子代 | 官方代码与入口脚本 |

## 1. Prime Agent：可编程上下文与持久 Harness

项目是面向长程编程与研究任务的 RLM harness。[论文](https://arxiv.org/abs/2608.23552) · [官方代码](https://github.com/PrimeIntellect-ai/prime-agent)

论文按四层描述 Agent 可用信息状态：L0 模型权重、L1 当前 prompt/context、L2 持久 Python REPL 与递归子 Agent、L3 磁盘历史/记忆/技能/角色规格。RLM 的核心是上下文不必整体塞入一次 prompt：模型可把材料存为 REPL 变量，用 Python 检索、切分、聚合，再递归调用子 Agent。上下文管理因此变成模型可编程访问的外部状态。

Continual Harness 将运行经验写为有类型、带版本的状态：prompt notes 存行为规则，memory 存事实，skills 存可复用过程，subagent specs 存角色分工。条目可 CRUD 并记录来源；默认局部于会话，明确保存为全局状态后才供未来会话使用。/refine 可分析相关轨迹并在 turn 边界应用补充规则，记录触发与目标效果，支持回滚。基础 system prompt 不变，模型权重也不变。

daemon 会话、断线重连、上下文压缩、预算控制、persistent goal、heartbeat 和子会话记账支持长任务。重点是减少运行时丢状态造成的假失败，同时让模型自行决定策略。

论文报告它在 ARC-AGI-3 RHAE Best@1 上从 30% 提升到 95.5%，并比较长上下文、coding、GPU kernel、emulator construction 等任务。这是完整 harness 下模型使用持久状态和 test-time compute 的端到端结果，不是模型权重训练结果。

~~~bash
curl -fsSL https://app.primeintellect.ai/prime-agent/install.sh | sh
cd /path/to/repo
prime-agent
~~~

首启 /login 后从目标目录启动。输入为用户任务、项目文件与工具环境；输出为 patch、工具结果、最终答复和事件轨迹。/goal 保存目标；/autonomous 限制持续运行预算；/refine 归纳经验。

论文和 README 没有提供跨任务通用的逐字 system prompt。模型调用由不可变 base prompt、用户任务、tool schema 与补充状态组成。解释机制用的示例增量规则：

~~~text
处理时间或单位解析器时，检查旧格式兼容性，并为组合格式加入测试。
按照实际测试退出码报告结果；不允许把失败测试总结为通过。
~~~

内置模型工具以持久 Python REPL 为核心；文件、shell 和工具调用可由代码触发。递归子 Agent 通过 rlm.spawn 接收角色和 task，作为父 Agent 的函数调用返回。query 是用户任务；子 Agent task 是分工指令。

## 2. Self-Harness：归因、提案、回归验证

Self-Harness 固定模型 M 和 evaluator E，只演化 Harness h。[论文](https://arxiv.org/abs/2606.09498) · [论文代码仓库](https://github.com/qzzqzzb/Self-Harness)

每轮以当前 Harness 运行任务，获得 task、trace、answer 和 verifier outcome。对失败轨迹，evaluator 生成结构化签名，包含末端 verifier 原因、Agent 行为的因果作用和可复用机制。按签名聚类产出 evidence bundle，避免把“缺文件”和“测试失败”等不同根因混成同一类。

同一个固定模型切换 proposer 角色，读取 evidence bundle、当前可编辑面、需保留的成功行为和历史尝试，平行提出 K 个不同且尽量小的候选。每个候选说明修改 hook、预期行为、受影响任务和回归风险。之后同一模型/evaluator 在 held-in 与 held-out tasks 重跑候选。两侧都不退化且至少一侧严格提升才接受，否则拒绝。模型、解码、工具和 evaluator 固定，以隔离 Harness 变化效果。

论文初始 Harness 基于 DeepAgent SDK，含短任务提示、filesystem 和 shell 工具；可改 instruction、tool、verification 等声明配置点。模型特定失败会导致不同更新，例如避免重复失败命令、检查任务产物、保存 shell 环境变量。

论文在 Terminal-Bench-2.0、SWE-bench Verified 和 AppWorld 上使用 MiniMax M2.5、Qwen3.5-35B-A3B、GLM-5，共九种模型/benchmark 组合。报告所有最终 Harness 均提高 held-in 与 held-out 通过率，最大相对提升为 132%。该结果说明同一 Harness 机制需要针对模型和 benchmark 调整。

作者仓库含 workflow、diagnosis、proposer 和 evaluation 代码。一个 Hermes 第三方适配提供可运行入口，但不等于论文实验复现：[Hermes Self-Harness](https://github.com/lesterppo/hermes-self-harness)。

~~~bash
git clone https://github.com/lesterppo/hermes-self-harness.git
cd hermes-self-harness
./install.sh
hermes self-harness evaluate --benchmark tests/benchmark_v1.json
hermes self-harness run --benchmark tests/benchmark_v1.json --rounds 3 --proposals 2
hermes self-harness analyze results.json
~~~

输入是 benchmark task、train/test split、执行 prompt、setup/verifier、当前 Harness 和 trace。输出是失败簇、候选修改、回归分数、accept/reject 和 Harness 版本快照。Hermes 适配能修改 AGENTS/system prompt、skills、runtime policy 和配置。执行 agent 用文件、shell、pytest；proposer JSON 经 hook parser 检查再运行候选。

论文没有跨模型通用逐字 system prompt。作者代码中的 proposer prompt builder 要求只使用训练侧证据、候选机制不同、返回严格 JSON、说明收益与 regression guard，并排除 holdout 证据。示意角色提示：

~~~text
根据训练侧失败证据和允许编辑面提出最小 Harness 变更。
指出失败簇、目标 hook、行为假设、需保留的通过行为与回归风险。
只返回符合 schema 的 JSON；不可引用 holdout/test 轨迹。
~~~

提案 context 是 evidence bundle、可编辑面、当前评测观察和已有候选，不是单一用户 issue。工具调用依 benchmark 环境而定，proposer 的 JSON 由程序解析与验证。

## 3. Model or Harness：判定责任组件和干预位置

论文名为 *Model or Harness? An Interaction-Centric Taxonomy for Localizing Agent Failures*。[论文](https://arxiv.org/abs/2607.28802)

相同的外部失败可能由不同组件导致。若测试 wrapper 吞掉 pytest 错误，模型没有观察到失败，根因在 tool/Harness；若工具如实返回 AssertionError，模型却说通过，根因在模型与工具交互的模型侧。论文将系统拆成 model、owner、grader、third party、context、memory、tool、local environment、external environment 等组件，定义 41 类 failure modes。

归因规则从最终 fail 倒找“最早发生且后续未恢复”的事件，确定交互边、责任侧和故障类型，再映射到模型训练、Harness/tool 修复、环境修复或 grader/benchmark 修订。论文用 agent-as-a-judge 测可复现性：judge 通过只读 WebSearch、WebFetch、Bash、Read、Grep、Glob 查看原始证据，分三轮重建证据、分类、消歧；GPT-5.5 类别 κ=0.76。论文正文把工具未传递错误等问题标为 tool—model 交互边。Taxonomy 是描述性分类，不统计线上故障率，judge 也会分错。

没有通用运行命令。输入是 trace、用户意图、工具调用/返回、prompt/context/memory 状态、grader 和源码证据；输出是根因、taxonomy 标签、证据位置和修复归属。示意 system-role：

~~~text
只根据 trace 分类。先按时间重建事件，找最早未恢复的错误，再按 taxonomy
输出交互边、责任侧、failure mode、证据位置和应修改组件。
区分模型忽略错误与工具未传递错误；证据不足时标出不确定。
~~~

示例 query：“解释 Agent 为什么误报 pytest 成功；核验它是否收到完整 stderr 与退出码，再按 taxonomy 标注责任侧。”工具只读查看证据，不调用被调查的编码 Agent 去修任务。

## 4. RSI-Anything：预测候选结果，用真实反馈改进策略与预测器

RSI-Anything 是基于 JEPA-Anything 的跨领域框架，覆盖代码修复、GUI、实验室规划、反应优化和免疫科学。[论文](https://arxiv.org/abs/2610.13912) · [官方仓库](https://github.com/Gen-Verse/RSI-Anything) · [按源码核对的项目调研报告](../RSI-Anything/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md)

每个领域定义状态、候选 action、world-model adapter、verifier、utility、约束和预算。系统持有策略 θ 和世界模型 φ。JEPA-Anything 把当前 state/context 编码成 latent state，action-conditioned predictor 根据候选行动预测下一 latent state，再由 readout 得到结果分布。OPF 将 latent 目标拆成互补因素分别预测，再合成整体预测。verifier 记录有效性、效用、不确定性和证据来源。

闭环为：策略提候选 → 世界模型预测后果/短程 rollout → verifier 排除不合法候选 → selector 按 utility 和不确定性选预算内的候选 → 外部执行获得真实结果 → 反馈用于 policy/workflow 更新及预测可靠性检查 → 分别验收组件和策略—模型组合。策略变化可能造成分布漂移，模型变化也会重排候选，因此需要组合验收。预测、模拟、真实外部观察保留不同 provenance。

代码修复每轮提出四个候选 patch，world model 按执行类别概率排序后运行一个。论文报告固定 coder 时静态 verifier 26.3%，预测选择 29.2%，再适配预测器 31.2%，测试用量相近。

~~~bash
git clone https://github.com/Gen-Verse/RSI-Anything.git
cd RSI-Anything
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
rsi tasks
rsi assets code_repair --profile full --output assets
rsi plan --config configs/code_repair/default.json
rsi run --config configs/code_repair/default.json
~~~

输入是任务、代码/上下文、候选生成 policy、JEPA checkpoint、verifier 和预算；输出是候选、预测排名、真实测试结果、预测—观察记录和保留版本。Code repair policy 是固定 coder，不一定是自治 function-calling Agent。论文未发布通用 system prompt，示意 query：

~~~text
针对任务和当前程序生成一个候选修订，满足接口与旧行为约束。
输出候选程序；不要声称未运行的测试已经通过。
~~~

coder 负责候选，测试执行器给真实结果，world-model adapter 预测候选后果；后者不取代外部测试。

## 5. ReHarness：后续反馈回头修改旧反思

ReHarness 是 *Recurrent Harness for Agentic Continual Learning*。[论文](https://arxiv.org/abs/2610.12668)。另有同名 npm workflow compiler [bes-dev/reharness](https://github.com/bes-dev/reharness)，不是该论文项目。

固定 LLM 分别扮演 Decision π_D、Memory π_M、Revision π_R。memory state 保存历史 reflection 和 source trajectory。新 query 由 Qwen3-Embedding-8B 检索 top 5 reflection，决策 agent 产生 answer，环境给 reward。之后 revision agent 对本轮使用的每条旧反思，读取其来源轨迹与当前任务结果，修正过度泛化、加适用条件或补回来源轨迹已有证据。新事实必须来自旧反思 source trajectory；当前 reward 只能评价旧反思有没有用。memory agent 再写当前实例的反思，完成“前向读取—反向修订—前向写入”。

论文在 CL-Bench、MemoryBench、MemoryArena 三个持续学习基准和 Claude、GPT、Gemini 三类 backbone 上评测，报告总体平均 normalized gain 为 0.240，并报告相对所列基线的统计显著优势。各任务收益并不相同；reward 噪声越大，旧反思的反向归因越困难。

论文例子：前一任务是降序，记忆“大数放前”；后续任务为升序，该反思导致错误。系统将旧反思修订为“大数放前仅在降序适用”，同时写入“小数放前仅在升序适用”。这区别于 append-only memory。协议在线单次消费，不 replay 旧任务、不用 validation set、不更新权重；reward 噪声会削弱修订效果。

输入是当前 query、top-k reflections、各自 source trajectory、当前 answer/action 与 reward。输出是修订旧 reflection、新 reflection、新 harness state。论文附录提供三角色 prompt，以下为角色摘要而非逐字原文：

~~~text
Decision：根据当前任务和相关历史经验作答，只在适用条件成立时应用历史规则。
Revision：基于旧反思、来源轨迹和当前效果修订；新增事实必须来自来源轨迹。
Memory：保留当前轨迹中有证据、可复用且边界明确的经验，避免特例泛化。
~~~

retrieval tool 是 embedding top-k，执行工具由 benchmark 提供（如数据库、网页、应用 API）。query 是 stream 当前任务。论文未找到官方 CLI/repo，运行需实现三类模型调用、memory store、检索和 reward adapter。

实现时每个 stream 可按以下伪代码顺序推进：

~~~python
relevant = memory.retrieve(query, top_k=5)
answer, trace = decision_agent(query, relevant, environment_tools)
reward = evaluator.score(query, answer, trace)
revised = []
for reflection in relevant:
    revised.append(revision_agent(
        reflection, reflection.source_trace, trace, reward
    ))
new_reflection = memory_agent(trace, revised)
memory.commit(revised, new_reflection)
~~~

## 6. ScholarEvolve：从研究文献找机制并实现为模块

ScholarEvolve 论文全名 *Learning from Research: Toward Lifelong Agent Harness Evolution*，发布于 arXiv 2026-09-30。[论文](https://arxiv.org/abs/2609.40169)

Harness 拆成五个带接口的模块：tool interface、context management、skills、memories、agentic workflows。输入包含 evolve split 的成功/失败轨迹、当前模块源码/接口、固定 backbone 和互相隔离的 validation/test split。Auditor 将失败区分为 agent 可修复或 environment；research model 将重复失败抽象为 capability gap，并针对每个模块生成 broad capability query 与 focused mechanism query。

系统检索论文标题/摘要，去重后用 topic modeling 合并同机制论文、保存证据摘录并过滤已有能力。按 topic round-robin 选择，减少预算集中到相似方法。Research Agent 读论文、附录和作者代码，产出 mutation blueprint：来源机制、适用假设、目标模块接口、需要的状态/产物、运行步骤与终止条件。Coding Agent 只改目标模块；其他模块不动；运行 import、接口、持久状态和 action 格式的 health probes。

各模块候选先在 validation split 上评测，再从单模块结果建立组合 shortlist；最终对完整 Harness 实际评测，捕获交互效果。配对 task bootstrap 下界大于 0 才更新 champion。新论文可启动下一代。AppWorld 用 90 个训练任务 evolution、57 个 dev validation、168 Normal 与 417 Challenge test。论文报告 Qwen3.5-27B Challenge TGC 从 49.6% 到 63.6%；GPT-5.4-mini 在 τ²-Bench Telecom Pass@1 从 72.7% 到 81.9%。论文固定任务 backbone，使用 GPT-5.4 经 Codex 执行 harness 搜索。未找到论文官方代码链接，不能将方法论文等同一键软件。

角色包括 auditor、research model/research agent、coding agent、benchmark evaluator。论文未给统一通用逐字 prompt，示意 research role：

~~~text
只依据论文方法、附录与作者代码总结机制。映射到指定 Harness 模块与接口，
列出输入、状态、输出、适用假设、实现步骤和验收条件。
区分论文原机制与宿主适配。
~~~

示例 capability gap：“测试失败反馈未与 patch 对应起来”。演示检索 query：tool feedback handling in coding agents、automated test generation from task specifications、iterative repair using test diagnostics。这些是本报告构造的 query，不是论文固定词串。输出依次为来源论文、topic、blueprint、模块 diff、健康检查、组合分数和新 champion。

## 7. DGM：修改 coding agent 自身代码并保留多条谱系

Darwin Gödel Machine 不试图形式证明自修改必然有益，而通过 benchmark 实测并保存 agent archive。[论文](https://arxiv.org/abs/2505.22954) · [官方代码](https://github.com/jennyzzt/dgm) · [Sakana 介绍](https://sakana.ai/dgm/)

初始 coding agent 由冻结基础模型驱动，能读/改/执行代码。它既解普通编码任务，也把自改写成一个编码任务：修改自身 prompt、tool、文件编辑方式和 workflow。每轮从 agent archive 抽父代，抽样兼顾性能和探索性：性能高更容易被选，子代少的谱系获得 novelty bonus，未满分候选都有非零概率。父代分析自身 benchmark 日志，提出能跨任务复用的功能提案，再自行实现。

论文的父代权重可写为：性能分 α 经 sigmoid 缩放后乘 novelty bonus 1/(1+n)，其中 n 是仍可工作的子代数；采样概率 p 与该乘积成正比。实验设 sigmoid 参数 λ=10、中心 α₀=0.5；每轮 SWE-bench 并行改进 k=2 个父代，Polyglot 为 k=4。该策略同时利用高分父代和少探索谱系。

候选须编译并保留编辑 codebase 能力才进入档案；先做小规模能力检查，通过者扩大评测。得分暂时不高的可运行版本仍可能作为未来 stepping stone。论文中 archive parent-selection 外循环保持固定，并未被 DGM 自己重写。作者报告 80 轮后 SWE-bench 20%→50%，Polyglot 全量 14.2%→30.7%。

仓库要求 API keys、Docker、benchmark 数据，入口：

~~~bash
python DGM_outer.py
~~~

输入是初始 agent repo、benchmark suite、迭代数和模型配置；每轮还有父代版本、评测日志、诊断结果和自修改任务。输出是候选源码 patch、benchmark 分数、archive 节点及父子关系。基础工具是 bash 与 editor；benchmark evaluator 负责隔离运行候选。

工具参数结构是显式的。Bash 工具接收 command 字符串；editor 工具接收 command（view/create/edit）和绝对 path，create/edit 还接收 file_text。典型调用含义如下：

~~~json
{"tool_name":"bash","tool_input":{"command":"pytest -q tests/test_duration.py"}}
{"tool_name":"editor","tool_input":{"command":"view","path":"/repo/parser.py"}}
~~~

Coding agent query 含仓库目录、problem description、test description。另一个 diagnosis model 读取 coding-agent 实现、执行日志、原 issue、预测 patch、private test patch 与评测结果，输出 JSON：日志摘要、潜在改进、一个选定改进、实现建议和 issue 描述。诊断与执行分开，后者由父代 coding agent 实现。[诊断 prompt 源码](https://raw.githubusercontent.com/jennyzzt/dgm/main/prompts/self_improvement_prompt.py)

例子中的 diagnosis query（方法摘要，非逐字源码）：

~~~text
Agent 收到了 pytest 对组合时长的断言失败，却最终报告成功。
分析日志和 Agent 实现，提出一项跨仓库可复用的能力增强，不要修当前 issue 特例。
输出日志摘要、方案、需要改的工具/workflow 和可提交的工程任务描述。
~~~

外层 query 是改进 coding agent；内层 query 才是修复组合 duration parser。二者不可混为一个 prompt。

## 8. 贯穿七个项目的完整流程例子

统一任务：parse_duration("1h30m") 应返回 5400 秒，且不破坏 30s、5m。当前实现只取最后匹配片段，输出 1800；Agent 改了正则，但 pytest 仍报错，Agent 却误报通过。

| 项目 | 输入 | 执行/Agent/tool | 输出 |
|---|---|---|---|
| Prime Agent | repo、issue、代码、测试 | REPL 检索与分析；rlm.spawn 让子 Agent 审查兼容测试；file/shell 改代码并运行 pytest；/refine 总结误读 exit code 经验 | patch、测试轨迹、local prompt note/skill |
| Self-Harness | 多任务失败 trace、held-in/out task、Harness editable surfaces | evaluator 聚类“失败测试已返回但被忽略”；proposer 修改 verification hook；候选重跑两组任务 | failure bundle、JSON proposal、两组回归分数、accept/reject 与新版本 |
| Model or Harness | 原始 stdout/stderr、exit code、最终答复、grader | 只读 judge 先重建时间线，再找最早未恢复错误、按 taxonomy 分类 | 若模型看到断言却忽略，标 tool—model / fault:model / Tool Feedback Neglect；若 wrapper 丢错，归 tool |
| RSI-Anything | 任务状态、四个 patch 候选、JEPA checkpoint、测试 verifier、预算 | coder 产候选；world model 排序；执行器跑候选；按可靠性与组合标准验收更新 | 候选排名、真实测试、预测—观察记录、保留 policy-model pair |
| ReHarness | query、top-5 reflection、来源轨迹、当前 reward | π_D 修任务；π_R 把旧“取最后片段”增加单段边界；π_M 写多段累计新经验 | 修订旧反思、新反思和新 memory state |
| ScholarEvolve | 多条失败 trace、模块接口、论文、evo/validation split | auditor 找 gap；Research Agent 出论文机制 blueprint；Coding Agent 只改单模块；跑健康检查和组合验证 | paper/topic 来源、模块候选、health check、组合分数、新 champion |
| DGM | agent repo、父代日志、评测 patch/结果、archive | diagnosis model 提议通用 test-status verification；父代 agent 用 bash/editor 改自身 workflow/tool；候选跑 benchmark | Agent patch、得分、archive 节点和 lineage |

七种系统的输出不能互换：ReHarness 更新文字反思，Prime 保存运行辅助状态，Self-Harness 保存通过 held-out 门的 Harness 修改，ScholarEvolve 把论文机制变成模块，RSI-Anything 保留策略—模型组合，DGM 保存代码谱系；Model or Harness 只给归因标签与修复方向。

## 9. 重要边界

1. 写入 memory 不自动构成有效学习；需确认未来检索到了并影响行为。
2. Harness 演化不等于底座权重更新。
3. world-model 预测不等于真实测试；RSI-Anything 分开记预测与外部反馈。
4. LLM judge 也会归因错；分类要回查 trace。
5. DGM 外层 archive/抽样机制仍固定，不应说整个自改进方法都会自我改进。
6. 项目开放程度不同：Prime Agent、RSI-Anything、DGM 有较清楚运行入口；Self-Harness 有论文代码与第三方实现；ReHarness、ScholarEvolve 主要是论文方法；Model or Harness 是 taxonomy。

## 参考来源

- Prime Agent：[论文](https://arxiv.org/abs/2608.23552) · [仓库](https://github.com/PrimeIntellect-ai/prime-agent)
- Self-Harness：[论文](https://arxiv.org/abs/2606.09498) · [仓库](https://github.com/qzzqzzb/Self-Harness) · [Hermes 实现](https://github.com/lesterppo/hermes-self-harness)
- Model or Harness：[论文](https://arxiv.org/abs/2607.28802)
- RSI-Anything：[论文](https://arxiv.org/abs/2610.13912) · [仓库](https://github.com/Gen-Verse/RSI-Anything)
- ReHarness：[论文](https://arxiv.org/abs/2610.12668)
- ScholarEvolve：[论文](https://arxiv.org/abs/2609.40169)
- DGM：[论文](https://arxiv.org/abs/2505.22954) · [仓库](https://github.com/jennyzzt/dgm) · [Sakana 项目页](https://sakana.ai/dgm/)
