# 事件日志 schema v0

本文规定 Agent 干活时记录什么、怎么记。它是 [项目计划](RSI-native%20Harness%20%E8%AE%A1%E5%88%92.md) P0 的第一份规格。任务内 RSI 的诊断、改完后的验证、版本比较，以及以后的模型训练，都从这份记录里取数据。

## 1. 三条原则

1. **只追加，不修改。** 每件事发生后追加一条记录，已有的记录永远不改。
2. **模型看到的，都能从记录还原。** 每次调用模型前，原样保存这次请求；同时用记录重新渲染一遍，两者必须一字不差，否则报错。这样以后诊断和训练拿到的，就是模型当时真正看到的内容。
3. **每一步都记版本。** 记下这一步用的是哪个 harness 版本、哪个优化范围、哪个模型。中途切换版本也要留记录。

## 2. 不记什么

**不做环境存档。** 工作环境就在同一台电脑或同一台服务器上，不需要另外保存。"恢复会话"就是按记录重建对话上下文，然后在当前环境里接着跑。

这样做的代价是：已经改过的文件不会自动回到当时的状态。所以有两处补充：

- 工具改了文件，就在 `tool/result` 里记下改了哪些文件及其 diff，方便诊断，必要时也能手动回退。
- 会话开始时，如果工作目录是 git 仓库，顺手记下当前 commit，几乎没有成本。

跑基准测试时，每道题的干净环境由基准自带的运行器提供，不归 harness 管。

## 3. 存储方式

每个会话一个目录：

```text
sessions/<session_id>/
├── events.jsonl      每行一条事件，按顺序追加
└── blobs/<sha256>    大内容单独存放：原样请求、长工具输出、diff
```

事件里只放 blob 的 hash，这样日志本身保持小巧，可以直接用 grep 查看。

## 4. 每条事件都有的字段

| 字段 | 含义 |
|---|---|
| `seq` | 会话内从 0 开始连续递增的序号 |
| `time` | 发生时间 |
| `type` | 事件类型，见第 5 节 |
| `turn` / `step` | 所属的轮次和步骤（有就填）。一轮从用户发话开始；一步是一次模型调用加上它要求执行的工具 |

## 5. 事件清单

### 5.1 会话与结构

| 事件 | 主要字段 | 说明 |
|---|---|---|
| `session/start` | `harness_version`、`scope`、`model`、`workdir`、`git_head?`、`parent?` | `parent` 表示这个会话是从哪个会话的第几步恢复出来的 |
| `session/end` | `reason` | 完成、放弃、出错、用户中止 |
| `turn/start` / `turn/end` | `reason` | 一轮的开始和结束 |
| `step/start` | `harness_version`、`scope`、`model`、`sampling` | **每一步都记版本** |
| `step/end` | — | |

### 5.2 模型的输入与输出

| 事件 | 主要字段 | 说明 |
|---|---|---|
| `user/message` | `source`、`content` | `source` 区分用户输入、系统注入和任务续接 |
| `context/inject` | `source`、`content` | harness 自动补充的上下文，比如项目说明、skill 内容 |
| `compaction/summary` | `replaced_range`、`summary` | 上下文压缩后由摘要代替原文，原文范围也要记下 |
| `request/raw` | `provider`、`blob`、`request_id?` | **原样请求**：发给 API 的完整 JSON 存成 blob |
| `assistant/message` | `content`、`tool_calls`、`usage`、`stop_reason`、`logprobs?`、`token_ids?` | 后两项在 API 阶段可选，返回了就记 |

### 5.3 工具

| 事件 | 主要字段 | 说明 |
|---|---|---|
| `tool/call` | `call_id`、`name`、`raw_args` | 参数原样保存，不做解析 |
| `tool/result` | `call_id`、`content`、`error?`、`duration`、`files_changed?` | `files_changed` 记录路径和 diff 的 blob |

### 5.4 版本与 RSI

| 事件 | 主要字段 | 说明 |
|---|---|---|
| `rsi/trigger` | `signals` | 触发原因：Agent 主动求助、重复报错、动作循环、预算消耗异常、用户手动触发 |
| `rsi/diagnosis` | `class`、`meta_session`、`summary` | 问题属于哪一类；Meta 自己的会话 id |
| `rsi/patch` | `diff`、`assets`、`scope_check` | 改了哪些资产，以及是否在优化范围内 |
| `rsi/verify` | `method`、`result` | 局部验证的结果 |
| `rsi/unfreeze_suggestion` | `asset`、`evidence` | 问题出在被冻结的部分时，给出解冻建议 |
| `harness/switch` | `from`、`to`、`rsi_ref` | 中途切换版本 |

