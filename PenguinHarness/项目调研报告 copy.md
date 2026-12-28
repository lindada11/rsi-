# PenguinHarness 项目调研报告

> 日期：2026-10-15｜源码：[code/](https://github.com/Prism-Shadow/penguin-harness/tree/2b8116ce278656cbc184f7c40ceff1d358a87394)｜版本：Prism-Shadow/penguin-harness `2b8116ce278656cbc184f7c40ceff1d358a87394`（2026-10-14，tag `v0.2.16`，`release: 0.2.16 — Agent Workbench and Gemini 4 Argon`）  
> 官方资料：[仓库](https://github.com/Prism-Shadow/penguin-harness) · [Self-Improvement 文档源码](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/docs/content/self-improvement.en.md) · [RSI 工具包教程源码](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/landing/content/blog/self-evolve-agents-with-rsi-toolkits.en.md) · [Benchmark 仓库](https://github.com/Prism-Shadow/penguin-harness-benchmark)  
> 验证方式：静态分析上述 tag。另用 `curl` 只读获取 benchmark 仓库的结果页、Harbor 适配器和一道 GDPevo 题，记录在 [参考资料/外部资料核对.md](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E5%A4%96%E9%83%A8%E8%B5%84%E6%96%99%E6%A0%B8%E5%AF%B9.md)。未安装依赖，未调用模型，未运行 Harbor、Docker 或任何 benchmark。

PenguinHarness 是一个 TypeScript pnpm monorepo，提供 Agent 运行时和桌面 App、Web App、CLI、SDK 四种入口。RSI 部分没有专门的调度程序：五个 RSI 算法都写成插件里的 Markdown Skill，由一个普通的顶层 Agent 会话读入后自己执行。这个会话修改目标 Agent 的 Agent State 文件（`AGENTS.md`、Skill、`system_config.yaml`），用 `run_subagent` 派评测子 Agent 逐格打分，再按 Skill 写的规则决定保留哪一版并写入计分板。模型权重始终不变。

## 1. 架构与整体流程

```mermaid
flowchart TD
    U["用户 / Web App Evaluation Center<br/>（程序：拼 user 尾文）"] -->|"Evaluate 页：基线"| BASE["基线调用方 Agent<br/>按 agent-evaluation 扇出"]
    U -->|"Optimize 页：[use_skills] + 参数"| CTRL{"顶层控制器 Agent<br/>装有对应 Skill 的 General Agent"}
    CTRL -->|default-rsi-toolkit| OPT["默认 RSI 循环<br/>Optimizer Agent（agent-optimization）"]
    CTRL -->|"opro / ape / ace / awm"| PAP["论文工具包控制器 Agent"]
    PAP <-->|run_subagent| ROLE["角色子 Agent<br/>提案者 / Reflector / Curator / Judge / Inducer"]
    OPT -->|"快照 vN → 一处改动 → version N+1"| ST[("目标 Agent State<br/>AGENTS.md · skills/ · system_config.yaml<br/>snapshots/vN.tar.gz")]
    PAP -->|"快照 → 只写学习槽 → version+1"| ST
    BASE -->|每格一次 run_subagent| EV["Evaluator 子 Agent<br/>agent-evaluation 或 evaluation.md"]
    OPT -->|每格一次 run_subagent| EV
    PAP -->|每格一次 run_subagent| EV
    EV -->|Workspace 题| PR["penguin run（程序）"]
    EV -->|Harbor 题| HB["harbor run + penguin_agent 适配器<br/>Docker 容器（外部）"]
    ST -.->|按 agent_id 加载| PR
    ST -.->|"打包 agent_state tar"| HB
    PR --> TA["被测 Agent（Test Agent）"]
    HB --> TA
    TA -->|"Workspace 产物 / answer.json"| SCORE["私有 rubric（Evaluator 判分）<br/>或 verifier reward × 100"]
    SCORE --> EV
    EV -->|"协议 YAML：score / cost / duration_ms / session_id"| OPT
    EV --> PAP
    EV --> BASE
    BASE -->|追加一条| SB[("benchmarks/id/scoreboard.yaml")]
    OPT -->|"顶层平均分严格更高才追加，否则回滚"| SB
    PAP -->|每次完整测量都追加| SB
    SB --> EC["Evaluation Center 曲线<br/>服务端只解析，不复算"]
    SB -.->|下一轮 Reference / 历史| OPT
    SB -.-> PAP
```

图中带“Agent”的节点都是同一个 Agent loop（2.1）在不同提示下运行，区别只在 user 消息和它读入的 Skill。普通程序只有 Web App 拼消息、`penguin run` 启动会话、服务端读写文件。Harbor、Docker 和 verifier 是外部组件。“一个 Agent 改进另一个 Agent”的循环由控制器 Agent 驱动，不由程序驱动。

| 对比项 | 本项目做法 |
|---|---|
| 改进对象与固定部分 | 改目标 Agent 的 Agent State：默认循环可改 `AGENTS.md`、目标自有 Skill，以及 `system_config.yaml` 里的“安全”运行限制字段；不改 `system_prompt`（除非用户要求）、`model.thinking_level`、库提供的 Skill。四个论文工具包只改各自的学习槽文件。模型权重、provider/model id、Benchmark 题面和 rubric 固定。控制器自己的 Skill 不被改写。 |
| 反馈与判定 | 每格 0–100 分：Workspace 题由 Evaluator 按私有 rubric 判，Harbor 题取 verifier reward × 100。默认循环：候选矩阵全部有效，且顶层平均分严格高于当前 Reference 才保留，否则回滚；没有噪声带，也没有留出集门槛。OPRO 取最高训练分（平分取更早）；APE 取最高分，不与基线比；ACE、AWM 不按分数选版本，保留最后发布的槽。平均分由控制器模型算好写入，服务端不复算。 |
| 持续保留的结果 | 目标 Agent 的当前 Agent State 与递增的 `version`、`snapshots/v<N>.tar.gz`、`scoreboard.yaml` 里的完整评测记录。论文工具包另在控制器 scratchpad 保留 `experiment.yaml` 与逐次原始记录。Harbor trial 目录留在 `benchmarks/<id>/.jobs/`。被测 Agent 在某一题写出的 `answer.json` 只是那一格的产物，不进入下一轮。 |

### 这项 RSI 工作的特点

1. **循环由 Agent 读 Skill 执行，没有程序控制器。** 插件说明写明 “The plugins are data, not code — there is nothing to build here”（[code/plugins/README.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/README.md)），文档写 “The loop adds no runtime of its own”（[self-improvement.en.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/docs/content/self-improvement.en.md) 第 6 行）。保留判断写在 [agent-optimization/SKILL.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/default-rsi-toolkit/skills/agent-optimization/SKILL.md) 第 7 步，由 Optimizer 模型执行；平均分也由它算好写进计分板，[benchmark-service.ts](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/server/src/services/benchmark-service.ts) 第 23–24 行注明服务端 “never recomputes aggregates”。本目录的 DGM、Meta-Harness、Self-Harness、RRSI 都用 Python 主循环计算分数并执行准入规则；这里规则是否被遵守取决于控制器模型，代码不强制。
2. **五种算法共用同一套测量协议和计分板。** 四个论文工具包的 `references/evaluation.md` 逐字节相同（本地 `shasum -a 256` 均为 `67490166…c9ed7`），请求和返回字段与默认循环用的 `agent-evaluation` 一致；计分板曲线按 `agent_id` + `model_id` + `thinking_level` 分线，不同算法在同一 Agent、模型、thinking level 上落在同一条线（[教程](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/landing/content/blog/self-evolve-agents-with-rsi-toolkits.en.md) Step 6）。本目录其他项目各实现一种算法和自己的评测器，这里把 OPRO、APE、ACE、AWM 和默认循环放到同一套 Harbor 题、同一份记录格式上比较。
3. **改进对象是可打包的 Agent State 目录。** 改动落在 Markdown、YAML 和 Skill 文件上，用 `version` 计数和 tar 快照回滚（[snapshot-service.ts](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/server/src/services/snapshot-service.ts)）。Harbor 题把整个 `agent_state/`（排除 vault、memory、schedule）打包传给适配器，容器里的 CLI 加载这份 State 运行（[harbor.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/agent-evaluation/skills/agent-evaluation/reference/harbor.md) §B.4；适配器见[外部资料核对](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E5%A4%96%E9%83%A8%E8%B5%84%E6%96%99%E6%A0%B8%E5%AF%B9.md)）。Meta-Harness 改整份 Agent 程序，Self-Harness 改单个 hook 函数，DGM 积累代码 patch；这里不改运行时代码。
4. **默认保留门只是同一套题上的一次严格大于，隔离靠指令。** 第一次比较拿候选的多 run 平均对 1 run 的正式基线（SKILL.md “Goal and contract”），没有噪声带，也不要求留出集不下降；GDPevo Test 只在教程里建议用户事后手动评测。文档承认信息隔离 “is enforced by Skill instructions and auditable Traces, not by a sandbox”，被测 Agent 以 `--approve allow-all` 运行（[self-improvement.en.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/docs/content/self-improvement.en.md) 第 46 行）。Self-Harness 要求 train 与 heldout 都不下降，RRSI 有噪声底线和成本约束，这里两者都没有。

### 官方数字与测量条件

| 数字 | 来源 | 测量条件 | 本报告的读法 |
|---|---|---|---|
| Demo 84 → 100 | [README.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/README.md) 第 74 行，附视频 | 只写“a decision agent is evaluated, revises its working method once, and is retested on the same model”，未给题目、run 数、模型 | 待核实。AMD 合作博客的基线也是 84（2 题 × 3 run，被测模型 Qwen3:8B），候选分只在截图里，正文写“close to the maximum”（[博客源码](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/landing/content/blog/penguin-harness-self-improvement-with-amd-gpu.en.md) 第 313、396 行）；无法确认两者是同一实验 |
| 数据分析题上 1/70 Claude Code 成本 | README 第 54 行；[introducing 博客](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/landing/content/blog/introducing-penguinharness.en.md) 第 31–49 行 | 15 题各 1 次；PenguinHarness + DeepSeek V4 Pro（xhigh）66.67%、$0.55，Claude Code + Claude Opus 4.8（max）53.33%、$38.48 | 这是 harness 之间的对比，与 RSI 无关；题目清单未在仓库内找到 |
| Sec A–E 总准确率 32.7 ± 1.1，$14.66 | benchmark 仓库 `results/v0.2.13/README.md` | `deepseek/deepseek-flash`、thinking `max`、50 题各 3 次；stock `default_agent`；题集用同一模型校准过 | 未经 RSI 的默认 Agent 一次通过率，不是改进前后对比 |
| 43.33 → 48.33 → 55（目标 54） | [create-evaluate-evolve 博客](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/landing/content/blog/create-evaluate-evolve-agents.en.md) 第 151 行 | Builder 自建 Benchmark 上的默认循环；模型、题数未在该段写明 | 作者教程截图对应的数字，非本地复现 |

### 与 RSI 无关的部分

“一句话生成 Agent app”、Workbench、浏览器扩展、远程机器、Agent API、A2UI、公司模式、官网与安装脚本都是产品功能，与 RSI 循环无数据交互，本报告不展开。[examples/self-improving-agent/](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/examples/self-improving-agent/README.md) 是三个 SDK 小脚本：用代码里的确定性 rubric 打分，按平均分是否提升保留 `AGENTS.md`；其中 `self-improve.ts` 的改动由脚本硬编码，另两个由 Agent 自己写。它们不走 RSI 插件和计分板。

## 2. 模块详解

### 2.1 Agent 运行时与插件加载

**职责与源码：**所有角色共用的 Agent loop 和插件安装。核心包 `@prismshadow/penguin-core` 在 [code/packages/core/](https://github.com/Prism-Shadow/penguin-harness/tree/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/core)：默认配置 `state/default-config.ts` 的 `defaultSystemConfig()` 与 `DEFAULT_SYSTEM_PROMPT`；系统提示装配 `state/agent-state.ts` 的 `assembleSystemPrompt`（第 1165 行）与 `skillMetadataSection`（第 1055 行）；子 Agent 工具 `environment/tools/run-subagent.ts`；深度上限 `agent.ts` 的 `MAX_SUBAGENT_DEPTH = 1`（第 122 行）；后台上限 `environment/tools/subagent/session-manager.ts` 的 `MAX_SESSIONS = 8`；插件加载 `plugins/index.ts`。

**输入：**一次 Session 的 user 消息；该 Agent 的 `agent_state/system_config.yaml`、`AGENTS.md`、`skills/*/SKILL.md` 的 frontmatter；Workspace 路径；provider 与 model id（来自会话，不来自 Agent 文件）。

**内部逻辑：**

- `system_prompt` 在创建 Agent 时写进 yaml，之后不自动升级。装配只替换占位符：`{{AGENTS_MD}}` 放进 `[developer_instructions]` 块；`{{SKILLS}}` 展开成 Skills 段，每个已安装 Skill 一行 ``- `name` — description``，正文不注入，模型要自己 `read_file`；Environment 段写入 App Data Dir、Agent ID、CWD、Provider、Model ID、Session ID。RSI Skill 正是从 Environment 段读 provider/model 和路径。
- Agent 配置 `model` 块只有 `max_tokens`（默认 32000）、`thinking_level`（默认 `medium`）、`timeoutMs`（300000）。`max_turns` 默认 -1（不限）。压缩默认开启，阈值 256000 token。`memory.enabled` 默认 true，这会让被测 Agent 在两次运行之间写入记忆；论文工具包用哈希检查发现这一点，默认循环没有这项检查。
- 内置七个工具（完整 schema 见 [参考资料/提示词与工具原文.md](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md) §2）：`read_file`、`edit_file`、`write_file`、`exec_command`、`input_command`、`run_subagent`、`input_subagent`。`run_subagent` 省略 `agent_id` 时子会话就是当前 Agent，能读到同样的 Skill；省略 provider/model 时继承父会话。`run_in_background: true` 立即返回 `subagent_id`，完成时以 `[background_task_done]` user 消息通知父会话。深度到 1 的子 Agent 不再拿到 `run_subagent`；后台满 8 个时拒绝新开。
- 插件是 `plugins/<name>/` 下的 npm 包，`package.json` 的 `penguin.category` 为 `rsi` 的就是自进化工具包。`default_agent`（界面名 General Agent）初始化时安装所有 `preinstall` 不为 false 的库插件（`plugins/index.ts` 第 860、918 行）；五个 RSI 工具包和 `agent-evaluation`、`agent-development` 都在其中。安装把 `skills/<name>/` 复制进 Agent 的 `agent_state/skills/`。

**输出：**助手消息、工具调用及其副作用（文件、子会话、命令）、按 Session 归档的 Trace（`agents/<id>/traces/`）。`penguin run` 建的会话是 CLI Session，在 Web App 里归入已归档对话。

各 Agent 的系统提示都是：运行时基础 `DEFAULT_SYSTEM_PROMPT`（system 角色）＋该 Agent 自己 `AGENTS.md` 的内容（同一 system 消息内）＋Skills 索引。RSI 角色的行为规则来自 user 消息点名的 Skill，由模型 `read_file` 读入，作为工具结果进入上下文，不替换 system prompt。下文各 Agent 说明块只写与此不同的部分。基础提示中与 RSI 相关的原句：

```text
- Your Agent State is `<app_data_dir>/agents/<agent_id>/agent_state/`; it holds `skills/`, and its `AGENTS.md` is already in your context. Another agent's is the same path under its id — reach it directly.
- Delegate self-contained subtasks with `run_subagent` … If `run_subagent` is not in your tool list, you are the subagent: do the work yourself.

[developer_instructions]
Custom instructions from the developer-editable AGENTS.md.

{{AGENTS_MD}}
[/developer_instructions]
```

### 2.2 Evaluation Center 入口

**职责与源码：**把界面表单变成一条 user 消息，在新对话里交给选中的 Agent。方法列表 [rsi-methods.ts](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/web/src/features/benchmark/rsi-methods.ts) 的 `rsiMethods`；消息拼装 [benchmark-prompts.ts](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/web/src/features/benchmark/benchmark-prompts.ts) 的 `buildEvaluatePrompt`、`buildOptimizePrompt`；文案 [strings-en.ts](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/web/src/lib/strings-en.ts) 的 `evaluateTail`（第 4979 行）、`optimizeTail`（第 5016 行）、`rsiOptimizeTail`（第 5046 行）。

**输入：**插件库 `GET /api/plugins` 里 `rsi` 分类的插件；用户选的 Tested agent、Benchmark、runs、Round limit（默认 3，`use-benchmark-modal.tsx` 第 147 行）、Target score（默认 `min(100, ceil(基线) + 10)`，无基线时 80，`benchmark-metrics.ts` 的 `defaultTargetScore`）、Optimizer agent（默认 General Agent）、对话模型、可选 Focus。

**内部逻辑：**

- 每次打开对话框都从插件库读 `rsi` 分类，`default-rsi-toolkit` 排第一并用 `agent-optimization`；其余工具包用与插件同名的 Skill。
- 默认方法的尾文带 `desired_score`、`candidate_round_limit`，并复述“一个可证伪假设、一处有界改动、严格更高才写计分板，否则回滚”。论文方法的尾文只带 `test_agent_id`、`benchmark_id`、`runs`；被测 Agent 已有基线时再钉住 `provider`、`model_id`，让分数和基线落在同一条线。
- Evaluate 页尾文要求每格一个省略 `agent_id` 的子 Agent、被测模型取本对话 Environment 的 provider/model、只追加一条评测。
- 会话里选中的 Skill 由 `buildSkillsMessage` 加成消息开头的 `[use_skills]` 块（`core/src/omnimessage/markers/origin-blocks.ts` 第 50 行）。Evaluate 页是否预选 `agent-evaluation` 未逐行核对。

**输出：**新对话的第一条 user 消息，全文见 [参考资料](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md) §3。界面只是起点，同样的消息也可以直接在任何对话里手写。

### 2.3 Benchmark、计分板与快照

**职责与源码：**给所有算法提供冻结的题、记录格式和回滚点。清单解析 `core/src/state/benchmark-manifest.ts`；内置题 `builtin-benchmarks.ts`（`statement()` 第 154 行、`rubric()` 第 223 行、`writeBuiltinBenchmark` 第 237 行）与 `builtin-benchmarks-data.ts`；示例题 `example-benchmark.ts`；写入时机 `project-benchmarks.ts`；服务端读取 `server/src/services/benchmark-service.ts`；快照 `server/src/services/snapshot-service.ts`；自建题 [benchmark-design/SKILL.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/agent-evaluation/skills/benchmark-design/SKILL.md)。

**输入：**Project 下 `benchmarks/<id>/`，必须有 `benchmark_config.toml`。新建 Project 时写入 7 个内置 Benchmark 和一个 `example-benchmark`；同 id 已存在则跳过，删掉不再写回。

**内部逻辑：**

- 清单字段 `id`、`title`、`description(_zh)`、`version`、`status`、`runs`、`[origin]`。`status` 只有字面 `draft`（建题中，界面遮住）和 `failed`（校准失败）不可用，其余值按 `published` 读。
- 每题目录 `CASE-NNN-<slug>/` 下有公开的 `statement/README.md` 和私有的 `rubric/README.md`，rubric 各项合计必须是 100。
- 内置题只放文本。statement 写任务摘要、上游链接、`## How this case is run` 段（Harbor 版本 0.23.0、适配器 `penguin_agent:PenguinAgent`、40 位 commit、完整 `harbor run` 命令和上限），以及评分说明；rubric 只有一行“verifier reward × 100”。真正的私有评分材料是 trial 的 `verifier/` 输出和任务的 `tests/`、`solution/`。

| Benchmark id | 题数 | 上游 | 时限 / 回合 | Agent 网络 |
|---|---:|---|---|---|
| `penguinharness-benchmark-sec-a` | 10 | rag-bench-essential | 15m / 100 | 公开 |
| `…-sec-b` | 10 | DeepSWE v1.1 | 30m / 250 | 仅模型 API 主机 |
| `…-sec-c` | 10 | AutomationBench | 10m / 50 | 公开 |
| `…-sec-d` | 10 | Terminal-Bench-Science 0.1 | 40m / 320，带 time-budget 句 | 公开 |
| `…-sec-e` | 10 | Terminal-Bench 4.0 CPU 子集 | 25m / 200 | 公开 |
| `…-gdpevo-train` | 30 | GDPevo，6 个公司环境各 5 题 | 15m / 60 | 仅模型 API 主机 |
| `…-gdpevo-test` | 30 | GDPevo 留出题，同 6 个环境 | 15m / 60 | 仅模型 API 主机 |

- 计分板 `scoreboard.yaml` 是 `evaluations:` 列表，每条带 `agent_id`、`version`、`provider`、`model_id`、`thinking_level`、总分和 `cases[].runs[]`（格式见[参考资料](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md) §6）。服务端只校验形状，不重算平均、不迁移。`example-benchmark` 里的三条评测标明 “Example data (not a real evaluation)”。
- 快照文件是 `agents/<id>/snapshots/v<version>.tar.gz`，归档根为 `agent_state/`，排除 `.vault.toml`，同版本不重打。RSI Skill 用 `tar` 自己做快照；Web App 的导入会先快照当前版本、保留当前 Vault，导入版本不高于当前时要求二次确认。
- 自建题由 Builder 执行 `benchmark-design`：每格一次 run 做 Pilot，按 Trace 调难度；选中的 Pilot 直接成为 Formal Baseline。发布门槛固定为低于 85 分；最低的有效修订仍不低于 85 分时写 `status = "failed"`。内置 Harbor 题不走这一步。

**输出：**冻结的题目录、追加的计分板记录、Agent 下的版本快照。Evaluation Center 只读这些文件画曲线。

#### Agent：Builder（`benchmark-design`，自建题时）

**调用与配置：**用户在 Evaluation Center 的新建对话或任意对话里点名 `benchmark-design`。模型为该会话模型；被测模型默认继承它。可写 `benchmarks/<id>/` 与临时的最低分修订副本，不改被测 Agent。

**系统提示词：**同 2.1。规则来自 `benchmark-design/SKILL.md`。

**Query 构造：**首条 user 为 `[use_skills]` + 能力描述、期望基线分、Pilot 轮数上限；每格评测请求与 2.4 相同；后续是 Evaluator 的返回（工具结果）。

**工具：**2.1 的七个工具。用文件工具写 Case，用 `run_subagent` 派 Evaluator。

**生成格式与结束条件：**交接物是 `status = "published"` 的 Benchmark 与一条 Formal Baseline 记录，或 `status = "failed"` 加 `calibration_failed` 报告。本报告的例子用内置题，不触发这个 Agent。

### 2.4 单格评测

**职责与源码：**一格 = 指定 Agent 在指定题上运行一次并打分。默认循环和 Evaluate 页用 [agent-evaluation/SKILL.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/agent-evaluation/skills/agent-evaluation/SKILL.md)（`version: 2026.10.12.1`）与 [reference/harbor.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/agent-evaluation/skills/agent-evaluation/reference/harbor.md)；论文工具包用各自的 `references/evaluation.md`，内容是同一协议的精简版。

**输入：**调用方经 `run_subagent` 送来的八个字段：`protocol_version: 1`、`case_id`、`run`（标签，不是次数）、`expected_version`、`test_agent_id`、`benchmark_id`、`provider`、`model_id`。thinking level 不在请求里，worker 从目标 `system_config.yaml` 的 `model.thinking_level` 读，缺省 `medium`。

**内部逻辑：**

1. 校验字段，缺失或冲突返回 `invalid_request`；`status = "failed"` 返回 `benchmark_invalid`；State `version` ≠ `expected_version` 返回 `version_changed`。给 statement 和 rubric 拍快照，确认 rubric 合计 100。
2. Workspace 题：在 `agents/<id>/workspaces/` 下建唯一目录，只复制 `statement/`，分三条 shell 语句导出 `PROJECT_DIR`、`PROJECT_ID`、`PENGUIN_HOME`，执行 `penguin run --message "Read README.md in the current Workspace and complete the task exactly as specified there." … --approve allow-all`。只有证据表明被测 Agent 没启动时才重试，每次重试要有新的修复。
3. Harbor 题：调用方先做一次共享准备（`harbor.md` §A：检查 docker/uv、按 commit 建 `benchmarks/.harbor/<repo>-<SHA>` checkout、可选预拉镜像、建安装包）；然后后台派格子，默认并发 4，上限 8，一格返回立刻补一格，不轮询。worker 把目标 `agent_state/` 打成 `benchmarks/<id>/.jobs/<job>.agent-state.tar.gz`（排除 `.vault.toml`、`memory`、`schedule`），用 statement 里的命令加 `--ak agent_state_tar=… --ak host_penguin_home=… --ak host_project_id=…` 启动 trial。Docker 网络池耗尽的格子降并发重跑一次，不记 0 分；被测 Agent 已运行过的 trial 不重跑。
4. 跑完核对 State 版本、thinking level、statement 与 rubric 快照未变。Workspace 题绑定唯一一条根 Trace，从其 `session_meta` 读实际 provider/model；Harbor 题从 `result.json` 的 `agent_result.model_usage` 读。
5. 打分：Workspace 题按私有 rubric；Harbor 题 `score = 100 × verifier_result.rewards.reward`，`cost = agent_result.cost_usd`，`duration_ms` 取 `agent_execution` 起止差，`session_id = harbor:<trial 目录名>`。错答、缺文件、格式坏都是 `status: ok` 的有效分数；启动失败、Trace 绑不上、分数非有限值才是失败。

**输出：**一份纯 YAML 协议文本回到调用方（格式见[参考资料](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md) §4.3）。Evaluator 不写计分板，不改 Agent 或 Benchmark。trial 目录与 Test Trace 留在原处供优化器诊断。

#### Agent：Evaluator

**调用与配置：**Builder、Evaluate 页的调用方、Optimizer 或论文工具包控制器每格调用一次 `run_subagent`。通常省略 `agent_id`，因此子会话是调用方同一个 Agent（UI 演示 fixture 里显式填了调用方自己的 id）。Evaluator 的模型继承调用方会话；被测模型是请求里的 provider/model。深度为 1，没有 `run_subagent`。可读范围限于该目标 Agent、该 Benchmark、隔离 Workspace 与新 Trace；禁止读 `.project_config.toml`、vault、`api-token`、`web.db`。

**系统提示词：**同 2.1。Skill 要求 “Operate silently … the only worker-authored text must be the final plain protocol YAML”。

**Query 构造：**

| 阶段 | 内容与来源 | 实际消息角色 |
|---|---|---|
| 初次请求 | “Use the `agent-evaluation` Skill. Run the specified Test Agent on the specified Case exactly once, then score that single execution.” 加八字段；Harbor 后台格首行另加 `Caller agent: <id> — cell <case_id> run <run>`。论文工具包改为 “Read `<…/evaluation.md>` and follow its "The worker" section…” | 子会话 `user` |
| 后续请求 | 工具结果（`penguin run` / `harbor run` 输出、文件内容）；调用方指出格式无效时，只要求重发已有 YAML，不重跑被测 Agent | 工具结果；调用方经 `input_subagent` 发 `user` |

**工具：**2.1 中的文件和 shell 工具，用来建 Workspace、启动 `penguin run` 或 `harbor run`、读 Trace 与 `result.json`、对照 rubric。

| 工具 | 本角色用法 | 副作用 | 返回 |
|---|---|---|---|
| `exec_command` | 导出路径变量、`penguin run` / `harbor run`、`tar` 打包、`date -u` | 启动被测会话或 Docker trial，写 `.jobs/` | 命令输出，工具结果 |
| `read_file` | 读 statement、rubric、Trace、`result.json` | 无 | 文件文本 |
| `write_file` / `edit_file` | 一般不用；ACE 再生格写 `REFLECTION.md` | 写 Workspace | 写入结果 |
| `input_command` | 长命令的 stdin/结束 | 进程控制 | 新输出 |

**生成格式与结束条件：**

```text
单次模型响应：工具调用；最后一条自写文本只能是纯 YAML，不带围栏。
最终交接：status: ok + score/cost/duration_ms/session_id；或 status: failed + failure_code。
结束与校验：调用方先确认自写文本恰好是一份纯 YAML 再读字段，格式不对让同一 worker 重发；
            调用方核对 agent_id、provider、model_id、thinking_level 与固定 runtime 一致，否则整份矩阵作废。
```

#### Agent：被测 Agent（Test Agent）

**调用与配置：**Workspace 题由 Evaluator 用 `penguin run --agent-id <test_agent_id>` 开新的顶层会话；Harbor 题由适配器在容器里把目标 State 解到 `agents/default_agent/agent_state/`，再以 `default_agent` 身份运行，所以容器内 Environment 的 Agent ID 是 `default_agent`。模型为请求的 provider/model，thinking 为目标配置值；Harbor 题另由适配器设置 `max_turns`。审批 `allow-all`。它可以读写自己的 Workspace（Harbor 为容器内 `/app`）和自己的 Agent State。

**系统提示词：**目标自己 `system_config.yaml` 的 `system_prompt`（通常就是 `DEFAULT_SYSTEM_PROMPT`），`[developer_instructions]` 里是目标的 `AGENTS.md`——默认循环的改动多数落在这里。论文工具包的阅读行也在这里。

**Query 构造：**

| 阶段 | 内容与来源 | 实际消息角色 |
|---|---|---|
| 初次请求 | Workspace 题：固定句 “Read README.md in the current Workspace and complete the task exactly as specified there.”；Harbor 题：任务 `instruction.md` 原文，Sec D 前置 time-budget 句（适配器 `run.sh`：`penguin run -m "$(cat instruction.md)"`） | `user` |
| 后续请求 | 工具结果；上下文超阈值时压缩为 `[context_summary]` | 工具结果 / `user` |

**工具：**2.1 的七个工具及目标配置的 MCP 工具。被测 Agent 的 Skill（含 RSI 写入的槽 Skill）同样只以索引出现，需要它自己读正文。

**生成格式与结束条件：**任务产物写在 Workspace（Workspace 题按 statement 要求，GDPevo 为 `/app/answer.json`）。会话在模型给出最终回复、超时或达到回合上限时结束。分数由 Evaluator 或 verifier 决定，不由它的自述决定。

### 2.5 默认 RSI 循环

**职责与源码：**[default-rsi-toolkit/skills/agent-optimization/SKILL.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/plugins/default-rsi-toolkit/skills/agent-optimization/SKILL.md)（134 行，`version: 2026.10.12.1`）。插件 `package.json` 描述为 “the trial → reflect → improve loop as one Skill … with a snapshot before every round”，测量依赖 `agent-evaluation` 插件。

**输入：**user 消息中的 `test_agent_id`、`benchmark_id`、`runs`、`desired_score`、`candidate_round_limit`；Benchmark 必须 `published`，且计分板里要有一条与目标当前 `version` 相符、runtime 完整的评测作为 Reference。缺任何一项就停下说明，不自行补建 Agent、Benchmark 或基线。顶层会话必须有 `run_subagent`，当前 Agent 必须装有 `agent-evaluation`。

**内部逻辑：**

1. **确立 Reference：**当前保留的 State 加它的完整评测。评测 runtime `(provider, model_id, thinking_level)` 从这条记录读，整个会话不变。`runs` 由用户给定并冻结，不从清单或基线推断。
2. **诊断：**比较各题 `runs[].score`；读公开 statement、与分数相连的 Test Trace（Harbor 题在 `.jobs/<job>/<trial>/agent/penguin/traces/`）和此前接受或拒绝的尝试。禁止读 rubric、Gold、Evaluator 的 State/Workspace/Trace、其他 Agent 和 Project 秘密；私有信息进入上下文则恢复当前候选并以“受污染”停止。
3. **可证伪假设：**说明哪些可观察的决定或产物会变、为什么。原文：“A change that only adds analysis steps without predicting a behavioral change is not a useful hypothesis.”
4. **从 Reference 造一个候选：**行为指导放 `AGENTS.md`，可复用能力放目标自有 Skill，运行限制放安全的 `system_config.yaml` 字段。候选版本号从 `Reference version + 1` 开始，只增不减，被拒的号不再用。改动前确认 `snapshots/v<Reference version>.tar.gz` 存在，没有就原子打包（排除 `.vault.toml`），失败则不改 State；同时记录原文件内容和新建文件列表，供本轮快速回滚。
5. **可采纳检查：**改动可泛化、未用私有评测信息、只动允许的 State。
6. **评测：**完整题集 × `runs` 并行交给 Evaluator（2.4），格子在飞时不改候选。`evaluation_failed` 时保持同一候选，只补失败格；`version_changed`、`benchmark_invalid` 或 runtime 不符则停止整次优化。
7. **决定：**全部格子有效且顶层平均分严格高于 Reference 才接受，否则恢复 Reference 的文件与版本、删除候选新建的文件并核对。假设是否被题目行为支持单独报告；分数更高即使假设不成立也接受。
8. **持久化：**接受后立即把评测追加进 `scoreboard.yaml`（`date -u` 取时间，分数两位、费用六位、时长取整），再解析整个文件核对；被拒候选不写计分板。达到 `desired_score` 提前停；否则跑满轮次上限，保留最高分的已接受 Reference。只有完整有效评测过的候选才计一轮，格式修复、重试不占轮次。

README 和教程把它概括为“每轮一个假设一处改动”。Skill 原文是 “one Candidate per round”、“a bounded, general Candidate”，假设可以覆盖“related gaps”；“一处”是一个有界候选，而不是限定只改一个文件。

**输出：**目标 Agent 的当前文件和 `version`（被接受的最高分版本）、`snapshots/` 下每个 Reference 版本的快照、计分板中的已接受评测、对话里的报告（基线和每个完整评测过的候选的分数、run 数、版本、改动、决定、Test Session id、停止原因）。

#### Agent：Optimizer

**调用与配置：**用户在 Optimize 页选 Optimizer agent（默认 General Agent `default_agent`），在新对话发送 2.2 的尾文。Optimizer 的模型是这条对话的模型，可以与被测模型不同（界面文案：“evaluations of the Test Agent keep the model the baseline recorded”）。可写范围：目标 Agent State、它的 `snapshots/`、计分板追加。默认 Skill 没有禁止 Optimizer 与被测 Agent 是同一个 Agent；论文工具包明确禁止。

**系统提示词：**同 2.1。循环规则全部来自 `agent-optimization/SKILL.md`，模型因 `[use_skills]` 而 `read_file` 读入。关键原文：

```text
Accept the Candidate only when every cell is valid and its Evaluation's top-level average `score` is strictly higher than the Reference Evaluation's `score`. Otherwise restore the Reference. Record separately whether the predicted Case behavior changed; a higher Evaluation score accepts the Candidate even when the stated hypothesis was not supported.

Put behavioral guidance in `AGENTS.md`, reusable target-owned capabilities in a focused Skill, and runtime limits in safe `system_config.yaml` fields. Do not edit `system_prompt` unless requested, modify library-provided Skills for target-specific behavior, or change `model.thinking_level`.

Do not inspect Rubrics, Gold answers, private scoring conditions, Evaluator State, Workspace, or Trace, other Agents, or Project secrets.
```

**Query 构造：**

| 阶段 | 内容与来源 | 实际消息角色 |
|---|---|---|
| 初次请求 | `[use_skills]\nskills: agent-optimization\n[/use_skills]`，空行，可选 Focus，再接 `optimizeTail`（五个参数 + 规则复述） | `user` |
| 后续请求 | `read_file` 读到的 Skill 正文与计分板、Trace；同步派发的格子以工具结果返回 YAML；Harbor 后台格子以 `[background_task_done]` user 消息返回 | 工具结果 / `user` |
| 长会话 | 上下文到 256000 token 触发压缩，摘要以 `[context_summary]` 回到会话 | `user` |

**工具：**2.1 的七个工具。

| 工具 | 本角色用法 | 副作用 | 返回 |
|---|---|---|---|
| `read_file` | 读 Skill、计分板、statement、Test Trace | 无 | 文本 |
| `exec_command` | `tar` 快照、`date -u`、解析 YAML 核对、Harbor 共享准备 | 写 `snapshots/`、`.harbor/` | 命令输出 |
| `edit_file` / `write_file` | 改 `AGENTS.md`、目标 Skill、`system_config.yaml` 的 `version`；追加计分板 | 改目标 State 与计分板 | 编辑结果 |
| `run_subagent` | 每格派一个 Evaluator；Harbor 题 `run_in_background: true` | 开子会话 | YAML 或 `subagent_id` |
| `input_subagent` | 让同一 Evaluator 重发干净 YAML 或修复失败格 | 子会话继续 | 最近完整回复 |
| `input_command` | 控制长命令 | 进程控制 | 新输出 |

**生成格式与结束条件：**

```text
单次模型响应：自由文本 + 上述工具调用，无固定 schema。
最终交接：计分板新记录（time, agent_id, version, provider, model_id, thinking_level,
          summary_title, summary, score, cost, duration_ms, cases[].runs[]）
          + 目标 Agent State 停在保留版本 + 对话报告。
结束与校验：达到 desired_score、跑满 candidate_round_limit 个完整有效候选、或遇到
          污染 / version_changed / benchmark_invalid / runtime 不符 / 无法再构造可采纳候选。
          计分板写后由 Optimizer 自己解析核对；服务端不复核分数。
```

### 2.6 论文工具包：OPRO、APE、ACE、AWM

**职责与源码：**四个插件各含一个同名 Skill，自带 `references/initialization.md` 和 `references/evaluation.md`，不依赖默认工具包或 `agent-evaluation`。路径见[参考资料](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md)开头的表。

**输入：**`test_agent_id`（已有 Agent 或 `create: <id>`；不能是运行该 Skill 的 Agent）、已发布 Benchmark、`runs`（默认 1）、可选 `test_benchmark_id`（仅 ACE、AWM 的 Skill 列出；OPRO/APE 写“用户点名的单独测试 Benchmark”）。目标 runtime 取用户指定或控制器 Environment 的 provider/model，整次实验固定。目标分和轮次上限不是这些算法的参数。

**内部逻辑（四者共同部分）：**

- **初始化：**在目标 State 里建一个目标自有的“学习槽”Skill，并在 `AGENTS.md` 追加一行固定阅读指令（原文见[参考资料](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md) §5.1）。阅读行和槽 Skill 正文在整个实验中不变，只有槽里的数据文件变化。新建目标时 OPRO、APE 把 `memory.enabled` 设为 false。
- **测量：**每次测量是完整题集 × `runs`。测量前快照并计算 State 摘要（除 vault 外所有文件的 SHA-256），测完再算一次；不同就作废并恢复快照（例如目标写了记忆）。每次完整测量立即追加计分板，`summary_title` 带方法名。基线 H1 由工具包自己测，不需要事先有正式基线。
- **记录：**控制器 scratchpad 的 `OUT/experiment.yaml` 记方法、论文、上游修订、参数、角色模型和“dimensions”，另按追加方式保存每个提示、原始回复和测量。
- **预算：**默认用 smoke profile；论文规模的预算要先报出乘法、得到用户确认才跑。

| 算法 | 学习槽 | 读取的信号 | 更新方式 | 选择 / 保留 |
|---|---|---|---|---|
| OPRO | `skills/opro-instruction/instruction.md`，种子 `Let's solve the problem.` | 已测指令及其整数分；每步随机抽 k 个公开 statement | 每步 P 个提案子 Agent 读同一份 meta-prompt | 最高训练分，平分取更早；恢复胜者快照 |
| APE | `skills/ape-instruction/instruction.md`，初始为空 | 用户提供或授权的 input/output 演示；分数不给提案者 | 一次性前向生成候选池，再逐个测量 | 分数降序、再按指令文本降序取第一；不与 H1 比较 |
| ACE | `skills/ace-playbook/rules.yaml`，初始 `entries: []` | 单条训练 Trace、该格分数、目标自报的已用规则 id | Reflector 诊断，Curator 只 ADD 规则，控制器按标签给计数器加 1 | 不选，保留最后发布的 playbook，再做一次冻结测量 |
| AWM | `skills/awm-workflows/workflows.md`，初始 `# Workflows` | 被 Judge 判为成功的轨迹（`autoeval`），或满分（`gt`） | Inducer 归纳带 `{parameter}` 的 workflow，追加 | 不选，保留最后发布的 memory，再做一次冻结测量 |

#### 2.6.1 OPRO

改的是一条指令文本。smoke profile：2 步、每步 2 条提案（demo 为 4）、历史最多 20 条、100 个分数桶、阈值 0、每步 3 个 exemplar，`few_shot_qa_pairs` 默认 false。每步把全部完整测量（含失败候选）按分数升序取最后 20 条，分数用 Python `round` 显示成整数；exemplar 用 `random.Random(step).sample(sorted(case_ids), k)` 抽取。提案子 Agent 只看 meta-prompt，被要求 “call no tools and read no files”。解析 `<INS>…</INS>`，去掉 `**`、首字母大写；重复、超过 500 字符、含 `INS` 的跳过，控制器不得改写提案（理由是控制器读过 demo 的 rubric）。每条幸存提案写入 `instruction.md`，槽 Skill 版本与 State `version` 前进后完整测量。

与论文的偏差（Skill 自己声明的部分）：指令放在每题前读取的目标 Skill 里，而不是 `Q_begin` 位置；用 rubric 分代替精确匹配准确率；exemplar 默认不带答案；提案用新子会话、provider 默认采样（论文 optimizer 温度 1.0）；用 Python `random` 代替 numpy；搜索期间不做周期验证；预算从 200 × 8 缩到 2 × 2。本报告补充：被优化的是带工具的完整 Agent，不是单次补全；选择和报告用的是同一组训练题，没有单独测试集时最终分是训练分。

#### 2.6.2 APE

只实现非迭代的前向生成 + 执行打分：从演示推断指令，一次生成全部候选，再逐个测量。smoke profile：1 个子集、每子集至多 5 条演示、4 条提示（源脚本 3 × 30）。提案子 Agent 只补全模板最后一句 “The instruction was to”，看不到分数。候选去重后按首次出现编号，任何候选都不由分数生成。失败的目标输出和分数不能当演示；用某题 Gold 当演示时，该题退出选择集。

与论文的偏差：不实现 §5.3 的迭代蒙特卡洛重采样、UCB 分配和 log-likelihood 打分（Skill 特别指出公开的 `simple_ape` 用 UCB，不能声称是那个配置）；评测对象是带工具的 Agent，打分用整个选择集上的 rubric 分，不是从评测集抽 20 条的执行准确率。保留规则“胜者低于 H1 也保留胜者并报告退步”与论文一致，但与默认循环相反。

#### 2.6.3 ACE

顺序离线训练。smoke profile：1 个 epoch、错题最多反思 3 轮、每条样本后 Curate、playbook 预算 80000 token、不做嵌入去重；训练顺序为排序后的 Case id，一次只跑一格，训练格不进计分板。“正确”默认定义为分数等于 100。每条样本：生成一格 → Reflector 反思并给用过的规则打 helpful/harmful/neutral → 不正确则带 `REFLECTION.md` 再生，直到正确或达到反思上限 → Curator 只返回 ADD 操作 → 再跑一格作观察，不作门槛。控制器确定性地发布：计数器加 1；ADD 追加 `{id, section, content, helpful: 0, harmful: 0}`，id 递增不复用；含 Case id 的 ADD 丢弃；`rules.yaml` 不变则不发布；超出 token 预算就停在上一份。

与论文的偏差：Generator 是带工具的完整 Agent 运行，并要求它自报用过的规则；Reflector 看得到分数但看不到 Gold；没有验证集，因此不做 release 的最佳验证选择，直接保留最后的 playbook；不提供 `test_benchmark_id` 时训练与最终测量用同一组题；Harbor 题没有本地 Workspace 放 `REFLECTION.md`，跳过再生，每题只反思一次；嵌入去重关闭，并拒绝用模型相似度判断冒充 grow-and-refine。

#### 2.6.4 AWM

默认 `online_train`：按 Case id 顺序每题跑一格，Judge 只看公开题面、轨迹和输出（不看分数和 rubric）判断成功；成功的经验交给 Inducer，归纳出至少两步、实例值换成 `{parameter}` 的 workflow，控制器检查格式后追加，不改写已有 workflow。`gt` 模式改为满分 100 准入，不跑 Judge。`offline` 模式对用户给定的经验池一次性归纳。流式执行的分数只进报告，不进计分板，也不影响准入。memory 不设上限，长到目标读不完时停在上一份，不截断。

与论文的偏差：memory 是目标自有 Skill 文件，不是追加到 system message；任务是带工具的 Agent 任务而非网页导航；成功判定是 Agent Judge，不是源码的 autoeval 提示和模型；`online_train` 在训练流上学完后冻结再测，而论文在测试查询本身上在线学习并报告该流；只用增量归纳，不模拟 WebArena 按 intent 模板重归纳。

#### Agent：论文工具包控制器与角色子 Agent

**调用与配置：**控制器是装有该 Skill 的顶层会话（默认 General Agent），由 Optimize 页 `rsiOptimizeTail` 或用户手写消息启动，模型为对话模型。角色子 Agent 都由控制器 `run_subagent` 并省略 `agent_id` 拉起，每次新上下文，继承控制器模型，深度为 1。只有控制器写学习槽和计分板。

**系统提示词：**同 2.1。角色规则写在子会话 user 消息里，并要求先读对应 Skill 的某一节。全文见[参考资料](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E5%8E%9F%E6%96%87.md) §5。

**Query 构造与交接：**

| 角色 | user 消息里的材料 | 明确排除 | 工具 | 返回格式 → 下游 |
|---|---|---|---|---|
| OPRO 提案者 | 前缀句 + meta-prompt（历史指令与整数分、k 个 statement） | rubric、Trace、未授权答案、其他提案 | 按提示不用 | `<INS>…</INS>` → 控制器解析过滤后写 `instruction.md` |
| APE 提案者 | 前缀句 + 前向生成模板（一个子集的 Input/Output） | 分数、选择集、rubric | 按提示不用 | 补全最后一句 → 去重后入候选池 |
| ACE Reflector | statement、session id、分数、是否正确、Trace 路径、`ace-rules-used.txt`、playbook | rubric、Gold、其他 Case、OUT | 读文件、shell | JSON：`error_identification`、`root_cause_analysis`、`correct_approach`、`key_insight`、`bullet_tags` → 计数器更新、再生、Curator |
| ACE Curator | playbook、最新反思、statement、进度与 token 预算 | rubric | 读文件 | JSON：`reasoning`、`operations[]`（只有 ADD）→ 发布 |
| AWM Judge | statement、session id、Trace | rubric、Gold、分数 | 读文件、shell | JSON：`reasoning`、`success` → 是否准入 |
| AWM Inducer | 当前 `workflows.md`、格式说明、经验的任务与轨迹 | rubric | 读文件 | Markdown workflow 段或 `NONE` → 格式检查后追加 |

**结束条件：**预算用完；`version_changed`、`benchmark_invalid`、无法修复的 `evaluation_failed`、runtime 不符；目标改写了学习槽；私有评分信息或（AWM 下）分数进入角色上下文——该次反思或归纳作废。控制器不改写不合格的角色输出，只整段采用或丢弃。

## 3. 一个例子走完全部流程

### 3.1 来源与初始条件

**来源：**

- 操作顺序：官方教程 [self-evolve-agents-with-rsi-toolkits.en.md](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/landing/content/blog/self-evolve-agents-with-rsi-toolkits.en.md)（写于 0.2.15，Step 2–7：在 GDPevo Train 上先测基线，再用默认工具包优化）和 `v0.2.16` 的 Skill 原文。
- 题目数据：`builtin-benchmarks-data.ts` 中的 GDPevo Train 行，以及 benchmark 仓库 `33895655…` 上 `tg003-train-001` 的 `instruction.md`（[外部资料核对](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E5%A4%96%E9%83%A8%E8%B5%84%E6%96%99%E6%A0%B8%E5%AF%B9.md) §3）。
- **教学构造，未实际运行：**被测 Agent id `biz_analyst`（借用教程截图里的名字）、模型 `deepseek / deepseek-flash`、所有分数、Trace 内容、假设与改动文字、时间戳和 job 名。

**任务与初始状态：**

- Project 新建，`benchmarks/penguinharness-benchmark-gdpevo-train/` 由创建 Project 时写入：30 题（CRM、ERP、金融、医疗、法务、数据分析各 5 题），`status = "published"`，`runs = 1`，`scoreboard.yaml` 为 `evaluations: []`。
- 第一题 `CASE-001-tg003-train-001`：被测 Agent 在容器 `/app` 里读 `input/prompt.txt` 和附件，经 `http://127.0.0.1:9003` 的只读 API 查工单，把答案写成严格符合 `answer_template.json` 的 `/app/answer.json`。公开 statement 写明评分：“the upstream grader's score as a fraction of 1 … a missing or unparseable `answer.json` scores 0”。容器网络只放行模型 API 主机。
- 目标 `biz_analyst` 为 `version: 1`，`thinking_level: medium`，`AGENTS.md` 只有一句角色说明（教学构造）。Optimizer 为 General Agent。机器上有 Docker（Compose v2）和 uv。

### 3.2 逐步执行

| 步骤 / 实际模块 | 具体输入 | 动作与判断 | 具体输出 → 去向 |
|---|---|---|---|
| 1. Evaluation Center 入口（2.2） | Evaluate 页：Tested agent `biz_analyst`、runs 1、对话模型 deepseek-flash | 拼 `evaluateTail` | 新对话首条 user 消息 → 基线调用方（General Agent） |
| 2. 基线调用方 + Harbor 共享准备（2.4） | statement 的 `## How this case is run` | 检查 docker/uv；建 `benchmarks/.harbor/penguin-harness-benchmark-33895655…/`，写 `.penguin-ready`；建安装包 | 共享 checkout → 后续所有格子复用 |
| 3. 基线 30 格（2.4 Evaluator + 被测 Agent） | 每格八字段，`expected_version: 1` | 后台派发，4 格并发、返回一格补一格；每格打包 v1 State、`harbor run`、读 reward | 30 份 YAML（教学：CASE-001 为 0.00，CASE-007 为 60.00，……）→ 调用方 |
| 4. 写基线（2.3） | 30 格分数 | 调用方求平均（教学：36.67）并追加一条 v1 记录 | `scoreboard.yaml` 第 1 条；曲线上第一个点 |
| 5. Optimize 入口（2.2） | Method 默认工具包；runs 1；Round limit 3；Target 47（基线向上取整加 10） | 拼 `optimizeTail`，前置 `[use_skills]` | 新对话首条 user 消息 → Optimizer |
| 6. 确立 Reference（2.5 第 1 步） | 计分板第 1 条 | 核对 agent_id、`version: 1` 与当前 State 一致；runtime = deepseek / deepseek-flash / medium | Reference = v1，36.67 |
| 7. 诊断与假设（2.5 第 2–3 步） | 各题 `runs[].score`、statement、`.jobs/<job>/<trial>/agent/penguin/traces/` | 教学：7 道 0 分题的 Trace 显示 `answer.json` 外面包了说明文字或缺模板键，属“无法解析记 0”；假设：结束前逐键对照模板并用 `python3 -m json.tool` 校验，预言这些题的 `answer.json` 可被解析、分数大于 0 | 假设文字 → Optimizer 上下文；不读 `verifier/`、`tests/`、`solution/` |
| 8. 快照与候选（2.5 第 4–5 步） | v1 State | `snapshots/v1.tar.gz` 不存在，打包；记录原 `AGENTS.md`；追加一条通用规则；`version: 1 → 2`；可采纳检查通过 | 候选 v2 → 目标 State |
| 9. 评测候选（2.5 第 6 步 → 2.4） | 30 格，`expected_version: 2` | 每格把 v2 State 打包进容器；格子在飞时不改 State | 30 份 YAML → Optimizer |
| 10. 决定与写入（2.5 第 7–8 步） | v2 平均（教学：40.12）对 36.67 | 全部有效且 40.12 > 36.67，接受；假设是否成立单独记录（教学：7 道中 5 道变为可解析） | 计分板追加 v2 记录并解析核对；Reference = v2 |
| 11. 第 2 轮 | Reference v2 | 新假设、快照 `v2.tar.gz`、候选 v3；教学分 39.50 ≤ 40.12 | 拒绝：恢复 v2 文件和 `version: 2`，删除新建文件；v3 不写计分板、号码作废 |
| 12. 第 3 轮 | Reference v2 | 候选从 v4 开始（v3 不复用）；教学分 40.12，与 Reference 相等 | 严格大于不成立，拒绝并回滚 |
| 13. 结束 | 3 个完整有效候选轮 | 未达 47，轮次用完 | 保留 v2；对话报告列出 v1、v2、v3、v4 的分数与决定 |

可选模块未触发：Builder 只在自建题时出现；GDPevo Test 留出评测不在循环内，教程 Step 7 建议用户对保留版本另开 Evaluate；回滚到 v1 需要用户在 Agent 页导入 `snapshots/v1.tar.gz`。

**Agent 调用片段：**

```text
Agent / 对应步骤：Optimizer，步骤 5–6
Query（user）：
[use_skills]
skills: agent-optimization
[/use_skills]

Use the `agent-optimization` Skill to improve the Test Agent against its frozen Benchmark.

- test_agent_id: `biz_analyst`
- benchmark_id: `penguinharness-benchmark-gdpevo-train` (the Project's `benchmarks/penguinharness-benchmark-gdpevo-train/`, beside the agents)
- runs: `1`
- desired_score: `>=47`
- candidate_round_limit: `3`

Each round, state one falsifiable hypothesis from the current Reference and make one bounded change; …（其余为 optimizeTail 固定句）
工具请求 → 回传：read_file agent-optimization/SKILL.md → Skill 正文（工具结果）；
              exec_command 解析 scoreboard.yaml 最后一条 → "biz_analyst 1 deepseek-flash medium 36.67"（教学）
```

```text
Agent / 对应步骤：Optimizer，步骤 8
工具请求：exec_command
  cd "<PROJECT_DIR>/agents/biz_analyst" && mkdir -p snapshots && { [ -e snapshots/v1.tar.gz ] || \
  { tar --exclude=.vault.toml -czf snapshots/v1.tar.gz.tmp agent_state && mv snapshots/v1.tar.gz.tmp snapshots/v1.tar.gz; }; }
工具请求：edit_file agent_state/AGENTS.md，追加（教学构造的规则）：
  "Before you finish, open the task's answer template, check that your answer file has exactly its keys
   and nothing around the JSON object, and validate the file with a JSON parser."
工具请求：edit_file agent_state/system_config.yaml  version: 1 → version: 2
```

```text
Agent / 对应步骤：Evaluator，步骤 9 的 CASE-001
Query（子会话 user，run_subagent，run_in_background: true）：
Caller agent: default_agent — cell CASE-001-tg003-train-001 run 1
Use the `agent-evaluation` Skill. Run the specified Test Agent on the specified Case exactly once, then score that single execution.
protocol_version: 1
case_id: CASE-001-tg003-train-001
run: 1
expected_version: 2
test_agent_id: biz_analyst
benchmark_id: penguinharness-benchmark-gdpevo-train
provider: deepseek
model_id: deepseek-flash
工具请求 → 回传：
  exec_command tar --exclude=./.vault.toml --exclude=./memory --exclude=./schedule \
    -czf "$JOBS_DIR/CASE-001-tg003-train-001-run1-20261015T031500Z.agent-state.tar.gz" -C ".../agents/biz_analyst/agent_state" .
  exec_command（在 checkout 根目录）
    export PYTHONPATH="$PWD/agents"
    uvx --from harbor==0.23.0 harbor run -p benchmarks/gdpevo/tasks -i tg003-train-001 \
      -a penguin_agent:PenguinAgent -m deepseek/deepseek-flash \
      --ak thinking=medium --ak penguin_version=0.2.16 \
      --ak run_timeout=15m --ak max_turns=60 \
      --allow-agent-host <helper 打印的模型 API 主机> \
      --ak agent_state_tar="$STATE_TAR" --ak host_penguin_home="$PENGUIN_HOME" --ak host_project_id="$PROJECT_ID" \
      --ak install_bundle="$BUNDLE" \
      --agent-setup-timeout-multiplier 2.5 -k 1 -n 1 --job-name "$JOB_NAME" -o "$JOBS_DIR" -y
  read_file <trial>/result.json → verifier_result.rewards.reward = 0.5（教学）
最终交接（自写文本，纯 YAML）：
protocol_version: 1
status: ok
case_id: CASE-001-tg003-train-001
run: 1
agent_id: biz_analyst
expected_version: 2
provider: deepseek
model_id: deepseek-flash
thinking_level: medium
score: 50.00
cost: <result.json 的 agent_result.cost_usd>
duration_ms: <agent_execution 起止差>
session_id: harbor:<trial 目录名>
回到父会话：[background_task_done] user 消息 → Optimizer 记账并补派下一格
```

```text
Agent / 对应步骤：被测 Agent（容器内以 default_agent 身份加载 biz_analyst 的 v2 State），步骤 9 的 CASE-001
Query（user，适配器 run.sh：penguin run -m "$(cat instruction.md)"）：
You are given one business task from GDPevo's Support Console (CRM service-ticket resolution and escalation) environment (CRM). Your working directory `/app` holds the request as `input/prompt.txt`, … Write your final answer to `/app/answer.json`: one JSON object that follows `input/payloads/answer_template.json` exactly, with no prose around it. …
System 消息的 [developer_instructions] 里含上一步追加的规则。
工具请求 → 回传：read_file / exec_command curl http://127.0.0.1:9003/api/tickets/… → 工具结果；write_file /app/answer.json
最终交接：/app/answer.json → Harbor verifier 打分；最终回复文本不参与评分
```

```text
Agent / 对应步骤：Optimizer，步骤 10
判断（教学）：30 格全部 status: ok，runtime 一致；(…30 个 Case 平均…) = 40.12 > 36.67 → 接受
工具请求：exec_command  date -u +"%Y-%m-%dT%H:%M:%SZ"；再追加
  - time: 2026-10-15T04:40:12Z
    agent_id: biz_analyst
    version: 2
    provider: deepseek
    model_id: deepseek-flash
    thinking_level: medium
    summary_title: >-
      Validate answer.json against its template before finishing
    summary: >-
      One AGENTS.md rule: check the answer file's keys against the template and parse it before finishing.
    score: 40.12
    cost: <已知费用的平均，六位>
    duration_ms: <平均，取整>
    cases: [ …30 条，每条 runs: [ { score, cost, duration_ms, session_id: harbor:<trial> } ] … ]
  然后解析整个 scoreboard.yaml，核对 agent_id、version、score 与 session id
```

### 3.3 最终结果

教学构造的这次运行结束时，`agents/biz_analyst/agent_state/` 是 v2：`AGENTS.md` 多了一条校验答案文件的规则，`system_config.yaml` 的 `version` 为 2。`snapshots/` 下有 `v1.tar.gz`（第 1 轮前）和 `v2.tar.gz`（第 2、3 轮前）。计分板上同一条 `biz_analyst · deepseek-flash · medium` 曲线有两个点：v1 36.67、v2 40.12；v3、v4 被拒，只出现在对话报告里。30 个 trial 目录 × 4 次评测留在 `benchmarks/penguinharness-benchmark-gdpevo-train/.jobs/`。

下一次优化从计分板里与当前 `version: 2` 匹配的记录开始，新候选从 v5 起编号（`agent-optimization` 只要求从 `Reference version + 1` 开始且不复用被拒号码；v3、v4 没有快照或计分板记录，下一次会话能否知道它们已被用过，Skill 未说明，属待核实点）。要检查 40.12 是否只是在训练题上的提升，需要用户另在 GDPevo Test 上评测 v2；循环本身不做这一步。

### 3.4 对照：仓库内的官方演示数据

[ui-gallery 的 rsi-transcript.ts](https://github.com/Prism-Shadow/penguin-harness/blob/2b8116ce278656cbc184f7c40ceff1d358a87394/packages/ui-gallery/src/app/mock/rsi-transcript.ts) 是 UI 演示用的构造对话，不是实测，但它按 Skill 的顺序写出了一轮完整的默认循环，可以对照上面的消息形状：General Agent 在 Workspace 型 Benchmark `docs-qa-v1` 上优化 `docs-expert`，Reference v14 四题为 64/84/80/96（平均 81）；Optimizer 读 hooks 题的 Trace，发现只读了 `settings.md`、没打开 `hooks.md`；快照 `v14.tar.gz` 后在 `AGENTS.md` 加一条“回答配置问题前先打开该功能自己的文档页并引用设置”，`version` 改为 15；四格评测 88/86/84/96，平均 88.5 严格高于 81，接受并追加计分板，达到目标 85 后停止。与 Harbor 题相比，Workspace 题由 Evaluator 自己按 rubric 判分，被测 Agent 在 `agents/docs-expert/workspaces/` 下的目录里运行。

## 待核实

- README Demo 84 → 100 的实验条件，以及它与 AMD 博客（基线 84）是否同一实验。
- “1/70 Claude Code 成本”所用 15 道数据分析题的清单与原始日志，仓库内未找到。
- Sec A–E 钉住的 benchmark commit `c12d65bc…` 上的 Harbor 适配器未逐行比对，本报告只核对了 GDPevo 的 `33895655…` 版本。
- Evaluate 页是否在消息前加 `[use_skills] agent-evaluation`。
- 默认循环被拒绝的版本号跨会话如何避免复用：Skill 只要求不复用，被拒候选没有快照或计分板记录。
- 默认循环没有像论文工具包那样在测量前后计算 State 哈希；目标 `memory.enabled` 默认开启时，Workspace 题之间是否会通过记忆互相影响，需要实际运行确认（Harbor 打包时排除了 `memory/`）。
