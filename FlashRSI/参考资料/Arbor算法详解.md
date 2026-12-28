# FlashRSI 的 Arbor 算法详解

源码依据为 FlashRSI commit `42d2a30d36e307ed8dee9ebedefeb22b0f651362`。Arbor 把研究方向和实验组织成假设树，每次从当前采纳的 harness Snapshot 实现一个叶节点。确定性程序根据 train 和 dev 的实测结果移动 trunk，Worker 用实验轨迹提炼经验，供之后的树搜索使用。 [算法源码](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py) · [官方算法说明](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/docs/arbor.zh-CN.md)

## 初始化与两条关系链

Runner 加载 Benchmark、Target、Worker 和算法配置。Arbor 要求 train、dev 非空，三个 split 的任务 ID 全局唯一。Worker 必须是与 Target 分开的 `agent` 实例。`evolve_scope = {"*"}` 将 Target 声明的组件设为可编辑，具体文件由其 `components.yaml` 决定。例如 MiniAgent 将 `prompts/**` 归为 `prompt`，将 `runtime/**`、`middleware/**` 和 `sub_agents/**` 归为 `code`。专用 quickstart 以 MiniAgent 为 Target、Claude Code 为 Worker，使用固定数据版本的 HotpotQA context 模式。两个模型的连接参数分别配置。 [Runner](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/runner.py) · [公共算法初始化](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/algorithm.py) · [MiniAgent 组件](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/agents/miniagent/components.yaml) · [Arbor quickstart](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/examples/quickstarts/arbor.yaml)

`evolve()` 先在完整 train、dev 上评估 seed。任一轨迹状态有别于 `finished`，基线检查抛出异常。成功后，`ROOT` 保存 seed 的 `snapshot_id`、`train_score`、`dev_score`。当前 trunk 另由 `current`、train 的完整 `Results` 和 `dev_score` 三个变量维护。后续采纳替换这三个变量，ROOT 的基线分数继续作为初始参照。 [算法源码的 `evolve`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py)

| 字段 | 描述 |
|---|---|
| `id`、`parent_id`、`depth`、`hypothesis` | 假设树的位置和内容。研究方向可以从未采纳的实验证据继续派生。 |
| `base_snapshot_id` | 从 `pending` 派发时记录的实际代码基线，即那一刻的 trunk。 |
| `snapshot_id` | `ROOT` 的初始版本，或实验提交产生的候选版本。Snapshot 自身的 `parent_id` 记录资源版本继承。 |
| `status`、`result`、`insight` | 节点状态、实现反馈和失败说明、反思或综合文字。 |
| `train_score`、`dev_score` | 已测主指标均分。未测阶段为 `null`，成功测得的零分为 `0`。 |

例如 `1.2` 的假设父节点可以是方向 `1`，但它的 `base_snapshot_id` 可以指向刚由同层节点 `1.1` 产生并采纳的版本。 [节点定义与派发](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py) · [Snapshot 的 `commit`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/snapshot.py)

## 四种 Worker 会话

`COORDINATE`、`EXECUTE`、`REFLECT`、`SYNTHESIZE` 是填入数据后交给同一个 Worker 的四种 user 模板。每次 `ask(prompt)` 或 `edit(directory, prompt)` 单独调用适配器，任务上下文通过树和证据重新传入。Target 按所选 Snapshot 执行 benchmark 题目。Benchmark 的 `grade` 负责评分，具体 benchmark 可有自己的评分实现。动作校验、评估调度、版本采纳和记录由程序执行。 [四份 user 模板全文](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/_prompts.py) · [Agent 的 `ask`、`edit` 与 `rollout`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/agent.py) · [评分接口](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/benchmark.py)

以 quickstart 的 Claude Code Worker 为例，基础 system 使用 SDK 的 `claude_code` preset，FlashRSI 仓库未附该 preset 的完整运行时正文。适配器读取 Worker 自己 Snapshot 中可选的 `CLAUDE.md`，再拼接通用 Worker 指令及 `ask` 或 `edit` 专用段，整体放入 preset 的 `append`。user 模板经 `ClaudeSDKClient.query(prompt)` 单独提交。每次新建 SDK client，`ask` 使用临时 `work` 目录，`edit` 的 cwd 是 Target checkout，两个操作都从 Worker 自己的版本加载插件和工具配置。 [Claude Code 适配器的 `_run`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/agents/claude_code/__init__.py) · [通用追加 system 指令全文](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/_worker_prompt.py)

