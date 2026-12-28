# RSI 框架设计

## 1. 候选版本文件系统

### 目录和版本关系

每个候选版本对应一个目录。同一次实验的版本目录全部平铺，目录名按从根版本到当前版本的顺序拼接节点 ID。下面的 `v2` 从 `v1` 派生，`v3` 则从 `v0` 开出另一条分支。

```text
archive/run-001/
├── v0/
├── v0-v1/
├── v0-v1-v2/
└── v0-v3/
```

节点 ID 在本次实验中唯一。每个目录用 `version.json` 记录实验 ID、节点 ID、父节点 ID 和 Harness 快照的位置。人可以从目录名读出继承关系，程序可以用 `v2` 查询对应目录和父代。

### 一个候选目录保存什么

```text
v0-v1-v2/
├── version.json
├── harness/                      # 可安装的 Harness 源码和配置
├── patch.diff                    # 相对父代的改动
├── cases/
│   └── case001/
│       ├── log/                 # 运行日志，按执行 ID 存放
│       │   ├── exec-001/
│       │   └── exec-002/
│       ├── trace/               # 消息和工具调用轨迹
│       │   ├── exec-001.jsonl
│       │   └── exec-002.jsonl
│       ├── results/             # 执行状态、任务输出和逐题成绩
│       │   ├── exec-001.json
│       │   └── exec-002.json
│       └── artifacts/           # Case 执行产生的文件，按执行 ID 存放
├── evaluations/                 # 评测批次与汇总成绩
└── notes/                       # 反思、经验教训和证据引用
```

- **Harness 快照**保存该版本实际用于安装的代码、提示词、Skill 和相关配置。生成候选时在工作区修改，保存后的快照只读。`patch.diff` 让人能快速看出本次改了哪些文件。
- **逐 Case 执行记录**放在同一个 Case 目录。Agent 打开 `case001/`，就能找到并列的 `log/` 和 `trace/`，以及对应的结果和产物。同一次执行在各子目录使用相同的执行 ID。重跑时分配新的执行 ID，保留前一次的记录。结果记录关联版本 ID、Case ID、执行 ID 和实际使用的模型。
- **成绩**包括每道题的判定和一批题的汇总。汇总记录引用参与评分的 Case ID 和执行 ID，可以从总分查回对应证据。运行失败、未评分和得零分分别记录。
- **反思和教训**可以记录改动动机、观察到的改善或退步，以及下一次值得试的方向。比如一条「增加一次重试解决了工具超时」的反思可以引用 `cases/case001/trace/exec-001.jsonl`。

### 如何读取轨迹

归档接口以一次实验为查询范围，只返回可供 Agent 直接访问的目录路径。传入节点 ID（例如 `archive.trace_paths("v2")`）时，返回该版本各个 Case 的 `trace/` 目录路径。省略节点 ID（例如 `archive.trace_paths()`）时，返回本次实验所有节点的轨迹目录路径。

例如 `v2` 跑过 `case001`，返回的路径指向 `archive/run-001/v0-v1-v2/cases/case001/trace/`。调用方把路径交给 Agent，由 Agent 自己选择读取哪次执行的轨迹，也可以到同一 Case 目录查看日志和成绩。

## 2. 优化参数冻结

用户在任务配置中声明允许优化的对象。框架以当前候选的父代为参照计算可写范围，候选继承父代的冻结部分。

| 配置的优化目标 | 可修改范围 | 冻结范围 |
| --- | --- | --- |
| Harness | Harness | 模型 |
| Harness 中的 Skill 集合 | Skill 集合 | 模型、启动 Harness 和其他 Harness 组件 |
| 指定 Skill | 指定的 Skill | 模型、启动 Harness、其他 Skill 和其他 Harness 组件 |

例如父代 `v1` 已使用新版启动 Harness，本轮任务配置只开放 `tool-retry` 这个 Skill。生成 `v2` 时，候选继承 `v1` 的模型和启动 Harness，允许修改的范围是 `tool-retry` 对应的目录及其文件。

1. **确定范围。** 框架把任务配置中的目标解析到实际资产。例如按 Skill ID 找到 `skills/tool-retry/`，并记下模型引用和其他冻结组件的父代版本。
2. **让 Agent 在候选工作区生成草稿。** 将父代 Harness 和允许修改的范围交给 Agent，保留工作区，方便它根据反馈继续修改。
3. **单独调用越界检查。** 用户在 Agent 生成草稿后随时可以调用检查接口，例如 `experiment.check_changes(parent_id="v1", draft=candidate_dir)`。框架比较草稿和父代的实际文件变更与配置引用，检查新增、删除、重命名和修改是否在允许范围内。检查针对当前草稿，可以反复执行。
4. **反馈并复查。** 检查返回是否通过，以及每个越界项的路径或配置字段、变更类型和原因。例如 `startup.py` 被修改，原因是当前范围只允许改 `skills/tool-retry/`。用户可以把报告交还给 Agent，请它撤回越界改动并保留 Skill 修改，再对同一个草稿发起检查。
5. **提交并执行。** 提交时框架用同一规则校验将要保存的快照。通过后生成 `v2`，试跑时使用任务配置绑定的模型，执行记录写明实际加载的版本。

## 3. 快速创建 Agent 与安装 Harness

### 从系统提示词创建 Agent

最简用法是传入系统提示词，并使用实验配置绑定的模型来创建 Agent。用户也可以在创建时加入 Skill、工具和 MCP 配置。框架将这套初始 Harness 保存为根版本 `v0`，后续候选沿用同一套创建和装载接口。

| 用户可传入的内容 | Agent 如何使用 |
| --- | --- |
| 系统提示词 | 作为执行任务时加载的系统指令 |
| Skill | 按 Skill ID 注册内容和随附文件，供 Agent 使用 |
| 工具 | 加载用户提供的工具定义与执行入口 |
| MCP 配置 | 连接指定服务并注册供 Agent 使用的工具 |

### 安装指定版本并执行

用户传入节点 ID 获取对应的 Harness 快照。Agent 加载这个版本的系统提示词、Skill、工具和 MCP 配置，检查运行所需的依赖，然后创建使用该版本的执行实例。加载失败时返回具体原因。每次运行记录实际加载的 Harness 节点 ID 和模型引用，以便结果准确归档。

下面是调用方式示意。`v2` 是只修改了 `tool-retry` 的候选，用户也可以用相同方式重新加载父代 `v1`。

```python
archive = experiment.archive
agent = experiment.create_agent(system_prompt="你负责处理工具调用失败。")

candidate = agent.with_harness(archive.load_harness("v2"))
result = candidate.run(case001)
trace_paths = archive.trace_paths("v2")
```

`with_harness(...)` 返回绑定指定版本的执行实例。这样加载 `v2` 后，仍可用同一个 Agent 接口创建绑定 `v1` 的实例，分别运行 `case001` 并查看各自的记录。