Meta 也是 harness 的一个实例，在**单独的会话**里运行，有自己完整的日志。主会话只记录对它的引用，所以任务轨迹和 Meta 轨迹可以分别导出。

### 5.5 评测

| 事件 | 主要字段 | 说明 |
|---|---|---|
| `eval/score` | `target`、`scorer_version`、`value` | 评分通常在结束后才出来，事后追加。只有内核能写这类事件 |

## 6. 恢复会话与验证怎么做

**恢复：** 取出原会话第 k 步之前的记录，新建一个会话，`parent` 指向原会话的第 k 步。用指定的 harness 版本（可以和原来不同）重新渲染上下文，在当前环境里接着跑。

**任务内 RSI 改完之后，有两种验证方式：**

- **只看模型反应**：把卡住那一步之前的记录（包括当时的工具结果）原样喂给新版本，不真正执行任何工具，只看模型下一步的动作有没有变好。安全、便宜，作为默认方式。
- **接着真跑**：验证通过后切换版本，在当前环境里继续任务。文件就是当前的状态，不需要回退。

## 7. 例子：一次任务内 RSI 的记录

教学构造，未实际运行。情景：shell 工具把输出截断在 10KB，Agent 看不到末尾的报错，连续几步都在改错地方。

```jsonl
{"seq":0,"type":"session/start","harness_version":"h-3f2a","scope":"all","model":"api:model-x","workdir":"/repo","git_head":"9c1e0b7"}
{"seq":1,"type":"turn/start","turn":1}
{"seq":2,"type":"user/message","turn":1,"source":"user","content":"修复 test_parser 失败"}
{"seq":3,"type":"step/start","turn":1,"step":1,"harness_version":"h-3f2a","scope":"all","model":"api:model-x"}
{"seq":4,"type":"request/raw","turn":1,"step":1,"provider":"openai-chat","blob":"a81c..."}
{"seq":5,"type":"assistant/message","turn":1,"step":1,"tool_calls":[{"id":"c1","name":"shell"}],"usage":{"in":5120,"out":42}}
{"seq":6,"type":"tool/call","turn":1,"step":1,"call_id":"c1","name":"shell","raw_args":"{\"cmd\":\"pytest tests/test_parser.py\"}"}
{"seq":7,"type":"tool/result","turn":1,"step":1,"call_id":"c1","content":"...[输出已截断，共 38KB]"}
{"seq":30,"type":"rsi/trigger","turn":1,"step":5,"signals":["repeat_action","agent_request"]}
{"seq":31,"type":"rsi/diagnosis","turn":1,"step":5,"class":"harness_fixable","meta_session":"s-meta-01","summary":"shell 输出截断，丢失了末尾的报错栈"}
{"seq":32,"type":"rsi/patch","turn":1,"step":5,"assets":["tools.shell.truncation"],"diff":"blob:77d0...","scope_check":"ok"}
{"seq":33,"type":"rsi/verify","turn":1,"step":5,"method":"model_only","result":"新版本下第 1 步即定位到 parser.py:88"}
{"seq":34,"type":"harness/switch","turn":1,"step":5,"from":"h-3f2a","to":"h-3f2a+p1","rsi_ref":32}
{"seq":35,"type":"step/start","turn":1,"step":6,"harness_version":"h-3f2a+p1","scope":"all","model":"api:model-x"}
```

seq 8～29 是 Agent 在第 2～4 步重复尝试的记录，这里省略。

## 8. 怎么判断这份 schema 可用

用手工构造的日志写 4 个测试，全部通过后冻结 v0：

1. **还原请求**：从记录重新渲染第 k 次请求，与 `request/raw` 一字不差。
2. **导出训练样本**：导出一条 SFT 样本，以及一条带 `eval/score` 的 RL 样本。
3. **恢复并换版本**：从第 k 步恢复，换一个 harness 版本接着跑，`parent` 和 `harness/switch` 的链路完整。
4. **给 Meta 的诊断视图**：从记录生成轨迹摘要和卡住信号。

## 9. 已定事项

- **API 协议**：OpenAI 格式，先支持 Chat Completions。DeepSeek 等兼容接口走同一条路径。`request/raw` 保存的就是发往 `/chat/completions` 的完整请求体，`provider` 字段写 `openai-chat`。
- **转存阈值**：工具输出、diff 等内容超过 4KB 时存成 blob，事件里只留 hash 和前后各一小段预览。
- **会话目录**：默认放在 `~/.<项目名>/sessions/`，可以用环境变量改路径；默认永久保留，因为卡住案例库要用。