| 会话 | 调用与实际输入 | 输出和消费 |
|---|---|---|
| Coordinator | `_coordinate()` 调用 `ask`，填入 `tree`、`trunk`、`evidence`、`max_depth` 和 `feedback`。`trunk` 含当前版本 ID、train/dev 均分、排序后的文件名及组件规则。`evidence` 是当前 trunk 的 train 轨迹。`feedback` 是这次派发或停止决策中累计的解析与动作错误。 | 返回一个 JSON 动作。程序解析、校验和执行，`run` 返回一个节点，`stop` 结束搜索。 |
| Executor | `_execute()` 调用 `edit`，工作目录是当前 trunk 的临时 checkout。模板填入当前 `experiment`（含 `running` 状态和代码基线）、完整树的序列化 `tree` 和 Target 组件 `rules`。 | 返回实现与本地验证摘要，保存到节点 `result`。候选 Snapshot 由 checkout 文件变化和 commit 校验产生。 |
| 实验反思 | 给定本次实验处理结果后，`evolve()` 调用 `ask`，输入 `experiment` 和本次候选的 train `evidence`。编辑拒绝或无改动时，轨迹列表为空，原因在 `result`。已测 dev 均分可见，原始 dev 轨迹未传入。 | 自由文本经 `strip()` 写入实验节点的 `insight`，供祖先综合使用。 |
| 祖先综合 | `_backpropagate()` 沿 `parent_id` 从直接父节点依次走到 ROOT。每次调用 `ask`，传入当前祖先的 `hypothesis` 和该祖先 `insight` 非空的所有直接子节点 `children`，含节点状态和可用分数。 | 自由文本经 `strip()` 覆盖这一个祖先的 `insight`，供下一层综合及后续规划使用。 |

通用 Worker system 指令要求据证据判断、保护实验连接和数据，把评测和版本选择交给框架。`ask` 要求只返回当前请求的分析或文本，`edit` 要求在指定目录做聚焦修改。quickstart 为 Claude Code 配置 `Read`、`Glob`、`Grep`、`Write`、`Edit`、`Bash`，其原生工具由 SDK 和适配器提供。Arbor 在 `ask` 时省略 Target checkout 参数，复用同一个 Worker 配置。是否能使用原生工具由适配器和 SDK 的权限配置决定，角色模板中的读写、执行和数据限制是指令。 [quickstart 配置](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/examples/quickstarts/arbor.yaml) · [系统指令](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/_worker_prompt.py) · [Claude Code 工具配置入口](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/agents/claude_code/__init__.py)

提示证据由 `_evidence` 逐块序列化为 JSON 并按字符截断，默认每块保留前 `30,000` 字符，截断处追加 `…`。训练轨迹行含题目、参考答案字段、执行状态、输出、消息、指标、错误和用量，公开给 Worker 前递归移除 `RunConfig` 消息。搜索提示的测量来源限定为 train 轨迹及留存的 train/dev 均分。加载时读取 test ID 用于重叠校验，测试题目、分数和轨迹无模板输入。 [证据构造与评分](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/algorithm.py) · [轨迹序列化](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/_records.py) · [Arbor 的证据调用](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py)

## Coordinator 动作与状态变化

| 动作 | 必要字段 | 程序条件与效果 |
|---|---|---|
| `expand` | `node_id`、`hypotheses` | 父节点必须存在、深度小于 `max_depth`，状态属于 `root`、`direction`、`done`、`merged`。接收 1–3 个非空字符串。ROOT 深度为 0，子节点为 `direction`，ID 按 `1`、`2` 递增。更深的子节点为 `pending`，如 `1.1`。 |
| `run` | `node_id` | 必须是深度至少为 2、无直接子节点的 `pending` 节点。派发后设为 `running`。 |
| `prune` | `node_id`，可选 `reason` | 标记非 ROOT 节点及其后代为 `pruned`，所剪节点的 `result` 写入原因。版本、分数与经验字段仍在，当前 trunk 继续有效。 |
| `stop` | 可选 `reason` | 记录停止原因，结束搜索并提交当前 trunk 给最终选择。 |

user 模板要求将一个动作包在 `<ARBOR>…</ARBOR>` 中。`_replies.tagged` 取最后一个闭合标签中的值，缺少闭合标签时以整段回复解析，因此纯 JSON 对象也能通过。动作错误会反馈给下一次规划。一次派发或停止决策最多允许 12 次规划请求，非法动作、扩展、剪枝均占这个额度。耗尽后报错。只有成功派发才占 `max_cycles`，所以空编辑也消耗一次实验预算。`needs_retry` 由当前实现保留为失败记录，既不能用 `run` 再派发，也不能用 `expand` 派生子节点。Coordinator 可以在其他符合条件的节点下提出新假设。 [规划判定的 `_coordinate`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py) · [标签解析](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/_replies.py)

## 文件提交、完整评估与选版

