# WorkSwarm Harness RSI 内部实现详解

> 本文件保留简化前的代码级详解；主线说明见[项目调研报告](../%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md)。

> 日期：2026-10-15｜源码：[code/](https://github.com/openJiuwen-ai/jiuwenswarm/tree/435039e8b74c6c1979f2255d50ee9666ac3a2d35)｜分支：`upstream/develop`  
> WorkSwarm：`435039e8b74c6c1979f2255d50ee9666ac3a2d35`；固定依赖 agent-core：`4d11bb88977f736504e56ed041c9961bfaa9f99b`，见[底层源码](https://github.com/openJiuwen-ai/agent-core/tree/4d11bb88977f736504e56ed041c9961bfaa9f99b)。  
> 官方仓库：[WorkSwarm / JiuwenSwarm](https://atomgit.com/openJiuwen/jiuwenswarm)、[agent-core](https://atomgit.com/openJiuwen/agent-core)。验证方式：固定提交源码静态分析、文档和教学数据校验；未运行模型、完整 RSI 或 benchmark。案例的模型回复、改动和分数为教学构造。版本与验证记录见[参考资料](%E6%BA%90%E7%A0%81%E4%B8%8E%E9%AA%8C%E8%AF%81%E8%AE%B0%E5%BD%95.md)。

## 1. 架构与整体流程

```mermaid
flowchart TD
    A["① 创建任务与固化材料（WorkSwarm 程序）"] --> B["② 单 Harness 编排器：epoch / batch（agent-core 程序）"]
    B -->|首次：H0 全量；后续：source / candidate / full| C["③ 任务执行 DeepAgent：加载指定 Harness 解原题"]
    C --> D["④ 独立判分：LLM Judge 或确定性评测器"]
    D --> E["② 保存评测引用，选择当前失败 case"]
    E --> F["⑤ Diagnosis Agent：逐 case 取证归因"]
    F --> G["⑥ 主机聚合与编译假设 → Planner 生成计划"]
    G --> H["⑦ 复制能力包 → Executor 生成改动 → 主机写盘与结构验证"]
    H --> I["⑧ 目标 case 复评与 behavior_check"]
    I -->|调用③④，满足局部 gate| J["暂存 provisional，更新 working refs"]
    I -->|有可用修复证据与预算| F
    I -->|无可行改进或预算结束| K["⑨ epoch 全量回放、筛选、全局晋升"]
    J -->|下个批次仍有失败| E
    J -->|本 epoch 批次结束| K
    K -->|调用③④；组合过滤后必要时再全量回放| K
    K -->|更新或保留 best；仍有下一 epoch| B
    K -->|全部通过或预算结束| L["⑩ best 发布包 → 显式安装 / 版本回滚"]
    L --> M["日常 DeepAgent 使用 active Harness"]
    B -.状态 / 进度 / 节点 / 用量.-> N["⑪ 持久化、可视化、控制与重启恢复（程序）"]
    C -.实际产物与轨迹.-> N
    D -.评分与错误.-> N
    F -.诊断记录.-> N
    H -.文件变更与候选快照.-> N
    K -.checkpoint / best refs.-> N
```

这条流程优化的是单个 Harness 能力包。任务 Agent 使用包中的指令和能力完成原题；独立评测发现失败后，诊断器提出局部原因与可检验的行为目标，Planner 选择实现方式，Executor 生成文件改动。改动先通过目标用例检查，再通过 epoch 全量回放，才可能成为下一轮的 best。

WorkSwarm 负责任务材料、服务调度、结果投影和插件安装；agent-core 实现执行、评测、归因、候选生成及选择循环。Python 发行包名是 `workswarm`，源码目录仍叫 `jiuwenswarm`。

| 对比项 | Harness 优化的实际做法 |
|---|---|
| 改进对象与固定部分 | 单包内 Prompt Section、Skill、Tool、Rail；不训练模型权重。编排器强制关闭 identity、soul、subagent、Team Skill 等优化面，也不演进改进器本身 |
| 输入 | 固定数据集、起始 Harness、tester 与 optimizer 模型、epoch 和修复预算；资产与参考材料分别交任务执行和评测 |
| 反馈与判定 | 原题执行、独立评分、失败轨迹、候选能力的真实调用与行为证据、全量成绩和历史通过集合 |
| 持续保留的结果 | 任务私有输入、评测、diagnoses/issues/hypotheses/plan、候选包、checkpoint、best/published refs、安装版本与 active 指针 |
| 迭代单位 | 一个公开 iteration 是完整 epoch；epoch 内有多个 batch，batch 内可能有多个 issue/repair attempt。它们均不同于一次模型调用 |
| 下一轮起点 | 下一 epoch 从通过全量验收的 best 开始；同 epoch 内可在 provisional working 包上累积；新实验默认从已安装 active 包或基线开始 |
| 主要实现边界 | 单角色、单候选；普通 case 默认 LOCAL 执行；Diagnosis 逐 case 串行且无子 Agent；LLM Judge 的公开 case score 为 0/1；execution_trace 是裁剪后的规范化轨迹 |

源码阅读入口：

| 模块 | 入口 |
|---|---|
| 任务创建与材料 | [services.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/services.py)、[materializer.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/materializer.py)、[model_resolver.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/model_resolver.py) |
| Provider 与主循环 | [harness_provider.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/harness_provider.py)、[single_harness/iterative.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py) |
| 任务执行与判分 | [case_backend.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_backend.py)、[case_runner.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_runner.py)、[llm_as_judge.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/llm_as_judge.py) |
| 归因与计划 | [analyzer.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluation_result_analyzer/analyzer.py)、[hypothesis.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/hypothesis.py)、[action_planner.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/action_planner.py) |
| 候选写入与版本 | [optimizer.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/optimizer.py)、[action_executor.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/action_executor.py)、[worktree_coordinator.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/worktree_coordinator.py) |
| Gate、发布与安装 | [iterative.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py)、[behavior_check.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/behavior_check.py)、[harness_activation.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/harness_activation.py) |

## 2. 模块详解

### 2.1 创建任务与固化材料

**职责与源码：**Web→Gateway→AgentServer 的 rsi.* 分发调用 `RsiTaskService.create`，为本次实验复制稳定输入并保存任务；[创建入口](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/channels/web/frontend/src/features/rsi/components/CreateExperimentDialog.tsx#L240)、[服务](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/services.py)、[材料固化](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/materializer.py)。

**输入：**name、scenario=HARNESS、input_file、model_refs.optimizer/tester、max_iterations，以及 evaluation_method/batch_size/max_repair_rounds 等训练选项。模型引用从已配置模型列表解析；直接 API 可选已安装 package_id，当前 Web 默认传空字符串。

**内部逻辑：**

1. 校验数据集、模型、名称和预算。Harness 不接受 artifact_path 或 optimization_instruction；评测支持 script_based、exact_match、llm_as_judge。
2. 解析起始包：显式已安装 package_id→RSI active→initial_harness_refs.yaml→旧 registry→Native Agent Baseline。显式选择无效报错；当前隔离评测不接受显式插件的 MCP 依赖。
3. 普通 cases 原样加载；Evo-Bench validation 经[转换器](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/validation_dataset.py)生成 case_id/input。该转换分支限制 domain=general/office，来源前缀 claw/gdpval/apex。
4. 复制数据集及 assets/reference.files；资产提供给执行，参考材料留给判分。起始包复制为 `harness/versions/baseline-<hash>/...`，单 role 包装为 harness_refs.yaml，保存哈希。
5. tester→evaluation 模型；optimizer→analysis/member_optimization 模型；LLM Judge 默认也指向 analysis。模型文件是任务私有材料，manifest 记录引用和哈希，不把密钥返回 UI。
6. 生成配置：backend=single_harness、默认 batch_size=1、max_repair_rounds=3、全量 checkpoint 开启。action groups 限 prompt/skill/tool/rail，prompt surface 限 prompt_section。search_width 已废弃；sibling_candidate_count 必须 1、improver_policy_ref 必须空。

**输出：**`rsi-<uuid8>` 任务、task.json，以及以下任务私有目录。create 返回 CREATED；Web 再调用 training.start，Worker 使其 QUEUED→RUNNING。创建与启动是两次操作；创建失败会清理尚未提交的材料。

```text
<用户工作区>/rsi/tasks/<task_id>/
├── task.json
├── input/                           # cases、资产和参考材料
├── models/                          # evaluation / analysis / member_optimization
├── config/harness_orchestrator.yaml
├── harness/harness_refs.yaml
├── harness/versions/baseline-<hash>/...
└── run/                             # 引擎评测、状态、候选引用与发布物
```

### 2.2 单 Harness 编排器：基线、epoch、batch 与源证据

**职责与源码：**[HarnessProvider._run](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/harness_provider.py#L204)转为 `IterativeSingleHarnessRequest`，调用[SingleHarnessIterativeOptimizationOrchestrator](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py)。它是普通控制程序，决定调用顺序、状态和预算。

**输入：**固定 cases、单角色 refs、模型/评测配置、max_epochs、修复预算、resume 标记。生产 Provider 对新任务设置 auto_full_baseline=True。

**内部逻辑：**

1. 核对材料与请求 fingerprint、评测协议签名，初始化 state。先用 H0 执行全部 case，经 2.3/2.4 得到 frozen baseline；以后不随候选漂移。
2. 每个 epoch 以 `best_harness_refs_path` 为起点，保存 epoch_start refs/score/retained_case_ids。本 epoch 中的临时累积版本称 working。
3. [DataLoader](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/data_loader/loader.py)加载数据集并保存 profile/batch plan。[BatchPlanner](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/data_loader/batch_planner.py)按 easy→medium→hard 分组，同难度按 dimension 轮转，组内稳定排序，再按 batch_size 切分；此处不是随机生成新题。
4. 对当前 Harness 已有有效匹配评测且通过的 case 可跳过；其他 case 取得 source evaluation。源码通过[source_evidence.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/source_evidence.py)匹配任务、包与评测协议，复用匹配结果，只对缺失或不匹配部分执行。不能复用另一个包的高分作为当前 source。
5. 将失败/未满分证据交给 2.5；每个 batch 在有限预算内循环“归因→计划→候选→局部 gate”。默认最多 3 次 repair attempt；无可执行假设、重复问题且没有新证据、预算结束等条件终止局部循环。
6. 局部通过仅更新 provisional/working；批次结束后交 2.9 全量检查。全部 case 已有当前版本的匹配通过证据时可提前结束；否则运行到 epoch 预算。

关键控制顺序可概括为：

```text
H0 全量评测并固定 baseline
for epoch:
    working = best
    for batch:
        source = 当前 working 的有效评测或匹配复用结果
        while 仍有失败且修复预算未用尽:
            issues → hypotheses → plan → candidate
            target gate / behavior check
            局部通过：working = candidate
            有可用失败证据：有限修复或再归因
    full replay / 选择保留改动 / 全局晋升
发布 best；没有下一轮时结束
```

**输出：**source eval、batch plan、completed_batches、candidate_gates、active_epoch 等状态，交后续模块并用于断点恢复。默认 candidate_holdout_cases 被强制为 0；当前数据集上的回放不能当作未见任务的泛化证明。

### 2.3 任务执行、实际产物与轨迹采集

**职责与源码：**[SingleHarnessExecutionBackend](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_backend.py)加载指定版本解原题；[CaseRunner](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_runner.py)采集产物、生成评测证据并调用 2.4。H0、source、candidate、full replay 复用同一执行层。

**输入：**case 原题、assets、指定 Harness refs、固定 tester/evaluation 模型。候选仍执行原题；诊断报告、独立参考答案和最优补丁不作为任务 Agent 的答题提示。

**内部逻辑：**建立 case workspace→暂存资产→创建执行 Agent→加载插件→运行→采集产物与轨迹→判分→写 case result/trace。先按期望产物和 artifacts 目录采集；必要时采集变化的工作区文件。收集范围由源码和 case 合同决定，不代表复制整个工作区。

| case 类型 | 实际执行环境 |
|---|---|
| 普通 Generic Harness | 非 SWE-bench 分支 sys_operation=None、restrict_to_work_dir=False；工厂创建 LOCAL、restrict_to_sandbox=False。按 case 创建目录，但未启用强制工作区文件边界，也没有为每 case 启动容器 |
| case 含 swebench mapping | 准备镜像并启动 solver Docker，绑定容器 SysOperation；通过 docker exec 在 /testbed 执行。插件加载后强制 shell_only，避免宿主文件工具绕过容器 |

LOCAL 指 AgentServer 所在环境；服务本身在容器中时就是该容器环境，不等于每个 case 单独隔离。依据：[执行分支](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_backend.py#L135)、[工厂](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/harness/factory.py#L273)。

**输出：**任务回复、实际产物、execution_status、workspace_changes、角色 trajectory、case result/trace，交评测与归因。任务 Agent 的一次答案与可持续保留的 Harness 包分别管理。

`execution_trace.json` 是评分前 `judge/normalized_trace.json` 的复制件，来自角色轨迹与 case 事件，具有以下限制：

| 处理 | 对可见证据的影响 |
|---|---|
| 按时间线展开、消息去重 | system/user 累积消息去重，响应与工具观察另行展开，不保留每次模型请求完整 messages 边界 |
| 单字段摘录 | 普通正文及拼入的 reasoning_content 取约 1200 字符；工具输入/输出/错误也各取约 1200 字符；原响应 tool_calls 有独立保留路径 |
| 消息数量上限 | 每条角色规范化轨迹最多 256 条，超出保留前 128 和后 128，中间省略 |
| 大源文件降级 | 源 JSONL 超过 2,000,000 bytes 时只读取末尾最多 64,000 bytes，生成约 2400 字符 tail 摘录 |

所以“Judge 完整读取 execution_trace 文件”不等于获得每次模型请求的完整记录。完整原始请求、工具 schema 和网络参数不能由该规范化文件保证还原。依据：[轨迹转换](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_runner.py#L827)。

#### Agent：任务执行 DeepAgent

**调用与配置：**每个待评测 case 创建一个执行 Agent，模型来自 tester/evaluation；`enable_task_loop=False`、内层 `max_iterations=100`。workspace 和 SysOperation 由 backend 选择；代码显式传 `restrict_to_work_dir=False`，实际执行约束应看所传 SysOperation，不能把它笼统写成 Docker 隔离。

**系统提示词：**基础 `SystemPromptBuilder`、运行环境与安全 rail 提示，加 `_single_harness_system_prompt`，再加载候选插件的 Prompt Section/Skill/Tool/Rail。项目追加指令的关键原文：

```text
Solve the given task with the bound expert harness and available local tools.
```

动态基础 system 由[builder.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/harness/prompts/builder.py)组装；不存在一个覆盖所有用户配置的固定完整 system 文本。

**Query 构造：**

| 阶段 | 内容与来源 | 消息角色 |
|---|---|---|
| 初次 | `Runner.run_agent(...,{"query":_case_inputs(case)})`，从 input/inputs/task_input/query/prompt/question 中取任务正文 | user |
| 后续 | 模型原生工具调用、工具结果与本 case 会话历史；插件 rail 可能追加运行时指令 | assistant / tool，rail 按其实现追加 |

**工具：**本地普通 backend 为 `read_file/write_file/edit_file/glob/list_files/grep/bash`；Windows 加 powershell，配置允许时加 code；`RSISkillUseRail` 提供 Skill 加载/发现，候选插件还可增加自身 Tool。某些 benchmark backend 使用 shell_only，不能声称所有场景工具列表相同。各基础工具参数及返回值统一见 2.3 的表；完整 schema 见[工具与交接协议](%E5%B7%A5%E5%85%B7%E4%B8%8E%E4%BA%A4%E6%8E%A5%E5%8D%8F%E8%AE%AE.md)。插件新增工具的 schema 来自被测包，不存在平台预先固定的全部名单。

**生成格式与结束条件：**模型返回 assistant 文本或原生 tool_calls；无工具调用时形成任务答案，或达到迭代限额/执行异常结束。最终交给 evaluator 的是回复、轨迹和实际产物，不要求回答中自报一个可靠分数。


任务执行及后续 Agent 按各自白名单使用以下基础工具协议；模型原生 tool_calls 属 assistant，结果进入 tool 消息。文件工具一般返回 `ToolOutput(success,data,error)`。

| 工具 | 关键参数（必填以 * 标注） | 操作、副作用与返回 |
|---|---|---|
| read_file | file_path:string*；offset/limit 可选整数 | 读文本/图片/PDF，返回带行号内容或文件类型结果；受已绑定文件系统权限控制 |
| list_files | path?:string | 目录列表，不写盘 |
| glob | pattern:string*；path?:string | 匹配路径集合，不写盘 |
| grep | pattern:string*；path、glob、type、output_mode 等可选 | ripgrep 搜索，返回内容、文件或计数 |
| write_file | file_path:string*、content:string* | 创建或覆盖；已有文件要求先读，返回写入结果 |
| edit_file | file_path:string*、old_string:string*、new_string:string*；replace_all?:bool | 精确替换，返回 replacements；已有文件要求先读 |
| bash | command:string*；timeout 等可选 | 执行受 SysOperation 与 rail 约束的命令，返回 stdout/stderr/退出状态 |
| powershell | command:string*；其余看 Windows schema | Windows 命令执行，返回执行结果 |
| code | code:string*，完整定义见[code.py schema](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/harness/prompts/tools/code.py) | 执行代码；只有显式启用的运行时才注册 |
| list_skill / skill_tool | list_skill 使用 query；skill_tool 使用 skill_name、relative_file_path 等 | 检索/读取 Skill 内容，由运行时转成指令与后续操作；不等于另一个优化 Agent |


### 2.4 独立判分：LLM Judge 的上下文、计分与失败处理

**职责与源码：**[LlmAsJudgeJudger](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/llm_as_judge.py)、[scoring.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/scoring.py)、[judge_runtime.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/judge_runtime.py)。评测方法也可为 exact_match 或 script_based；这里展开用户重点关注的 llm_as_judge。

**输入：**每个 case 独立的原题、reference、任务执行结果与采集证据。所有 case 使用相同 Judge 角色定义，但各自组织评分请求/会话；跨 case 汇总由主机程序完成。任务执行本身失败时直接记执行失败，不再调用 LLM 打分。

**内部逻辑：**先规范化评分合同→冻结证据→模型逐项判断→解析与字段校验→程序计算分数与阈值→返回 case 评分。reference.rubric 转为等权 rubric_001 等；required_behaviors 可给显式权重；answer_role=criterion 时参考答案成为额外要求，answer_role=reference 时只供参考；forbidden_behaviors 定义缺陷罚分。百分比别名必须明确且合法，不从任务名称猜评分标准。

冻结目录包含 request.json、实际 artifacts、存在时的 execution_trace.json，以及资产/参考文件；不读 live workspace、模型配置和过去评分。

| 路径 | system | user 与后续消息 |
|---|---|---|
| 一次无工具调用 | `All grading evidence is supplied inline...` + Judge 的评分 policy 与 JSON schema，去掉读文件导航指令 | request.json 的原题/回复/参考/要求；evidence_files 由路径清单替换为“路径→完整可读内容”。图像作为有文件名标签的 image_url 块，tools=None |
| Agent 取证 | 完整 judge_prompt.md，经 DeepAgent builder；包含读证据规则和最终评分 schema | 初始仅给证据目录/request.json 绝对路径、behavior/forbidden IDs 与最终输出合同。通过 assistant tool_calls→tool 返回逐步读入原题、标准、产物和轨迹 |

完整序列化证据不超过 64 KiB 才走初始内联；超过或不能内联时走 Agent 取证，不裁成摘要强行塞入。工具结果通常限制为 12000 bytes，可用 read_evidence 按 JSON Pointer、数组页或字节页继续读取。必要图片需模型配置或缓存明确确认 vision 支持。

模型返回示例（教学）：

```json
{
  "status": "completed",
  "overall_reason": "金额正确，解释部分满足",
  "behaviors": [
    {"id":"rubric_001","score":1.0,"reason":"金额正确","evidence":"artifacts/result.json: total=7"},
    {"id":"rubric_002","score":0.5,"reason":"部分解释缺失","evidence":"response 中的实际解释"}
  ],
  "forbidden_hits": []
}
```

程序要求每个 ID 恰好一次，无额外项；score 是有限 [0,1] 数值，reason/evidence/overall_reason 非空，triggered 是 bool。模型不决定权重和总分，主机计算：

```text
base = Σ(score_i × weight_i) / Σ(weight_i)
ceiling（默认）: final = min(base, 1 - max(已触发 penalty))
subtract: final = max(0, base - Σ(已触发 penalty))
passed = final >= 0.8（默认）
公开 case score = float(passed)，即 0 或 1
```

连续分保存在 assessment/metadata/optimization_signals，单项 requirements 也保留。Harness 节点平均 case score 因此是通过率，不是连续分平均；case 总分过 0.8 与单项 requirement 的 passed（score==1）分别判断。证据字段主要做非空校验，没有 behavior_check 那种逐字引文匹配。

| 失败位置 | 实际恢复或后果 |
|---|---|
| 无有效评分要求、重复 ID、非法权重/百分比、别名冲突 | 输入合同错误，不靠模型补规则 |
| 超时、空回复、429/5xx、连接异常 | 默认 judge_max_retries=2，即初次后最多再试两次；无效密钥、quota 等不自动当瞬态重试 |
| 默认 20 轮仍无 verdict | closeout 丢弃读取会话，完整冻结证据重新内联，无工具再判。实际调用 max_bytes=None，可能遇到模型上下文或超时问题 |
| JSON 无法解析 | 一次纯格式修复，只修引号/转义/分隔，不重新判分或补证据 |
| JSON 合法但漏 ID、分数为字符串、缺理由/证据等 | 内容校验失败，此处没有通用“反馈字段错误再评分”的循环 |
| 必要证据无法判定或 Judge 返回 unavailable | 不形成有效分数；缺少交付物则应记正常低分，不能冒充评测不可用 |

Judge 基础设施错误会写 evaluation_error.json（score=null）并向上抛；TeamEvaluator 仅对识别出的瞬态错误做 case 级重试，其他错误可中断本批并取消剩余并发任务。Judge 内部重试保持冻结证据，case 级重试则可能重新执行任务 Agent。完整机制与记录路径见[LLM Judge 实现说明](Harness-LLM-Judge%E5%AE%9E%E7%8E%B0%E8%AF%B4%E6%98%8E.md)。

**输出：**JudgeResult 的 pass/0–1 case score、连续分、逐项要求和证据、reason、judge_dir，供失败筛选、局部 gate 与全量检查使用。不给出 Harness 改动建议。

#### Agent：独立 evaluator_agent（只在 LLM judge 分支）

该部分的评分合同、连续分与通过率转换、两种执行路径、重试和报错边界见[Harness LLM Judge 实现说明](Harness-LLM-Judge%E5%AE%9E%E7%8E%B0%E8%AF%B4%E6%98%8E.md)。

**调用与配置：**来自[llm_as_judge.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/llm_as_judge.py)与[judge_runtime.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/judge_runtime.py)；使用 analysis/judge 模型，temperature=0。先冻结参考、任务与执行证据；小证据集可完整内联一次调用，大证据集走有预算的只读 DeepAgent。必要时有无工具 closeout 或纯 JSON 语法修复调用。

**系统提示词：**[judge_prompt.md 原文](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/judge_prompt.md)，追加到 system；要求按参考逐项判断、引用实际证据，不按执行 Agent 自述评分。最后一轮用 user 提示收束；没有交付物属于任务失败，读不到证据可能属于评测 unavailable，两者不同。

**Query 构造：**初次 user 包含冻结任务、参考和证据入口；后续 assistant/tool 读取证据，保留当次会话。纯语法修复另用 system 要求只修序列化、user 提供原结果与解析错误，不重新判分。

**工具：**只有 `read_file/list_files/glob/grep/read_evidence`。其中 `read_evidence(path:string 必填,pointer?:string,byte_offset?:int,item_offset?:int)` 读取冻结工作区内的 JSON Pointer 或字节分页，返回文件页/元数据；禁用 shell、写文件、执行 Skill 和子 Agent。完整内联、closeout 与语法修复路径无工具。

**生成格式与结束条件：**返回含 overall_reason、behaviors（id/score/reason/evidence）、forbidden_hits 的 grading JSON，经[scoring.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/scoring.py)校验 ID 覆盖、数值类型与非空理由/证据，再按可信权重和罚分计算连续分。默认连续分≥0.8 才通过，公开 case score 为 float(passed)，即 0/1；连续分另保存在 assessment 与 metadata.optimization_signals。因此该分支节点的平均 case score 是通过率。评分层主要校验证据字段非空，未实现与 behavior_check 相同的逐字引文校验。未产生 verdict、超预算恢复失败或 unavailable 不形成有效评分，可能中断本批评测；judge 独立于后面的行为核对。


### 2.5 逐 case 归因：证据、原因与可检验干预合同

**职责与源码：**[EvaluationResultAnalyzer](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluation_result_analyzer/analyzer.py)读取当前 source 或 residual eval，由 diagnosis_agent 归因。失败事实与未来干预效果分开表达。

**输入：**eval_ref、case_results/traces 路径、产生此评测的 Harness refs、source_stage、当前 case 的历史 Source/Candidate 反馈；模型真正拿到的 JSON 与证据详见下方卡片。

**内部逻辑：**筛出 evaluation_passed=false 的 case，以及非 llm_as_judge 下 score<1 的 case；每个 case 建独立 Agent、会话和证据目录，当前实现逐个 await，按稳定顺序串行。诊断读取实际轨迹和当前包，检查局部原因与竞争解释；每个 case 输出最多 3 条独立诊断。证据不足、责任角色不明或修复属于基础设施时为 unassigned。

**输出：**per_case_diagnoses.json 中的每 case diagnoses。主机按 target_ref/failure_mode 归组，必要时按不同 failed_checks/observable_behavior 区分；整理为 issues.yaml/analysis_ref.yaml，随后交 2.6 编译假设。当前没有另一个 LLM 对全部 case 联合归因。

#### Agent：diagnosis_agent

**调用与配置：**按需要诊断的 case 分别创建 Agent，使用 optimizer→analysis，max_iterations=20、诊断重试 2。见[agent_runtime.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluation_result_analyzer/agent_runtime.py)。每个 case 有独立证据工作区与会话；每次重试另建新 session，避免复用损坏历史。任务配置虽然写 `diagnosis_agent_max_concurrency=5`，当前 `_per_case_diagnosis` 实际用 `for case ... await _diagnose_one(case)` **串行执行**，未使用该并发配置。

多 case 由普通 Analyzer 程序拆分与汇总：先选 `evaluation_passed=false` 的 case，以及非 llm_as_judge 评测下 score<1 的 case；对每项独立构造 query、创建 diagnosis_agent 并获取最多三条诊断，最后确定性聚合为 issues。相同 Agent 名称表示使用同一角色定义，不表示共用一个会话分析全部 case。某个 case 取证可能涉及多轮模型/工具调用，case 数量也不等于模型调用数。

**子 Agent 能力：**该运行时调用 create_deep_agent 时未传 subagents，工厂默认 add_general_purpose_agent=false；只有配置 effective_subagents 才自动挂 SubagentRail。因此当前 diagnosis_agent 未注册 task_tool，也不能自行派发子 Agent。多 case 拆分属于主机程序编排，与模型主动委派不同。

**系统提示词：**`DIAGNOSIS_SYSTEM_PROMPT`，system；约束基于真实轨迹取证，说明能力缺口、归因目标与可检验建议。完整原文与 `PER_CASE_DIAGNOSIS_TEMPLATE` 见[提示词原文](%E6%8F%90%E7%A4%BA%E8%AF%8D%E5%8E%9F%E6%96%87.md)。

**Query 构造：**初次 user 是任务输入、响应、评分、失败信号、Harness 上下文和文件证据入口；后续 assistant/tool 为只读取证。预算末尾追加 user 收束为诊断 JSON；解析失败或证据引用冲突时传原始证据与错误要求修复。

**归因输入的字段级展开：**编排器先向 Analyzer 传 `EvaluationResultAnalysisInvocation`：eval_ref_path、case_results_dir、case_traces_dir、harness_refs_path、output_dir、source_stage、prior_candidate_feedback；single Harness 的 team_skill_ref_path 为空。Analyzer 读这些路径后，**按 case 单独构造 user query 与证据工作区**，模型并非只收到几个文件路径。真实组装见[输入 JSON 构造](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluation_result_analyzer/analyzer.py#L517)。

| 输入字段 | 具体内容与来源 | 归因用途 |
|---|---|---|
| authoritative_task_contract | case.input 原题及 provenance/policy；保留用户/benchmark 实际提出的要求 | 确定任务本来要求什么；Agent 自拟 probe 不增加原题要求 |
| authoritative_benchmark_test_contract | 有时包含 FAIL_TO_PASS、PASS_TO_PASS、公开提供的 test_patch/assertions | 确定独立验收失败行为与回归要求；不提供 gold solution patch |
| case_facts | case_id、status、score、evaluation_passed、evaluation_reason、error、judge_breakdown、training_signal | 定位本 case 的失败结果、judge 质量缺口与可用训练信号 |
| primary_evidence | evidence_summary_available/path/text，摘要正文内联上限 6000 字符 | 给失败步骤、错误和关键事件的检索入口；摘要并非完整历史 |
| deterministic_validation_inventory | 主机从执行记录整理的项目测试/验证动作及观察结果 | 判断项目测试实际执行过没有、是否通过，避免模型与日志事实矛盾 |
| deterministic_verifier_inventory | 独立 verifier 事实，如补丁应用结果、失败测试和回归测试等 | 区分本地自测成功和独立验收失败，给出可追溯解释 |
| current_harness | 产生当前 eval 的真实 role/member/aliases、完整已声明 Prompt/Skill 的文件路径、Tool/Rail 声明及包内源码路径 | 判断哪个已有能力涉及失败、可能改哪个作用面；声明不证明运行时激活，运行时默认指令/模型配置不在此上下文 |
| anchor_signals | method、当前 case 的 exec_failures/judge_failures/error_clusters/method_specific | 给确定性失败线索，缩小取证范围 |
| prior_candidate_feedback | 当前 case 最近最多 3 次 Source/Candidate 实验，结构化内容上限 8000 字符 | 修复循环中观察哪些检查新通过、哪些回退、干预是否调用/改变行为，修正被反证的原因假设 |
| analysis_stage | single_harness_batch 或 single_harness_residual_repair 等 | 指明是初次批次诊断还是候选失败后的再诊断 |
| fallback_excerpts | 原题与任务执行 Agent 回复摘录 | 证据缺失时保留最基本上下文；回复不替代实际产物 |
| retrieved_experience / experience_usage_policy | 可选检索经验，压缩上限 2000 字符 | 提供待验证的历史假设；当前证据仍需独立支撑结论 |

除内联 JSON，主机还准备以下可读证据；模型工具只能在该诊断工作区内取证：

```text
diagnosis workspace/
├── evidence_summary.md
├── execution_history.json       # 已记录的规范化消息和工具结果；排除 system 与无关 metadata
├── repository_snapshot.json    # 快照/产物是否缺失、可读的清单
├── repository/                 # 有条件提供：当次被评测工作区的只读副本
├── source_patch.diff           # 有条件提供：任务执行 Agent 提交的补丁
├── artifacts/                  # 有条件提供：实际生成文件
└── current_harness/            # 产生此次评测的 Harness 声明/指令/本地资源代码
```

因此它能追溯“要求→观察→决策→工具操作→产物/验收失败”，并检查竞争解释。禁止读 gold/solution patch、评测器实现和工作区外材料；缺失证据记不确定，不能推断某操作从未发生。

**工具：**`read_file/glob/list_files/grep/bash`，来自 `RSISysOperationRail(read_only=True,bash_pipefail=True,bash_deny_patterns=...)`；bash 另受诊断拒绝规则约束。没有 write_file/edit_file；只读 rail 仍包含受约束 shell，不能写成“完全无执行工具”。

**生成格式与结束条件：**case diagnoses JSON，含 target_ref、evidence_refs、recommendation 等字段；归因到具体 role 的 prompt/skill/tool/rail/config。主机解析、验证引用并筛掉不能支撑优化的项目。聚合是确定性函数 `_aggregate_structured_diagnoses`，不是额外 Aggregator Agent。

**归因输出的字段级展开：**模型必须返回一个 JSON 对象，顶层 `diagnoses` 数组含 1–3 项，优先少量有证据的独立原因。完整模型 schema 见[DIAGNOSIS_SYSTEM_PROMPT](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluation_result_analyzer/analyzer.py#L100)。

| 输出字段 | 含义与下游用途 |
|---|---|
| issue_category / target_ref | 归属范围与建议作用面。单 Harness 典型为 `member_harness.<真实role>.prompt/skill/tool/rail/config`；证据或角色不明为 unassigned。配置作用面仍需受后续允许修改范围约束 |
| severity / summary / failure_mode | 严重性、一句具体原因、结构化失败标签，供 issue 排序和聚类 |
| failure_cluster | failed_checks + observable_behavior，说明该条原因实际解释哪些失败，避免用一个原因包揽所有问题 |
| root_cause / critical_mistake | 有证据支持的局部原因、最早决定性错误，应关联具体执行步骤 |
| evidence_refs / affected_components | trace_id、role、message_index、step_pointer 等引用，以及涉及的实际组件 |
| general_mechanism / recommendation | 可复用的行为改变机制与具体干预建议；未来效果仍要复评验证 |
| decision_contract | wrong_decision、causal_distinction、required_action、acceptance_observable、scope_boundary、activation_phase；定义触发时机、改什么行为、如何验收和避免误伤 |
| validation_observations | 项目测试 attempted/result、独立 verifier 结果，以及二者矛盾的解释 |
| verifier_observations | patch_successfully_applied、failed_fail_to_pass_tests、failed_pass_to_pass_tests |
| confidence | high/medium/low，表示当前局部原因的证据强度，不代表未来提升概率 |

例如本报告 csv-2 的归因可以表达为以下**教学输出片段**（省略验证观察等字段）：

```json
{
  "diagnoses": [{
    "issue_category": "member_harness",
    "severity": "medium",
    "summary": "金额转换前未处理空字段，导致求和脚本终止",
    "failure_mode": "missing_input_normalization",
    "failure_cluster": {
      "failed_checks": ["result_json_correct"],
      "observable_behavior": "空金额触发 ValueError，未交付 result.json"
    },
    "root_cause": "脚本直接把原始金额字段传给 float",
    "critical_mistake": "validation_harness 在构造数值转换时未先处理空字段",
    "target_ref": "member_harness.validation_harness.skill",
    "evidence_refs": [{
      "trace_id": "csv-2-trace",
      "role": "validation_harness",
      "message_index": 3,
      "step_pointer": "step_3"
    }],
    "affected_components": ["validation_harness"],
    "general_mechanism": "数值汇总前按原题要求规范化缺失值，并保留合法负数",
    "recommendation": "为 CSV 金额汇总增加输入规范化的可复用操作流程",
    "decision_contract": {
      "wrong_decision": "对未规范化的金额字段直接做数值转换",
      "causal_distinction": "空白金额需要跳过，非空负数仍是有效金额",
      "required_action": "数值转换前识别空白字段，按任务规则处理后再汇总",
      "acceptance_observable": "含空金额的输入不崩溃，汇总结果符合原题规则",
      "scope_boundary": ["合法负数不能作为缺失值过滤"],
      "activation_phase": "during_investigation"
    },
    "confidence": "high"
  }]
}
```

上例 trace/步骤是教学代号。target_ref 是建议载体，不能由这个字符串直接断言失败必由 Skill 缺失造成；Planner 还需结合现有 Harness 选择允许的实现载体，配对评测验证干预。

**从模型输出到优化器交接：**主机按 target_ref + failure_mode 聚合，必要时区分不同 failed_checks/observable_behavior；按 severity/confidence 排序，默认最多 8 个 issues、每个最多 3 条 case evidence。归因字段移入 `TeamIssue.metadata.attribution`，另补 issue_id、affected_cases、optimization_target、target_members 等，写 `issues.yaml` 和 `analysis_ref.yaml`。unassigned、分析失败或证据管线问题不转成有效优化目标。单 Harness 会把超出可用 Team Skill 边界的归属约束回现有 member Harness。

之后普通程序[compile_optimization_hypotheses](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/hypothesis.py#L26)生成带 target_case_ids、required_behavior、decision_contract、lever_policy 与内容哈希的 `optimization_hypotheses.yaml`，再交 Planner。归因 Agent 输出止于诊断和可检验干预合同；候选文件由 Executor 生成，是否保留由 gate 决定。


### 2.6 编译固定假设与 Planner：把归因转成修改计划

**职责与源码：**[hypothesis.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/hypothesis.py)编译合同；[MemberOptimizer](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/optimizer.py)组织规划；[action_planner.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/action_planner.py)生成并校验计划。

**输入：**issues 的 metadata.attribution、affected_cases、当前包结构、原题、拒绝候选历史、journal/lever_scoreboard。

**内部逻辑：**

1. 归因是单 case 的局部原因及待验证建议；主机绑定真实 target_case_ids，编译 required_behavior、decision_contract、public_trigger、decisive_probe、lever_policy 等。acceptance_observable 必须非空，合同正文生成 content_sha256 和 hypothesis_id；加载时重新算哈希，避免后续静默改目标。
2. single_harness 路径责任 role 已知，程序直接编译 role/mechanism/selection 输入，跳过通用 Team 路径的 RoleAttributor 与 MechanismAttributor 两个模型调用。
3. Planner 读取失败证据与现有 Harness，选择允许的实现载体、增删改操作、目标文件、依赖/执行波次、声明写范围和预期效果。归因建议 skill 不等于必须新建 Skill；具体载体还受现有包、lever_policy 和允许作用面约束。
4. 主机校验 action 类型、role/issue 归属、路径、假设绑定和计划一致性；single_harness 一个计划最多 3 个动作。非法/无动作计划不进入改包；格式错误或拒绝有有限恢复。

**输出：**optimization_hypotheses.yaml、plan.yaml、candidate_manifest.yaml；交 Executor。关键计划字段：

| 字段 | 用途 |
|---|---|
| action_id / role / attributed_issue_ids | 哪个动作解决哪个 role 的哪个 issue |
| action_group / operation / action_type | Prompt/Skill/Tool/Rail 与增删改等操作 |
| target_path / declared_write_paths | 实际作用点与允许写入文件范围 |
| description / rationale / expected_effect | 执行要求、依据与期望行为 |
| depends_on / run_if / action_waves | 多动作依赖及执行顺序 |
| constraints | 固定 hypothesis/decision contract、资源与实现边界等 |

Planner 不修改文件；它的交接是受约束计划。具体写入在 2.7。

#### Agent：member_action_planner

**调用与配置：**MemberOptimizer 调用，optimizer→member_optimization 模型，最多 15 次内层迭代；[PlannerEvidenceRail](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/agents/rails/planner_evidence.py)提供只读证据能力。计划结构重试限额在调用处至多取 1。

**系统提示词：**[action_planning.md](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/agents/prompts/action_planning.md)，system；先读相关失败轨迹与 Harness 文件，再给受约束计划；不能重新发明已冻结的因果假设或绕过允许作用面。

**Query 构造：**user 包含 target role、已编译的 role/mechanism 输入、action definitions、固定 hypotheses、拒绝能力、历史 journal/scoreboard 与验证错误。后续工具证据保留在 PlannerEvidenceRail；收尾恢复调用使用原 system + “取证已结束”的 system，以及原请求、已收集证据、前一稿的 user JSON，`tools=None`。

**工具：**`read_file/glob/list_files/grep`，无 shell、无写入；不是让 Planner 自己修改候选。

**生成格式与结束条件：**YAML/JSON object，解析为 `MemberOptimizationPlan`，actions 具体包含 action_id、role、action_group、operation、action_type、target_path、description、约束与声明写路径等；主机验证合法后写 `plan.yaml`。格式错误或作用面违规被拒绝/有限重试，不进入执行。


### 2.7 Executor：复制能力包、修改、合并与候选快照

**职责与源码：**[MemberWorktreeCoordinator](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/worktree_coordinator.py)、[action_executor.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/action_executor.py)、[verification.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/verification.py)、[MemberOptimizer._publish](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/optimizer.py#L651)。

**输入：**已校验 plan、当前 source refs、model_config_ref、允许写路径与固定假设。源包可以是 H0、best、本 epoch 的 provisional working，或符合局部修复条件的候选副本。

**内部逻辑：**

1. 当前源包复制到 role integration 目录；每个 action 再从 integration 复制独立副本。这里名为 worktree，实际用 copytree/copy2 维护目录，不是 Git 分支或 Git worktree。
2. Executor 生成声明范围内的改动。Skill/Tool 用直接模型调用返回完整 file_writes；Prompt/Rail 使用 DeepAgent 包装，同样交接结构化文件内容，由主机校验写盘。
3. 写入前拒绝绝对/越界路径；写入后快照比较实际变化，拒绝越过 declared_write_paths 的文件。模型自报 success 但声明路径无变化也失败。主机同步注册表、验证 Skill frontmatter 和资源结构。
4. 每个 wave/subwave 只把成功 action 的 changed_files 复制或删除合并回 integration，失败动作不合并；依赖失败的动作按 run_if 跳过。
5. 确定性 verifier 检查结构、加载与动作合同，必要时调用 repair，再验证。repair 返回 attempted 不能当 verified；模型辅助能力取决于实际工具接线，见下方卡片。
6. verification passed 后，在 defer_publish=True 模式把 integration 复制成该 optimization run 的 candidate 快照，写 candidate_harness_refs.yaml，promotion_status=pending_gate；未覆盖已接受 best 或 active 包。

短目录布局由[path_layout.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/path_layout.py)决定。审计记录与运行副本分离，典型相对形态如下：

```text
member_optimizations/member_optimization_001/
├── plan.yaml / candidate_manifest.yaml
├── execution_results.json / verification.json / fix_result.json
└── candidate_harness_refs.yaml

<短运行根>/runs/m001/
├── wt/<role_hash>/i/                       # 可变 integration
├── wt/<role_hash>/a/<wave>/<action_hash>/   # 每 action 的复制副本
└── candidate/r<role_hash>/                 # 本 run 的候选快照
```

**输出：**候选包、refs、实际 changed_files 与执行/验证结果，交 2.8。改进可以是 Skill Markdown、Prompt Section 或插件 Tool/Rail Python；这里不会直接改 WorkSwarm/agent-core 框架源码。任务 case 中重新生成的业务代码是测试新 Harness 的执行产物，不是同一个版本对象。

#### Agent / 模型调用：member_action_executor

**调用与配置：**每个已批准 action 调用；optimizer→member_optimization，工作区为 action worktree。必须区分两条实现：Skill/Tool 使用直接模型调用，Prompt/Rail 使用 DeepAgent 包装。

**系统提示词：**[action_execution.md](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/agents/prompts/action_execution.md)。Skill/Tool 在 `_invoke_direct_action` 中明确以 system + user 调用、`tools=None`、temperature=0；Prompt/Rail 同一 prompt 经 DeepAgent system builder，max_iterations=8。

**Query 构造：**user 包含单个 action、固定 hypothesis/decision contract、目标包信息、现有声明文件内容、允许写路径。失败后提供前次输出与验证错误，最多三轮结构生成尝试。不是把完整运行时任务历史任意交给改写器。

**工具：**Skill/Tool 直接调用无工具。Prompt/Rail 的本 factory 没有显式挂载文件或 shell rail，也没有注册外部工具；它们按结构化 file_writes 交接，由主机写盘。不能根据 prompt 中“allowed_tools”措辞认定模型获得了这些工具。

**生成格式与结束条件：**

```json
{"status":"succeeded","file_writes":[{"path":"声明范围内的相对路径","content":"完整文件内容"}],"errors":[]}
```

主机逐项检查路径、文件内容与动作声明后写 worktree，同步 skills/tools/rails/prompt 注册；再验证产物资源。空产物、越界或生成截断不能当成功。每个 action 的结果含 status、changed_files、declared_write_paths、error；后续发布仍由主机负责。


#### Agent：member_harness_verifier_repair（可选）

**调用与配置：**确定性验证存在可修复失败时调用，optimizer→member_optimization、max_iterations=8；见[verification.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/verification.py#L1114)。无可修复检查时直接返回失败，不为凑流程调用模型。

**系统提示词：**[verification_repair.md](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/member_optimizer/agents/prompts/verification_repair.md)，经 DeepAgent system；只能处理结构/交付失败，不获得修改独立任务评分的权限。

**Query 构造：**user 给 role、integration worktree、失败检查及相关文件内容；不是原任务答案。后续沿该修复会话处理。factory 未显式注册工具或 SysOperationRail，不能把此 Agent 描述为自动拥有完整 shell/文件工具。

**生成格式与结束条件：**这条调用抽取模型文本作为 repair description，返回 `status:"attempted"` 的 RepairItem；这不是 verified。是否修复成功取决于后续确定性校验和候选效果评测。此版本的工具接线边界本身就是核对修复实际能力时的检查点。


### 2.8 局部 Gate：目标复评、真实激活、行为核对与有限修复

**职责与源码：**[iterative.py::_candidate_gate](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py#L1272)、[behavior_check.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/behavior_check.py)。判断候选是否值得在本 epoch 暂存，以及失败后是否有新的修复证据。

**输入：**source/candidate refs、source eval、当前 batch、固定 target_case_ids、candidate capabilities/activation_phase/decision_contract、执行与验证状态。

**内部逻辑：**

1. source 存在执行/评测错误，或目标 case 被基础设施 skip 时，结果为 inconclusive；源证据不可靠就不能证明候选改善。MemberOptimizer 未成功或 refs 未变化时直接拒绝。
2. 根据 capability 归属绑定目标集合，和 batch case_ids 取交集；仅用原题复评该候选承担的 target cases。非目标 case 的回归验证推迟到 2.9，不让每个局部动作被无关采样波动绑住。
3. 原先失败的目标都要产生大于配置最小 delta 的改善，不能有目标退步。新增 Tool/Skill 必须在对应目标真实调用，并符合 activation_phase；仅包中存在、已加载或最后口头提到不能代替执行证据。
4. local accepted 的初始条件是：candidate eval 无 error、目标改善、无缺失的预期 Tool/Skill 调用、无失败机器证据。默认 min target delta=0；LLM Judge 的 case score 为 0/1，因此这条公开分数改善通常表现为失败→通过，连续分另用于细粒度反馈。
5. 存在 decision_contract 时调用 behavior_check 比较两侧产物/实际操作。任务分通过但行为合同不支持 verified，也会撤销局部 accepted。它检查机制，不改 Judge 的任务分。
6. 通过后 gate 标 provisional，working refs 更新为候选，继续剩余失败 case/batch。只有残留问题仍可优化且预算未用尽才继续。

失败修复分支并非一律从旧 best 重做：

| 观察 | 控制程序怎样继续 |
|---|---|
| 能力没有在正确阶段使用，或实际操作未改变 | 可按 repair_activation/repair_execution 反馈修复；符合条件时复用原分析 |
| 目标存在可测的部分进展且没有回退/缺失调用/机器失败 | 当候选目标覆盖全部当前 active cases、评测完整时，可把 candidate 保留为本 batch 的 repair_refs 继续修复；尚未晋升为 best |
| 结果给出反证或仍有其他失败原因 | 携带当前 case 的 Source/Candidate 反馈重新归因，允许修正原因假设 |
| source/candidate 证据不完整或没有可用修复线索 | 不放行；预算、问题去重与可执行假设条件终止循环 |

`_candidate_can_continue_locally` 要求没有要求/FAIL_TO_PASS/PASS_TO_PASS/atomic check 回退、没有 error/skip、目标集合与评测结果完整对应。部分进展不自动等于局部通过。

**输出：**gate 的 accepted/status/reason、source/candidate scores、target IDs、能力调用/行为证据、失败分类与修复反馈，写 candidate_gates 和优化 journal/lever_scoreboard；通过仅意味着 provisional。

#### 模型调用：behavior_check

**调用与配置：**每个有 decision_contract 的目标最多做一次同证据核对；模型来自 analysis，调用有 900 秒边界与一次重试，结果按 prompt、模型配置、证据和 contract 哈希缓存。它是无工具比较调用，不是任务执行或独立 benchmark judge。

**系统提示词：**`behavior_check.py::_PROMPT`，system；关键原文：

```text
Do not grade the whole task or infer mechanism success from score,
component name, loading, or self-reported intent.
```

**Query 构造：**user JSON 包含 checks、case_id、source/candidate eval 路径以及两侧文件内容；没有后续工具请求，失败依同请求重试。缺失/截断证据保留 unknown。

**工具：**无，`tools=None`。

**生成格式与结束条件：**`source_check/candidate_check/behavior_changed` 均为 yes/no/unknown，附 `{side,file,quote}` 证据数组；主机核对引文确实在相应侧文件中。`source=no,candidate=yes` 且任务通过才走 verified；无行为变化、能力未触发或证据不确定分别进入修复/补证据路径。此结果和评分字段分开保存。


### 2.9 Epoch 全量检查：组合过滤、保护通过用例与 best 选择

**职责与源码：**[iterative.py 的 epoch checkpoint](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py#L781)、[_select_gate_from_epoch_checkpoint](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py#L3284)、[_globally_promotable](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py#L3374)。

**输入：**epoch 起点 best、working 中累计的 provisional 改动、全部原题、旧 best eval 与受保护成功集合。

**内部逻辑：**

1. 对累计 working 包做一次完整原题回放，经 2.3/2.4 得到 full eval。已有 best score 且本 epoch 没有 provisional 时，可跳过无意义的重复 full evaluation。
2. 每项 provisional 依据自己的目标判断保留：目标仍通过，机器证据没有相应失败，相关 Tool/Skill 仍真实使用。不能靠另一个改动的高分遮住本项失效。
3. 部分保留、部分移除时，从 epoch 安全起点组合 retained changes，得到新的 selected 包；对这个实际 selected 包再执行 selected_full。第一次累计包的成绩不能借给重新组合后的包。
4. selected_full 仍不能验证保留效果时拒绝，不反复拆包直到凑出高分。
5. 全局晋升再检查：selected 平均分不低于 previous_best（epsilon=1e-9）；previous_best 已通过 case 仍通过；其他受保护历史成功不丢失；selected 没有错误或机器证据不确定。
6. 晋升成功更新 best_score/best_eval_ref_path/best_harness_refs_path/retained_case_ids。失败恢复 epoch_start refs/score/retained set。平分可以在其余 gate 满足时晋升；不是遍历所有历史候选取数值最大值。

**输出：**epoch_checkpoints、各 candidate 的最终 accepted/rejected、promotion_applied/reason、selected refs/eval，以及下一 epoch 的 best。每个 epoch 的公共演进树节点来自该 checkpoint，不把每个修复 action 都当作 iteration。

| 所处阶段 | 下一次优化从哪里开始 |
|---|---|
| 同 batch 有安全的部分进展 | 可用局部 repair_refs，受 2.8 严格限制 |
| 同 epoch 下一批次 | 从最近局部通过的 working 继续累积 |
| 下一 epoch | 从已全量验收的 best 开始；没有新晋升则沿用旧 best |
| resume | 校验 fingerprint，读取 completed_batches/checkpoints，恢复已确认进度 |
| 新建另一个实验 | 重新解析显式选择/已安装 active/基线；不会扫描所有历史任务挑最高分 |

例如一个教学 10-case 集合：H0=6/10，H1=7/10 且旧通过集合无回退，则 H1 晋升；H2=8/10 但丢失一个旧通过 case，则拒绝 H2，下一 epoch 继续以 H1 为起点。成绩上升与受保护行为保持是两个独立条件。

### 2.10 Harness 版本、最终发布、安装与回滚

**职责与源码：**[最终发布函数](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/single_harness/iterative.py#L4052)、[RsiHarnessInstaller](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/harness_activation.py#L556)、[RsiHarnessActivationStore](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/harness_activation.py#L299)。将通过评测的版本变成稳定发布包，再接入日常 Agent。

**输入：**state 的 best refs、candidate gate 记录；用户显式 install(task_id) 或 rollback(installation_id)。

**内部逻辑：**版本身份与生命周期分别管理：

| 版本或引用 | 保存与变化方式 |
|---|---|
| H0 / 初始 baseline | 任务创建时复制并记内容哈希，refs 固定；frozen baseline eval 固定 |
| integration / action worktree | 复制出来的可修改工作目录，用于生成和合并文件 |
| candidate | 每个 member_optimization run 的独立快照，candidate_harness_refs.yaml 指向它 |
| working_harness_refs_path | 本 epoch 暂存的累积候选，尚未完成全量验收 |
| best_harness_refs_path | 当前通过全局晋升规则的版本；伴随 best_score/eval 和 retained cases 更新 |
| published_harness_refs_path | 最终稳定发布引用，源是 best，包复制进 run/published 的边界内 |
| active installation | 用户安装后由独立 active/history 指针管理，用于日常 Agent 与新实验默认起点 |

最终发布函数先检查是否存在 accepted gate；没有则写 not_published_no_improvement。满足发布入口后复制 `best_harness_refs_path` 指向的包，不从所有候选中重新按分排序。candidate accepted 记录与 epoch promotion_applied 是不同字段；判断“已晋升”应检查后者和 best 引用，不能只看某个 action 的 accepted。

安装要求 task 为 HARNESS+COMPLETED，publication_status=published，refs 和单包 manifest 合法且位于任务发布边界内。主机计算包哈希生成 `rsi-harness-<hash16>`，复制到 `harness/versions/<installation_id>/<extension_name>`，登记插件，广播 live Agent 热加载，提交 active/history 与任务 provenance。相同 task/hash 安装幂等。

active 指针或 provenance 写失败会补偿旧 live 版本和旧指针、撤销本次 catalog 登记；补偿也失败时明确报 conflict。回滚可以选择保留的安装版本；存在 QUEUED/RUNNING/PAUSED RSI 任务时拒绝回滚。优化完成不会自动覆盖日常 Agent，用户安装后新实验才可能默认从该 active 版本开始。

**输出：**发布 refs、publication_status、安装版本/哈希/来源 task-node-role、hot_load 统计、active/history 和 rsi_installation；活动版本关联的任务有删除保护。

### 2.11 事件持久化、查询投影、暂停终止与重启恢复

**职责与源码：**[worker.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/worker.py)、[task_store.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/task_store.py)、[event_consumer.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/event_consumer.py)、[projector.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/projector.py)、[recovery.py](https://github.com/openJiuwen-ai/jiuwenswarm/blob/435039e8b74c6c1979f2255d50ee9666ac3a2d35/jiuwenswarm/agents/harness/common/rsi/recovery.py)。

**输入：**状态/进度/节点/用量事件、Provider state/report、task 控制命令。

**内部逻辑：**

1. Worker 以公共单执行槽驱动任务，连接容量 128 的事件队列；结束前排空已进入队列的事件。单任务内部 full evaluation 可通过 case_concurrency 并发，Diagnosis 的串行实现见 2.5。
2. Store 权威状态是 CREATED→QUEUED→RUNNING→COMPLETED/FAILED/TERMINATED；PAUSED 恢复后重新 QUEUED。迟到的引擎状态不能把服务终态倒退成 running。
3. 每个收到事件追加 events.jsonl，带 schema_version/time/task_id/type/payload。投影 progress、tree.json、usage 后向来源 Web session 推送；查询用 Provider 真快照与磁盘投影补齐，不把一次 Web 推送作为唯一事实。
4. 用量区分调用增量与累计进度，避免重复累加；保存 input/output/cache_hit/call_count、节点/迭代分布。cost_estimate 不能当作统一单价算法已精确计算的费用。
5. 报告/树/候选文件可定位与浏览；文件发下载链接，目录经 files.list/get 浏览。最佳包下载与安装是不同操作，诊断结果或 case 答案也不是已启用插件。
6. HarnessProvider 声明 supports_pause=False、supports_resume=True、supports_terminate=False。运行中没有 Provider 真暂停；terminate 由 Worker 取消执行协程，引擎保存 terminated。恢复前检查任务材料哈希及引擎 fingerprint。
7. 服务重启只对账，不自动调用模型：旧 QUEUED→PAUSED（queue_lost）；旧 RUNNING 若 Provider 已终态则同步终态，否则→PAUSED（execution_detached）。显式 resume 后才续跑，并按 completed_batches/checkpoints 跳过已确认步骤。

**输出：**task.json/status_history、events.jsonl、tree.json、single_harness_state/report、评测/诊断/候选和安装审计文件；Web 的 status.changed/progress/tree.delta 投影。运行/暂停任务与活动版本有删除保护。

典型审计目录：

```text
<task>/
├── task.json / events.jsonl / tree.json
├── input/ / models/ / config/ / harness/
└── run/
    ├── single_harness_state.yaml / single_harness_report.yaml
    ├── evaluations/frozen_baseline/
    ├── evaluations/e001/b001/source/
    ├── evaluations/e001/b001/analysis/
    │   └── issues.yaml / analysis_ref.yaml / optimization_hypotheses.yaml
    ├── evaluations/e001/b001/attempts/
    ├── evaluations/e001/full/                # 组合过滤时另有 selected_full
    ├── member_optimizations/                 # plan、执行、验证、candidate refs
    ├── epoch_selections/                     # 条件触发的 retained-change 重组
    └── published/                            # 最终发布包
```

短路径运行副本可能由 path_layout 放到邻接 mh 根；应以 state、candidate refs 与 runtime_worktrees_dir 定位，不能仅凭示意目录猜路径。长提示词与完整 schema 见[提示词原文](%E6%8F%90%E7%A4%BA%E8%AF%8D%E5%8E%9F%E6%96%87.md)、[工具与交接协议](%E5%B7%A5%E5%85%B7%E4%B8%8E%E4%BA%A4%E6%8E%A5%E5%8D%8F%E8%AE%AE.md)。

## 3. 一个例子走完全部流程

### 3.1 来源与初始条件

**来源：教学构造，未运行完整实验。**使用[教学数据集](%E6%95%99%E5%AD%A6%E6%95%B0%E6%8D%AE%E9%9B%86.json)，调用顺序来自固定提交，所有模型回复、轨迹、候选文件和分数均为解释性假设。H0/H1/H2 是本节版本代号，不是平台固定版本名。

**任务与初始状态：**三个 case 都要求把输入 CSV 汇总为真实 result.json。csv-2 用 CSV 的 `""` 表示空字段，避免空物理行被标准解析器直接跳过。

| case | amount 输入 | 独立参考要求 |
|---|---|---|
| csv-1 | 10、20 | total=30、valid_rows=2 |
| csv-2 | 10、空字符串、-3 | total=7、valid_rows=2；忽略空金额，保留负数 |
| csv-3 | 2.5、-0.5 | total=2、valid_rows=2；不能丢弃负数 |

起点为无新增 CSV 能力的 Native Agent Baseline，role=validation_harness。配置为 tester-model/optimizer-model（用户已配置模型的教学代称）、llm_as_judge、max_iterations=2、batch_size=1、max_repair_rounds=3。假设 H0 三项 case score 为 1/0/0：csv-2 未处理空值而崩溃；csv-3 错误过滤负数，得到 2.5。baseline=1/3。

### 3.2 逐步执行

| 步骤 / 模块 | 具体输入 | 动作与判断 | 具体输出 → 去向 |
|---|---|---|---|
| 1 / ① 创建与固化 | 数据集、模型、HARNESS、2 epochs | 复制数据和 H0；写固定 refs、哈希、模型文件与配置 | task.json + CREATED → start |
| 2 / ②⑪ 入队与编排 | task_id、固定材料 | QUEUED→RUNNING；创建 fingerprint/state | H0 请求 → 执行与评测 |
| 3 / ③ 执行 H0 | 三道原题 + H0 | tester 生成并执行任务代码；采集真实文件、轨迹 | csv-2 ValueError；csv-3 total=2.5 → Judge 证据 |
| 4 / ④ 固定基线 | 每 case 原题/rubric/产物/轨迹 | 独立 Judge 给逐项分；主机算连续分与通过阈值 | case score=1/0/0，baseline=1/3；冻结 eval |
| 5 / ②⑤ csv-2 归因 | H0 匹配源证据 | csv-1 可跳过；独立 Diagnosis 查空字段转换和错误，主机聚合 | issue_001：缺少输入规范化；合同要求保留负数 → hypothesis |
| 6 / ⑥ 计划 | issue、固定合同、当前包 | Planner 读证据，计划新增可复用 CSV Skill，声明写路径 | plan.actions：skill/add，目标 csv-2 → Executor |
| 7 / ⑦ 副本生成 | H0、plan、允许写路径 | 复制 integration/action；Skill Executor 无工具返回 file_writes；主机写盘、注册、验证 | H1 candidate refs，pending_gate |
| 8 / ③④⑧ csv-2 复评 | H1 + 同一原题 | 本例设 tester 先加载 Skill，再生成规范化脚本；产物 total=7/rows=2 | Judge case score=1，能力调用记录 → local gate |
| 9 / ⑧ 行为核对 | source/candidate 文件与合同 | 核对实际空值处理和负数边界，引文验证通过 | source=no、candidate=yes、changed=yes → H1 provisional |
| 10 / ②⑧ 处理 csv-3 | 当前 working=H1、csv-3 | 本例设 Skill 触发描述偏向空值场景；csv-3 仍未使用正确负数流程，候选改动未通过行为/任务检查；局部预算结束 | csv-3 未修复，working 仍为 H1；失败反馈归档 |
| 11 / ⑨ epoch 1 全量 | H1 + 全部原题、旧 H0 通过集合 | 假设 full scores=1/1/0，csv-2 的能力在目标实际使用，csv-1 不回退 | H1 晋升，best_score=2/3、retained={csv-1,csv-2} |
| 12 / ②⑤⑥ epoch 2 | best=H1、csv-3 的当前失败与先前反馈 | 从 H1 开始；Diagnosis 单独分析未保留负数的真实操作，Planner 扩大现有 Skill 的适用触发并保持边界 | 修改计划绑定 csv-3，旧合同和成功证据保留 |
| 13 / ⑦⑧ 第二候选 | H1 副本、修改计划、csv-3 | Executor 返回完整 Skill 修改；主机验证；tester 重新做题，保留 -0.5 得 total=2 | H2 局部复评/行为验证通过，provisional |
| 14 / ⑨ epoch 2 全量 | H2 + 三道原题、旧通过 csv-1/csv-2 | 本例设 full scores=1/1/1，目标和历史通过集合均保持 | best=H2、best_score=1、promotion_applied=true |
| 15 / ⑩⑪ 发布完成 | best=H2、accepted gate、预算结束 | 发布 H2，保存 state/report；Worker 确认 completed | published refs、COMPLETED → Web 查看 |
| 16 / ⑩ 显式安装 | install(task_id) | 校验发布包、复制内容寻址版本、登记、热加载、提交 active/provenance | 日常 Agent 与下一次新建实验可选 H2 |

未触发的可选分支：本例包结构验证通过，未调用 verifier_repair；没有“一部分 provisional 保留、一部分移除”的组合过滤，因此没有 selected_full；未发生模型超时、JSON 修复、pause/resume/terminate 或安装回滚。若真实触发，按第 2 节对应规则执行，不为案例补出成功结果。

**Agent 关键消息往返：**均为教学片段，省略字段处不表示可直接执行的完整请求。

```text
任务执行 Agent / 步骤 3，H0 的 csv-2
system：任务执行基础指令 + H0 包。
user：汇总 amount=10、空字段、-3；忽略空金额、保留负数，写 result.json。
assistant → write_file：solve.py 中直接 float(row["amount"])。
tool：写入成功。
assistant → bash：python solve.py。
tool：ValueError: could not convert string to float: ''。
交接：真实失败轨迹及未交付 result.json 的事实 → Judge。

LLM Judge / 步骤 4、8、13、14
system：独立评分 policy/schema。
user（小证据内联）：原题、rubric、response、artifacts 和规范化轨迹内容。
或 user（Agent 路径）：request.json 入口和要求 IDs。
assistant → read_file/read_evidence → tool：冻结任务、实际结果文件和相关执行页。
assistant：behaviors=[{id,score,reason,evidence},...]，forbidden_hits=[]。
主机：本例 csv-2 在 H0=0、H1=1；连续分仍另存 metadata，不由执行 Agent 自评。

Diagnosis / 步骤 5
user：csv-2 原题、失败判分、错误/验证清单、当前 H0 声明与证据入口。
assistant → read_file：失败脚本和 execution_history。
tool：float 转换及对应 ValueError 证据。
assistant：diagnoses 中 root_cause=未先处理空字段；
  target_ref=member_harness.validation_harness.skill；
  decision_contract.required_action=按任务规则规范化金额再求和；
  scope_boundary=[保留合法负数]，附真实步骤引用。
主机：issues.yaml → 固定 hypothesis → Planner。

Planner / 步骤 6
user：role、issue、固定 hypothesis、当前包、允许 action definitions。
assistant → read_file：相关 source 证据与现有包结构。
tool：H0 未提供相应可复用流程。
assistant：plan.actions 含 role/action_group=skill/operation=add/target_path；
  declared_write_paths 限 Skill 及所需注册文件，constraints 绑定合同。
主机：校验计划后复制能力包 → Executor。

Skill Executor / 步骤 7
system：action_execution 指令。
user：单个 action、固定合同、声明写路径、相关现有文件内容。
tools：无。
assistant：{"status":"succeeded","file_writes":[
  {"path":"skills/robust-csv/SKILL.md","content":"完整合法 Skill 内容"}
],"errors":[]}。
主机：校验并写 action 副本、同步注册、合并成功 changed_files、保存 H1 快照。

任务执行 Agent / 步骤 8，H1 的 csv-2
user：同一原题。
assistant → skill_tool：skill_name=robust-csv，relative_file_path=SKILL.md。
tool：Skill 实际内容。
assistant → write_file/bash：规范化空字段后执行汇总，产物 total=7/valid_rows=2。
交接：实际文件、Skill 调用与任务轨迹 → Judge / local gate。

behavior_check / 步骤 9
system：比较冻结行为合同与两侧实际证据，不改任务评分。
user：checks + source/candidate 文件与原有证据引用。
tools：无。
assistant：source_check=no、candidate_check=yes、behavior_changed=yes，附逐字 quote。
主机：核对引用，反馈 verified，局部 gate→provisional。

第二 epoch / 步骤 12、13
Diagnosis user：当前 H1 的 csv-3 轨迹、负数过滤错误、前一轮候选失败反馈。
Diagnosis output：把“合法负数被漏计”绑定为待修复行为，目标 csv-3。
Planner output：修改已有 Skill 的适用触发/处理步骤，保留原有空值合同。
Executor output：对应完整 file_writes → 主机写 H1 的副本，得到 H2。
tester/Judge/behavior_check：使用原题验证 total=2、rows=2 与真实负数处理。
```

### 3.3 最终结果与下一轮选择

本例留下三个不同层次的对象：case 的 result.json 等业务交付；可复用的 H1/H2 Harness 包快照；证明候选如何生成、评测、保留的审计记录。模型权重、评分参考和底层 RSI 编排器未改变。

状态流转为：baseline H0=1/3→epoch 1 验收 H1=2/3→epoch 2 验收 H2=1。下一 epoch 若仍有预算会从 best H2 开始；新建另一个实验则从已安装 active H2 或显式选择开始。没有安装时，上次 best 不会自动成为新实验默认起点。

若某候选局部修好 csv-3，却在全量回放中让原已通过的 csv-2 失败，则以 protected_case_regressed 等原因拒绝晋升，继续沿用旧 best；即使总体平均分上升也要检查旧通过集合。保存依据是 gate、checkpoint 的 promotion_applied/reason、best refs 与真实 selected eval，不能只看模型自述或某一次局部高分。

所有教学分数只展示选择规则。本次验证没有运行任务 Agent 或 Judge；真实提升需要运行对应评测，未见任务的泛化也需独立数据验证。
