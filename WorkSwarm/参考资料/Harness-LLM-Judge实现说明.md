# Harness 的 LLM-as-Judge 实现说明

> 基于 WorkSwarm `435039e8b` 固定的 agent-core `4d11bb889`。本说明为源码静态分析；未运行模型、未查阅具体实验内容，下面的错误类别是实现中的失败分支，不代表已确认某个用户实验的根因或发生频率。

## 1. 评分链路

```text
原题与 reference → 规范化评分合同
任务 Agent 完成执行 → 冻结回复、轨迹、实际产物和参考文件
                    ↓
证据可完整内联且不超过 64 KiB → 无工具模型评分
否则 → evaluator_agent 用只读工具取证，默认最多 20 轮
                    ↓ 读到迭代上限仍无 verdict
       closeout：完整冻结证据重新内联，无工具重新评分
                    ↓
解析一个 JSON verdict → 必要时只修 JSON 序列化
                    ↓
严格校验每项 ID、数值、reason/evidence → 程序计算加权分与罚分
                    ↓
连续分与默认 0.8 比较 → case 对外记 0/1；连续分保留在 metadata
```

入口：[LlmAsJudgeJudger](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/llm_as_judge.py)。任务执行本身 execution_status 非 passed 时直接走执行失败结果，不再调用模型评分。

## 2. 评分合同来自哪里

[scoring_contract](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/scoring.py)先调用 [normalize_grading_case](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/data_loader/grading_contract.py)，接受：

- `reference.required_behaviors`：string 或 `{id,description,weight}` 列表，默认 weight=1；正权重才有效。
- `reference.rubric`：非空字符串列表，转成 `rubric_001` 等，默认等权。
- 参考答案：默认 answer_role=criterion，增加一个 `reference_answer` 要求；answer_role=reference 时只供参考，不增加评分项。
- `reference.forbidden_behaviors`：带 id/description/penalty 的负面要求，默认 penalty=0.3。
- `judge_rubrics`、`reference_solution` 等显式别名：由 grading_contract 转换。带百分比规则时，正向权重必须合计 100%；不清楚的百分比格式、别名冲突会直接拒绝，不从题意猜评分规则。

评分要求必须非空、ID 唯一。Judge 不自行决定权重，也不根据题目名称添加新标准。模型 prompt 中明确要求不要归因或提 Harness 改进建议；归因另由 diagnosis_agent 完成。

## 3. Judge 看到的输入

[prepare_judge_workspace](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/judge_evidence.py)创建唯一 `judge/evaluation_<uuid>/evidence/`，复制稳定证据，排除 live workspace、模型配置与过去评分。入口 request.json 包含：

```text
task / response
reference_answer / reference_answer_role
rubric_instructions / penalty_mode
behaviors / forbidden_behaviors
evidence_files / evidence_note / judge_protocol
```

evidence_files 可以包括任务实际产物、execution_trace.json、资产、参考文件。长 response 以有序、无损文本分页保存，不用“总结”替换任务答案。模型只能通过冻结证据判断交付，不能修复任务或修改评分输入。

**execution_trace.json 不是逐次模型请求的完整记录。**它是 case_dir/judge/normalized_trace.json 在评分前的复制件。CaseRunner 从角色 trajectory JSONL 和 case 事件生成该规范化材料，按因果时间线展开并裁剪：

- 累积请求中的 system/user 消息去重，仅保留一份；assistant 响应和工具观察另行展开，不保留每次请求的完整 messages 数组边界。
- 普通消息 content（包括拼入的 reasoning_content）截为 1200 字符摘录；工具输入、输出、错误也各取 1200 字符摘录。原模型响应携带的 tool_calls 字段有独立保留路径，不能推断所有字段都使用同一裁剪规则。
- 每条角色规范化轨迹最多 256 条消息，超出时保留开头 128 条与末尾 128 条，中段丢失。
- 角色轨迹源 JSONL 超过 2,000,000 bytes 时，不再完整解析，只读取末尾最多 64,000 bytes，并生成最多约 2400 字符的 tail 摘录。
- case 级的命令、工作区变化、产物采集、最终回复等事件另生成摘要 trace；未取得可解析角色步骤时也可能只留下“轨迹文件存在但不可解析”的说明。