1. Executor 返回后，`_execute()` 清理已识别的运行时产物，再调用公共 `_commit()`。Snapshot 用继承的组件规则重新分类并检查变更，拒绝无法归类、归类歧义、不可写组件中的改动及符号链接等非普通文件。`components.yaml` 属于适配器元数据。公共 `_commit()` 扫描发生变化的文件，拒绝含已知运行时凭据文本的条目。`ValueError` 或无文件变化都记为 `needs_retry`，跳过候选评分。有效改动直接进入 train，提交阶段只做资源规则和内容检查。 [Arbor `_execute`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py) · [Snapshot 的清理、分类和提交](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/snapshot.py) · [公共 `_commit`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/algorithm.py)
2. 公共 `_evaluate` 固定候选 Snapshot 跑指定 split，调用 Benchmark `grade`，核对输出对应的任务和顺序。`Results.score` 对主指标取算术平均。Arbor 按分越高越好判断，`merge_threshold` 是与当前 trunk 相比的 train 绝对分差门槛，默认为 `0.0`。 [公共 `_evaluate`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/algorithm.py) · [主指标聚合](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/trajectory.py)
3. 完整 train 中有未完成轨迹则记 `needs_retry`。train 全部完成但分差小于门槛则记 `done`，跳过 dev。达到门槛时评估完整 dev。dev 有未完成轨迹也记 `needs_retry`。dev 全部完成且严格优于当前 trunk，才记 `merged` 并同步替换 `current`、train `Results` 和已保存 dev 分数。dev 同分或退步为 `done`。默认门槛下 train 同分能进入 dev，dev 同分保留原 trunk。两处直接比较原始数值。已有 trunk 的参照分来自其先前测量。 [Arbor `evolve` 的 train/dev 分支](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py)
4. 按正常返回路径，无论候选采纳、拒绝或没有形成版本，先反思本次尝试，再由深度 `d` 的实验逐层综合 `d` 个祖先。非空经验的直接子节点都可进入综合，包括被拒绝或剪枝的节点。程序更新文本 `insight`，Coordinator 后续据此规划。模板要求反思和综合少于 200 词，代码仅调用 `strip()`。Worker 调用中断或评分抛异常则向外传播，退出本轮搜索。 [反思及 `_backpropagate`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py) · [反思与综合模板](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/_prompts.py)
5. 用完预算或收到 `stop` 时，算法直接 `_promote(seed, current, score=dev_score, tree=...)`。若选中版本不同于 seed，才调用 `target.update` 切换默认 Snapshot。Runner 在 `evolve()` 返回以后对选中版本执行 test 并记录分数。test 结果不返回 Arbor 做选择。 [公共 `_promote`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/algorithm.py) · [Runner 的 `_run`](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/runner.py)

默认预算为 `max_cycles=10`、`max_depth=3`。若 train、dev、test 分别有 `N`、`M`、`K` 道题，允许派发 `C` 次，按任务计的 Target 执行上限为 `(C + 1) × (N + M) + K`。每次完成派发最多 12 次规划请求，随后有 1 次编辑、1 次反思和 `d` 次祖先综合。一次请求可产生多次底层模型和工具调用。 [算法参数与成本](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/docs/arbor.zh-CN.md)

启用 Runner 记录时，`trajectories/*-arbor-plan.json` 保存扩展、剪枝决定和树，`*-arbor-plan-rejected.json` 保存非法动作错误，`*-arbor-stop.json` 保存提前停止。`*-arbor-tree.json` 在每个实验反思及综合结束后记录从零起算的 `cycle`、`trunk_id` 和 `nodes`。最终 `*-decision.json` 的 `kind` 为 `promote`，含 seed 与选中 Snapshot ID、保存的 dev 分及最终假设树。资源快照在 `snapshots/<snapshot_id>.json`，Worker 提示和轨迹在 `trajectories/*-worker.json`。 [Arbor 记录调用](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py) · [公共记录路径与字段](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/core/algorithm.py)

## 与独立 Arbor 项目的对应

