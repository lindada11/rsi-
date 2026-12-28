# 实测效果不佳的候选：失败反馈与下一轮 Query 模板

> 日期：2026-10-17。源码依据：rrsi@be50316。
> 本例假定候选已通过 Critic 和 Smoke，但完整评测后成绩下降，最终 REJECTED。
> 数据为教学构造；分数/成本由真实 aggregate() 汇总，拒绝原因由真实 judge() 产生，history/scoreboard 由真实 append_candidate/render/attribute 生成。下一轮 query 用真实 propose() 拼接，在模型调用前截取。未调用模型、未运行 benchmark。

## 1. 上一轮到底发生了什么

当前 harness H0 经常遇到长上下文。候选 B 提出：每次工具调用后都摘要历史输出，希望省 token、减轻上下文压力。审查和 Smoke 都通过，但完整 evolve 评测结果变差；本例假定没有其他候选晋级，所以下一轮仍从 H0 开始。

| 指标 | 当前正式 H0 | 候选 B |
|---|---:|---:|
| 总 trial 数 | 178 | 178 |
| 通过数 | 132 | 124 |
| 成绩 | 74.16% | 69.66% |
| 平均 Policy token 指数 | 100 | 90 |

候选少通过 8 次，成绩下降约 4.4944 个百分点，虽然 token 省了 10%，仍跌破 `132/178-0.017≈72.46%` 的成绩底线，最终不晋级。这里“效果差”是完整评测的结果，不是 Critic 主观认为方案不好。

## 2. 下一轮收到的真实格式：编辑历史

以下标题是源码原文，JSON 是上述教学测量生成的真实格式：

~~~text
=== EDIT HISTORY L_t (every measured edit: component, hypothesis, Delta S, Delta C, accepted). A rejected mechanism is negative evidence; do not redraw it unchanged. An accepted one carries the gain it produced; refine what has known credit, not what merely preceded a rise. ===

[
 {
  "t": 0,
  "variant": "B",
  "edit_id": "C1",
  "component": "context_mgmt",
  "hypothesis": "Summarize tool output after every step to reduce context consumption.",
  "targets_mode": "context_overflow",
  "delta_S": -0.044944,
  "delta_C": -0.1,
  "accepted": false,
  "outcome": "REJECTED",
  "bundle": 1,
  "detail": "below noise-adjusted floor: S' 0.6966 < S* 0.7416 - delta 0.0170"
 }
]
~~~

中文导读：上轮 B 的 C1 修改 context_mgmt，方案是“每一步都摘要工具输出”；原本想解决 context_overflow，但实际成绩下降约 4.4944 个百分点，Policy token 减少 10%，仍因低于分数底线被拒。detail 是选择程序实际给出的数值拒绝原因，不是自动生成的根因解释。

标题中的 “A rejected mechanism is negative evidence; do not redraw it unchanged.” 意思是：被拒机制是负面证据，不要原样再提出。

## 3. 下一轮还收到哪些具体回归反馈

本例候选原来预测会改善 demo-66/67/68，但这些任务都未提高；另外四个原本成功的任务退步。真实 attribute() 生成如下记分板：