因此“一次 Judge 调用内联完整 execution_trace 文件”只保证传入该规范化文件的全部内容，不能恢复归一化前已经省略的上下文。它也不是 HTTP 原始请求/响应日志，不应拿来保证每次完整 system、工具 schema、请求参数和网络响应均已保存。依据：[CaseRunner 的轨迹转换](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_runner.py#L827)。

## 4. 模型与工具

[judge_runtime.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/judge_runtime.py)优先读取 judge_model_config_ref，否则读 evaluator.model_config_ref。WorkSwarm 默认材料配置把 judge 指向 analysis，也就是用户选定的 optimizer 模型；temperature=0。

第一条路径调用 [inline_evidence](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/direct_evidence.py)：完整序列化证据不超过 65536 bytes 时，system 使用评分 policy，user 为完整证据，tools=None。

第二条路径创建 evaluator_agent，system 为 [judge_prompt.md](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/judger/judge_prompt.md)，user 给真实 request.json 路径、全部 behavior/forbidden IDs 和最终输出要求。只注册 read_file/list_files/glob/grep/read_evidence，不注册写入、shell 或子 Agent 工具。read_evidence 支持 JSON Pointer、数组页和字节页；普通工具大结果被压为预览并提示重读。

两种路径的上下文拼接具体为：

| 项目 | 一次无工具调用 | Agent 取证 |
|---|---|---|
| system | `All grading evidence is supplied inline...` + judge_prompt.md 中 Evaluation policy 之后的评分规则及 JSON schema，去掉前面的读文件导航段 | 完整 judge_prompt.md 经 DeepAgent builder 组装：先读 request.json、查相关证据、按 rubric 评分、按 schema 返回 |
| 初始 user | 序列化 request.json，并把 evidence_files 从路径数组替换为 `{相对路径:完整文本}` 字典；图像作为带文件名标签的 image_url 内容块 | Evidence workspace 的绝对路径、request.json 的绝对路径、behavior_ids/forbidden_ids 和最终输出合同；原题/回复/参考正文需读 request.json 后取得 |
| 后续上下文 | 无工具轮次；若传输重试则仍使用冻结输入 | assistant tool_calls 与 tool 返回内容继续加入本 case 会话；模型逐步读取实际任务、答案、rubric、产物与轨迹 |
| 长内容 | 超过 64 KiB 则切读证据路径，不为了直接调用而裁剪成摘要 | read_evidence 按字段、数组或字节分页；工具返回上限 12000 bytes（含序列化封装），大普通结果给 preview 与重读提示 |

text-only 一次调用形如 `messages=[SystemMessage(policy),UserMessage(json.dumps(request_with_inline_files))],tools=None`。有图像时 user.content 为 `[{type:text,text:JSON}, {type:text,text:文件名}, {type:image_url,image_url:{url:data:...}}, ...]`。无法解释的辅助文件记入 unavailable_evidence_files，不假装其内容已内联。

Agent 路径的典型消息顺序是 user 给入口→assistant 调 read_file(request.json)→tool 返回评分合同与清单→assistant 读取必要 artifacts/执行轨迹页→tool 返回证据→assistant 给 verdict。它不是把前一个任务 Agent 的完整原生对话会话继续交给 Judge；execution_trace.json 是已采集的规范化轨迹材料，且是否存在取决于任务输出。

默认 judge_agent_max_iterations=20、judge_timeout_sec=900、judge_max_retries=2、judge_success_score=0.8。20 指 Agent 内层模型轮次；900 秒约束一次完整 judge attempt；retries=2 指初次失败后再试两次。

读取迭代限额耗尽时，closeout 丢弃先前会话，重新把同一冻结证据完整内联，tools=None。当前实际调用 `inline_evidence(max_bytes=None,required=True,include_images=True)`；虽然模块还定义 MAX_CLOSEOUT_BYTES 常量，不能据该常量断言这条调用有 256 KiB 上限。

图片证据需要模型配置或探测缓存明确确认支持 vision，才允许直接多模态评分。未确认时抛 EvaluationInfrastructureError，不自动丢图后打分。大型完整证据可能超过提供商上下文；当前 guard 只限制工具返回内容，没有据字节数拒绝所有超大模型请求。

## 5. 模型输出与可信计分

正常 verdict：

```json
{
  "status": "completed",
  "overall_reason": "总体判断",
  "behaviors": [
    {"id": "rubric_001", "score": 1.0, "reason": "满足该项", "evidence": "实际回复或相对文件路径及观察"},
    {"id": "rubric_002", "score": 0.5, "reason": "仅部分满足", "evidence": "对应材料"}
  ],
  "forbidden_hits": []
}
```

独立验收所需能力或必要证据不可用时允许 `{"status":"unavailable","reason":"具体限制"}`；任务没交付文件或交付错误时应给有效低分，不能用 unavailable 代替任务失败。

主机严格要求：每个 supplied ID 恰好一次，无额外项；score 必须是有限数值且在 [0,1]，不接受数字字符串或 bool；reason/evidence/overall_reason 非空；triggered 必须是 bool。当前评分层对 evidence 主要做非空字段校验，不执行与 behavior_check 相同的逐字引文匹配，不能把结构校验描述为机器证明引用真实。

计算公式：

```text
base = Σ(score_i × weight_i) / Σ(weight_i)
ceiling（默认）：final = min(base, 1 - max(已触发 penalty))
subtract：final = max(0, base - Σ(已触发 penalty))
passed = final >= judge_success_score
JudgeResult.score = float(passed)
```

例如两项权重 3:1、模型分别给 1 和 0.5，则 base=0.875；无禁忌命中时通过，公开 case score=1。若命中 penalty=0.3，默认 ceiling 后为 0.7，case score=0。节点平均成绩因此是 case 通过率，不是 raw judge 连续分的平均。

连续 final 保存在 assessment.json 的 overall_score，以及 result/trace metadata.parsed、optimization_signals.continuous_score；每项结果另保存 requirement_results。默认单项 requirement 的 passed 要 score==1，这与 case 总分达到 0.8 即通过是两个层级。

## 6. 恢复与错误边界

| 阶段 | 实现会拒绝的情况 | 恢复范围 |
|---|---|---|
| 输入合同 | 没有 reference 要求、重复 ID、非法权重、百分比不合计 100%、别名冲突 | 输入错误，不靠模型重试修复 |
| 证据冻结 | reference.files 无 case_path、文件路径越界、快照中的逃逸符号链接等 | 报评测基础设施错误；不伪造缺失证据 |
| 模型调用 | timeout、408/429/5xx、连接中断、空回复等 | transient retry 默认最多 3 次调用；无效 key/quota 等错误不自动重试 |
| 读取预算 | 20 轮还未形成 verdict | 新会话无工具 closeout，读取完整冻结证据 |
| JSON 解析 | 不完整 JSON、重复 key、多个互相竞争 verdict、NaN/Infinity 等 | 一次纯序列化修复；不能添加评分或凭空补证据 |
| 内容契约 | JSON 合法但漏/多/重复 ID；score="0.8"；缺 reason/evidence；triggered="false" | score_judge_output 抛错；这里没有通用的“把字段错误发回模型重打分”循环 |
| 判分能力 | 必要图片没有确认 vision、必要文件无法解释、模型明确 unavailable | 无有效分数，抛 EvaluationInfrastructureError |
| closeout 请求 | 全量证据过大或模型仍超时 | closeout 有模型瞬态重试；仍失败则不出分 |

两个容易误解的点：

1. **有 retry 不表示所有错误都会修复。**传输重试包住模型调用；格式修复主要处理解析失败。JSON 已合法但内容 schema 不合格会直接失败；judge 返回 unavailable 也不会仅因该状态自动再评一轮。
2. **Judge 错误可能中断整批评测。**CaseRunner 写 evaluation_error.json，score=null，然后重新抛异常。TeamEvaluator 仅对可识别瞬态传输错误做 case 级重试；其他 EvaluationInfrastructureError 向上冒泡，并取消本批未完成并发任务。不能把这种错误解释成一个正常的 0 分 case。

case 级重试会重调 runner.execute，可能重新执行任务 Agent，而 judge 内部重试保持同一冻结证据；两层重试的成本与语义不同。

依据：[model_call.py](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/model_call.py)、[CaseRunner](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/case_runner.py)、[TeamEvaluator](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/openjiuwen/rsi/harness_rsi/evaluator/team_evaluator.py)。现有相关测试包括 [attempt timeout](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/tests/unit_tests/rsi/test_judge_attempt_timeout.py)、[closeout](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/tests/unit_tests/rsi/test_judge_closeout.py)、[recovery chain](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/tests/unit_tests/rsi/test_judge_recovery_chain.py)、[evaluator agent](https://github.com/openJiuwen-ai/agent-core/blob/4d11bb88977f736504e56ed041c9961bfaa9f99b/tests/unit_tests/rsi/test_evaluator_agent.py)；本次仅阅读，未执行。

## 7. 输出记录

```text
case/
├── evaluation_error.json             # 基础设施错误时，score=null
└── judge/evaluation_<uuid>/
    ├── evidence/request.json         # 此次冻结评分合同及证据
    ├── tool_events.jsonl             # Agent 读取路径的工具记录
    ├── response_1.json               # 原始回复与 recovery 标记
    ├── format_repair.json            # 发生解析修复时保存
    ├── validation_error_1.json        # 输出校验失败时保存
    ├── error.json                    # Judge 外层异常信息
    └── assessment.json               # 成功后可信聚合的连续分与逐项评分
```

这些文件随实际分支出现，不保证失败时全部存在。尤其模型调用阶段失败可能尚未写 response_1；assessment 缺失表示没有成功形成可信聚合结果，不能由任务 Agent 自述补一个分数。