上游依据为 `RUC-NLPIR/Arbor` commit `7cdaf1fa6d779b3d5e340052357bf3fe55dfed93`。FlashRSI 移植假设树、从当前 trunk 开始实验和自底向上归纳经验。 [上游固定提交](https://github.com/RUC-NLPIR/Arbor/tree/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93) · [移植说明](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/docs/arbor.zh-CN.md)

| 比较项 | 独立 Arbor | FlashRSI 移植 |
|---|---|---|
| 调度与执行 | Coordinator 为持久 ReAct 会话，可调用树、Executor、Git 等工具。Executor 在由当前 trunk 派生的 Git worktree 执行，可按配置并行派发或续跑。 | 每个角色单独发起 Worker 请求，Coordinator 返回四种 JSON 动作之一。从内部 trunk checkout 串行编辑，基于 Snapshot 采纳版本。 |
| 迭代和采纳信号 | Executor 用 `B_dev` 迭代。配置 `eval_cmd_test` 时，`GitMergeBranch` 在隔离 worktree 上复核 `B_test`，据测试 trunk 参照判断并执行 Git merge。 | 框架 `train` 对应迭代信号，框架 `dev` 对应采纳信号。采纳严格要求 dev 提升。框架 `test` 留到最终选版以后。 |
| 经验流 | 从 Executor 报告解析分数和 insight，`propagate_insights` 从父节点向 ROOT 综合。 | 从 Target 轨迹计算分数，再给 Worker 单独发送实验反思，随后逐层综合。 |
| 产品集成 | 有独立 CLI、MCP、交互审批、文献检索、Dashboard 和跨运行经验。 | 使用 FlashRSI 的 Runner、Benchmark、Agent 与 Snapshot 接口，假设树作为单次搜索的算法状态和记录。 |

上游的提示词和实际 Git 复核条件应分别读。固定提交中，实际复核工具在有测试 trunk 参照时调用 `IdeaTree.is_improvement`，按指标方向作严格比较，测试增益低于 `merge_threshold` 时只写警告。`eval_cmd_test` 缺失且传入 `test_score` 时会使用该回退值并记录其来源。FlashRSI 的 `merge_threshold` 则是进入 dev 前由程序强制的 train 门槛。 [上游 Coordinator 指令](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/coordinator/prompts.py) · [上游 Executor 工具](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/coordinator/tools/executor_run.py) · [上游经验传播](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/coordinator/tools/tree_ops.py) · [上游 Git 复核](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/coordinator/tools/git_ops.py#L337) · [上游 `is_improvement`](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/coordinator/idea_tree.py#L208)

## 一次派发的教学数据

以下数值和 Worker 回复均为教学构造，未实际运行。设 `max_cycles=1`、`max_depth=2`、`merge_threshold=0.0`，train、dev、test 的任务 ID 分别为 `train-1`、`dev-1`、`test-1`。Target 是 MiniAgent，评分用简短答案 exact match。train 题问「两段材料所述的巴黎所属国家叫什么」，dev 题问「两段材料所述的东京所属国家叫什么」。令 seed `S0` 正常结束但输出完整句，train/dev 各得 `0`。

Coordinator 连续三次返回以下文本。代码先生成方向 `1`，再生成假设 `1.1`，最后派发 `1.1`。

```text
<ARBOR>{"action":"expand","node_id":"ROOT","hypotheses":["提高短答案的格式一致性"]}</ARBOR>
<ARBOR>{"action":"expand","node_id":"1","hypotheses":["将 MiniAgent 最终答案限定为题目所求的最短完整实体"]}</ARBOR>
<ARBOR>{"action":"run","node_id":"1.1"}</ARBOR>
```

Executor 从 `S0` 编辑 `prompts/system.md`，新增通用输出约束「最终答案只包含问题要求的最短完整实体名。」候选 `S1` 在 train、dev 输出「法国」「日本」，两条轨迹均为 `finished`，设各得 `1`。程序以 `1 - 0 >= 0` 放行 dev，再以 `1 > 0` 采纳。传入反思的节点包括下列字段，另附 train 轨迹。

```json
{
  "id": "1.1",
  "parent_id": "1",
  "depth": 2,
  "hypothesis": "将 MiniAgent 最终答案限定为题目所求的最短完整实体",
  "status": "merged",
  "insight": "",
  "result": "补充通用的简短实体名输出约束。",
  "base_snapshot_id": "S0",
  "snapshot_id": "S1",
  "train_score": 1.0,
  "dev_score": 1.0
}
```

反思可以返回「两道题均从完整句改为精确的实体名。现有测量支持输出约束，后续可检查双实体答案。」节点 `1` 综合 `1.1` 的 insight 后，ROOT 再综合节点 `1` 的 insight。若后续还有预算，Coordinator 会看到这两层新文字以及 `S1` 的 train 轨迹与分数。本例预算用完后提升 `S1`。Runner 以它运行 `test-1`，假设题目问「两段材料所述的北京所属国家叫什么」，输出「中国」时教学 test 分为 `1`。这次 test 仅进入最终结果。 [四个角色的真实模板](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/_prompts.py) · [真实节点与流程](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/arbor/__init__.py)

本地另用 Python 3.11 运行固定提交的 `tests/test_arbor.py`，18 项离线测试通过。测试用模拟 Worker 与目标轨迹覆盖树与代码关系、dev 同分、train 回退、非法编辑、失败轨迹、规划上限和 Runner 最终 test 次序。 [离线测试](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/tests/test_arbor.py)