~~~text
=== ATTRIBUTION SCOREBOARD (how past edits' predictions fared; unpredicted_regressions are tasks an edit likely broke) ===

[
 {
  "t": 0,
  "variant": "B",
  "edit_id": "C1",
  "component": "context_mgmt",
  "hypothesis": "Summarize tool output after every step to reduce context consumption.",
  "n_predicted": 3,
  "predicted_hit": [],
  "hit_rate": 0.0,
  "unpredicted_regressions": [
   "demo-62",
   "demo-63",
   "demo-64",
   "demo-65"
  ]
 }
]
~~~

中文导读：预测改善 3 道题，实际命中 0 道，命中率 0；四个未预料到的退步任务是 demo-62/63/64/65。这些 ID 与 trial 结果是教学构造，并非真实 Terminal-Bench 任务。它提供了下一轮应关注的回归方向，不会自动证明“摘要丢掉了哪些信息”或孤立计算某一段代码的贡献。

## 4. 下一轮完整首次 query

下面为真实拼接的 user 第二个 text block。共同的完整 system、工具协议和第一个 user 缓存前缀见[Proposer A/B 完整输入示例](Proposer_AB%E5%AE%8C%E6%95%B4%E8%BE%93%E5%85%A5%E7%A4%BA%E4%BE%8B.md)。

中文导读：新一轮候选 A 接收上面的失败历史和回归记分板，再接收探索约束、空剪枝名单、教学分析报告、当前原始 H0 的简化源码和四项编辑预算。当前源码不是已经被拒的 B。为突出反馈，本例使用极小的教学源码和构造报告，digests/原始轨迹入口没有展开；这是提示词格式示例，不是可直接复现实验的 benchmark 运行。

~~~text
=== ROUND CONTEXT ===
=== THIS VARIANT'S BRIEF ===

You are variant A of round 1. 2 variants are drafted independently from the same incumbent this round and each is evaluated on the full evolve set; the best admissible one becomes H_2.

=== EDIT HISTORY L_t (every measured edit: component, hypothesis, Delta S, Delta C, accepted). A rejected mechanism is negative evidence; do not redraw it unchanged. An accepted one carries the gain it produced; refine what has known credit, not what merely preceded a rise. ===

[
 {
  "t": 0,
  "variant": "B",
  "edit_id": "C1",
  "component": "context_mgmt",
  "hypothesis": "Summarize tool output after every step to reduce context consumption.",
  "targets_mode": "context_overflow",
  "delta_S": -0.044944,
  "delta_C": -0.1,
  "accepted": false,
  "outcome": "REJECTED",
  "bundle": 1,
  "detail": "below noise-adjusted floor: S' 0.6966 < S* 0.7416 - delta 0.0170"
 }
]

=== ATTRIBUTION SCOREBOARD (how past edits' predictions fared; unpredicted_regressions are tasks an edit likely broke) ===

[
 {
  "t": 0,
  "variant": "B",
  "edit_id": "C1",
  "component": "context_mgmt",
  "hypothesis": "Summarize tool output after every step to reduce context consumption.",
  "n_predicted": 3,
  "predicted_hit": [],
  "hit_rate": 0.0,
  "unpredicted_regressions": [
   "demo-62",
   "demo-63",
   "demo-64",
   "demo-65"
  ]
 }
]

=== EXPLORATION DIRECTIVES E_t ===

Components not yet exercised in this run: ['prompt', 'control_flow', 'config', 'output_plumbing', 'client_tool', 'skill', 'memory', 'subagent']. Not mandatory this round (sigma_t = 0), but evidence about them is still missing.

=== COMPONENTS TO PRUNE B_t (exercised, no strictly improving edit in the recent window; remove the accepted machinery listed, it has stopped earning its place) ===

(none)

=== THREE-LENS ANALYSIS REPORT F_t (failure modes ranked; capability gaps often need tool/plumbing fixes; success_habits are behaviors your change MUST NOT break) ===

{
 "failure_modes": [
  {
   "mode": "context_overflow",
   "n_tasks": 3,
   "affected_tasks": [
    "demo-66",
    "demo-67",
    "demo-68"
   ],
   "description": "Long histories leave less usable context for later task decisions.",
   "needed_instead": "Control context growth while preserving diagnostic information.",
   "representative_evidence": []
  }
 ],
 "capability_gaps": [],
 "success_habits": [
  {
   "habit": "preserve_failure_diagnostics",
   "n_tasks": 4,
   "description": "Retain useful command diagnostics until subsequent decisions are complete.",
   "risk_if_broken": "Later decisions may lack the evidence needed to recover from errors."
  }
 ]
}

=== PER-TASK DIGESTS (evidence anchors; use read_trace for raw evidence) ===

[]

=== CURRENT HARNESS SOURCE H_t ===

===== FILE: context.py =====
def retain_tool_output(output: str) -> str:
    return output


=== THIS ROUND'S EDIT BUDGET b_t ===

You may ship AT MOST 4 independent edit(s) in this candidate (the budget anneals over the run: early rounds explore, late rounds make single attributable changes). Ship fewer if the evidence supports fewer.

=== TASK ===

Address the highest-impact failure modes / capability gaps within your edit budget. Implement via the JSON actions, then call done with the edits array. First action:

=== INTERACTION LOG ===

Reply with exactly one JSON action object.
~~~

## 5. 下一轮怎样使用这条教训

Proposer 能据此知道：原样重做“每一步都摘要”的方案已经有负面实测证据；它没有改善预测任务，还造成了回归。模型可以进一步读当前 incumbent 的轨迹与源码，重新提出不同机制，例如只在上下文接近上限时摘要，或保留错误输出等关键诊断。这些是可能的新假设，不是程序自动写出的结论或真实模型输出，仍需修改代码后重新评测。

程序记录的是方案与效果，没有自动归纳出一篇自然语言经验总结；也没有证明成绩下降的确切因果原因。下一轮使用这些信息，不代表永久禁止修改 context_mgmt，更不代表继承被拒候选的代码。

## 6. 可替换的实测失败模板

尖括号为有意保留的模板占位符，使用前替换；数值字段替换为数字，字符串按 JSON 转义。以下是 history 段模板，不是整条 query；身份、分析、证据、源码、预算和任务要求仍按源码组装。

~~~text
=== EDIT HISTORY L_t (every measured edit: component, hypothesis, Delta S, Delta C, accepted). A rejected mechanism is negative evidence; do not redraw it unchanged. An accepted one carries the gain it produced; refine what has known credit, not what merely preceded a rise. ===

[
 {
  "t": <上一轮轮次，整数>,
  "variant": "<上一轮候选 A 或 B>",
  "edit_id": "<改动编号，例如 C1>",
  "component": "<被修改的组件类别>",
  "hypothesis": "<当时为什么认为这项修改会有效>",
  "targets_mode": "<当时针对的失败模式>",
  "delta_S": <候选分数减当时正式版本分数，按 0–1 比例>,
  "delta_C": <相对 Policy token 变化，例如 -0.10 表示减少 10%>,
  "accepted": false,
  "outcome": "REJECTED",
  "bundle": <候选中独立 edit 的数量，整数>,
  "detail": "<Selection 给出的实际拒绝原因>"
 }
]
~~~

中文导读：谁改了什么、想解决什么、实测涨跌分和成本变化、为何被拒。delta_S 与当时 incumbent 比较，成绩底线则参考历史最好正式版本；这两个参考对象不要混淆。

## 7. 人工阅读时的中文提纲

这只是阅读帮助，不是项目会额外生成的中文提示词：

~~~text
上一轮方案：每次工具调用后都摘要历史输出。
原本预期：减少上下文压力和 token 消耗。
实际成绩：通过数由 132/178 降到 124/178。
实际成本：由 100 降到 90，减少 10%。
拒绝原因：成绩跌破历史最好正式成绩减 0.017 的底线。
实际回归：预测改善的题没有变好，另有四道原本成功的题退步。
下轮用途：把这些实测反馈交给 Proposer，避免原样重复，提出不同机制再测。
~~~

## 8. 代码索引与边界

失败记录在本轮结算后供下一轮 Proposer 使用，不是实时把本轮 A 的结果交给本轮 B。模型看到的是近期历史摘要，不是所有失败对话永久全文；不重复要求是提示词约束，不是硬性去重。

[trial 汇总](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/evaluate.py#L104)、[成绩底线判定](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/selection.py#L97)、[候选历史字段](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/history.py#L77)、[历史摘要](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/history.py#L166)、[预测命中与回归反馈](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/loop.py#L159)、[历史进入 query](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/propose.py#L264)、[下一轮读取历史](https://github.com/google-research/rrsi/blob/be50316e1db05914068a973f322770ef08ed7ba1/rrsi/loop.py#L280)。
