---
title: Meta-Harness 代码级调研报告
source: github.com/stanford-iris-lab/meta-harness
paper: arXiv:2603.28052
code_version: 8123cca (2026-10-02, main)
date: 2026-10-12
author: Claude 深度调研(jiuwen 工作区)
---

# Meta-Harness 代码级调研报告

> **一句话**:Meta-Harness(Stanford IRIS,KRAFTON/MIT 合作)是一个"用 harness 优化 harness"的外循环系统 —— 用一个 **Claude Code 编码 agent 作 proposer**,通过**文件系统**访问所有历史候选 harness 的源码、分数、执行轨迹,自动提出并实现新的 harness 代码,再由外循环评测、记账、迭代。论文在三个域上验证:在线文本分类(+7.7pt vs ACE,上下文省 4×)、检索增强数学推理(5 个 held-out 模型平均 +4.7pt)、Terminal-Bench 2(Opus 4.6 上 76.4%,Haiku 4.5 上排名第一)。

---

## 1. 项目概览

| 项 | 内容 |
|---|---|
| 论文 | **Meta-Harness: End-to-End Optimization of Model Harnesses** (arXiv:2603.28052, 2026-03-30) |
| 作者 | Yoonho Lee, Roshen Nair, Qizheng Zhang (Stanford); Kangwook Lee (KRAFTON); Omar Khattab (MIT); Chelsea Finn (Stanford) |
| 主仓库 | `stanford-iris-lab/meta-harness` — 框架 + 两个参考实验(MIT 协议,Python,约 7.5k 行核心代码) |
| Artifact 仓库 | `stanford-iris-lab/meta-harness-tbench2-artifact` — 论文最终发现的 TB2 harness(单 commit,2026-03-26) |
| 项目主页 | yoonholee.com/meta-harness/ |
| 本地源码 | `src/meta-harness/`、`src/meta-harness-tbench2-artifact/` |
| 定义 | harness = 固定基座模型周围**决定存储什么、检索什么、展示什么**的代码 |

仓库三大块:

```
meta-harness/
├── ONBOARDING.md                      # 迁移到新领域的引导 prompt(对话式产出 domain_spec.md)
├── reference_examples/
│   ├── text_classification/           # 参考实验 I:记忆系统搜索(~4.3k 行)
│   └── terminal_bench_2/              # 参考实验 II:agent scaffold 演化(~3.2k 行)
└── experimental/harbor_meta_harness/  # 基于 Harbor 评测框架的实验性 pilot(后加)
```

关键背景数字(论文 §1/§3):同一 benchmark 上,harness 选择可以造成 **6× 性能差**;Meta-Harness 的一次评测最多产生 **1000 万 token** 的诊断信息,比现有文本优化器的反馈预算(100–30K token,Table 1)高约三个数量级;proposer 每轮中位数读 **82 个文件**(69–99),约 41% 读历史 harness 源码、40% 读执行轨迹 —— 这两个数字是全文论点的实证支点。

**核心主张(与现有文本优化器的区别,论文 Table 1)**:

| 方法 | 历史机制 | 反馈内容 | MTok/iter |
|---|---|---|---|
| OPRO | 滑窗 | 过往 (solution, score) 对 | 0.002 |
| TextGrad | 仅当前 | 当前产物的文本反馈 | 0.015 |
| AlphaEvolve | 滑窗 | 程序数据库 + 标量分 | 0.022 |
| GEPA | 摘要 | rollout 轨迹的反思性总结 | 0.008 |
| Feedback Descent | 摘要 | 对比 + 文本反馈 | 0.012 |
| **Meta-Harness** | **全量** | **全部日志与分数(文件系统自取)** | **10.0** |

即:别的优化器把反馈**压缩后喂给**模型,Meta-Harness 把反馈**原样存在文件系统里让 agent 自己挑着读**。消融实验(Table 3)证明这是关键:scores-only 中位 34.6/最佳 41.3,scores+summary 中位 34.9/最佳 38.7,而全量接口中位 **50.0**/最佳 **56.7** —— 中位数候选就超过两个消融组的最佳候选。

---

## 2. 形式化目标与外循环(论文 §3)

**Harness 的形式定义**:状态化程序 H 包装固定模型 M,决定每一步模型看到什么上下文;rollout 轨迹 τ ~ p_M(H,x),奖励 r(τ,x)。优化目标:

> H* = argmax_H E_{x~𝒳, τ~p_M(H,x)} r(τ,x)

多目标(如精度 vs 上下文成本)用 **Pareto 支配**评估,报告前沿而非单点。

**外循环(Algorithm 1)** 极简,论文强调这是刻意设计 —— 不硬编码任何搜索启发式,诊断和编辑决策全部下放给 proposer:

1. 用基线 harness 种子化种群 ℋ(分类域:zero-shot/few-shot/ACE/MCE;TB2 域:Terminus 2/Terminus-KIRA);
2. 每轮:proposer(P = Claude Code + Opus-4.6 + max effort)查询文件系统 𝒟 → 提出 k 个新 harness;
3. 每个 harness 过**接口校验**后评测,其 (源码, 分数, 轨迹) 作为一个目录追加进 𝒟;
4. 固定轮数后,对 Pareto 前沿做最终测试集评测。

三条铁律:
- **proposer 永远看不到测试集结果**,只看 search set 的分数与轨迹;
- 文件系统 𝒟 远大于 proposer 上下文,靠 grep/cat **选择性访问**,不整体摄入;
- 搜索空间是**任意可执行代码**(单文件 Python,分类域 ~100 行、TB2 域 100–1000 行),不预设变异算子、不设 archive、不设父代选择规则。

一个有意思的自我指涉:Meta-Harness 本身也是一个 harness(它决定 proposer 看到什么),故名 "Meta"。

---

## 3. 参考实现 I:文本分类(记忆系统搜索)

这是框架的**最完整参考实现**,把"被优化的 harness"具体化为一个 `MemorySystem` 类:在线流式接收带标签样本,更新内部记忆,对下一个输入做分类。

### 3.1 目录与数据流

```
text_classification/
├── meta_harness.py      # 外循环:Phase 0 基线 → Phase 1..N 演化 → Final 测试
├── benchmark.py         # 评测调度层:发现候选、并发跑 inner_loop、算 Pareto 前沿
├── inner_loop.py        # 内循环:单个记忆系统在单个数据集上的训练/评测
├── memory_system.py     # MemorySystem 抽象接口(被演化对象必须实现)
├── claude_wrapper.py    # Claude Code headless 调用器 + stream-json 解析 + 全量日志
├── llm.py               # litellm 封装:磁盘缓存、重试、GPT-OSS harmony 解析
├── config.yaml          # 数据集/模型/划分/并发的唯一事实源
├── agents/              # 基线 + proposer 生成的候选(演化写目标)
│   ├── no_memory.py / fewshot_memory.py / fewshot_all.py
├── .claude/skills/meta-harness/SKILL.md   # proposer 的先验知识(131 行)
├── data/                # 5 个 vendored MCE 数据集 + HF 在线 OOD 数据集
└── tests/               # 演化契约测试(held-out 隔离等)
```

一轮演化的完整数据流:

```
meta_harness.py (外循环)
  │ render_task_prompt()          ← prompt 只含"指针"(文件路径),不含内容
  ▼
claude_wrapper.run() → claude -p (headless, Opus, effort=max, 2400s 超时)
  │ proposer 按 SKILL.md:读 evolution_summary.jsonl / frontier_val.json / 轨迹日志
  │ → 写 3 个 agents/<name>.py → 写 logs/<run>/pending_eval.json
  ▼
外循环读回 pending_eval.json
  ├─ validate_candidates():子进程 import 冒烟("from ...agents.X import *")
  ├─ 逐候选 run_benchmark(["--memory", name])
  │    └─ benchmark.py asyncio 并发(concurrency=16,重试 2 次)
  │         └─ inner_loop.py 子进程:训练 → 训后评测 → val.json/log.jsonl/memory.json
  ├─ run_benchmark(["--frontier"]):算 per-dataset 最优 + 全局 Pareto 前沿
  └─ update_evolution_summary():每候选一行 JSONL 记入账本 → 下一轮 proposer 读
```

### 3.2 外循环 `meta_harness.py`(629 行)的关键机制

- **Run 隔离**:`--run-name` 把所有产物隔离到 `logs/<run>/`(meta_harness.py:376-385):`pending_eval.json`(轮内交接)、`frontier_val.json`(前沿)、`evolution_summary.jsonl`(历史账本)、`results/`(测试结果)、`finalized.json`(封印标记)。
- **三阶段**:Phase 0 评基线;Phase 1..N 每轮 propose→validate→benchmark;Final(`--test`)只评 Pareto 前沿 + 基线。
- **`finalize_run()` 的 held-out 纪律**(meta_harness.py:286-357):测试评测一次后写 `finalized.json` 置 `status=complete`,**此后该 run 名下禁止再演化**(meta_harness.py:395-402);测试未完整跑完则保持 `in_progress`,演化仍可继续。README 明说:测试数据在公开仓库里,这是**操作隔离而非访问控制**。
- **候选校验** `validate_candidates()`(meta_harness.py:192-215):子进程跑 `from text_classification.agents.<name> import *; print('OK')`,30 秒超时,import 失败直接淘汰。
- ** proposer 调用** `propose_claude()`(meta_harness.py:164-189)的一个精妙细节:
  ```python
  os.environ.pop("CLAUDECODE", None)                    # 处理"在 Claude Code 里再起 Claude Code"
  saved_key = os.environ.pop("ANTHROPIC_API_KEY", None)  # 剥掉 API key → CLI 走订阅计费
  ```
  注释写明 "avoids rate limits" —— **proposer 走订阅、solver 走 API**,两边计费池分离。
- **prompt 极简** `render_task_prompt()`(meta_harness.py:136-146):只有迭代号、数据集数、四个目录指针。源码/轨迹/分数全部由 proposer 自行 Read —— 外循环**从不做摘要**。
- **恢复与中断**:`count_iterations_from_summary()` 从账本最大迭代号恢复;SIGINT/SIGTERM 置位后完成当前步再退出。

### 3.3 被演化对象:`MemorySystem` 接口(memory_system.py)

抽象接口只有 5 个方法,这就是**搜索空间的边界**:

```python
class MemorySystem(ABC):
    def predict(self, input) -> (answer, metadata)      # 见答案前先预测(必须冷启动可用)
    def learn_from_batch(self, batch_results)            # 批后学习:input/prediction/
                                                         #   ground_truth/was_correct/metadata
    def get_state(self) -> str                           # 可序列化状态(checkpoint 用)
    def set_state(self, state)                           # 恢复状态
    def get_context_length(self) -> int                  # 实际注入的上下文长度(成本计量)
```

基础设施:`call_llm()` 用 **threading.local** 记录每次 prompt 的长度/MD5/全文(memory_system.py:70-87),供日志层统计 `prompt_len`/`context_len`(准确率之外的第二指标);`extract_json_field()` 是容错版 JSON 字段提取(直接 parse → code block → 平衡括号扫描 → 正则四级降级)。

三个基线:`NoMemory`(直接问)、`FewShotMemory`(存 50 条 Q/A,30K 字符上限,按输入 SHA256 稳定采样)、`FewShotAll`(9999 条上限)。

### 3.4 内循环 `inner_loop.py`(825 行)

- **online 模式**(默认):predict batch → 评分 → `learn_from_batch`,单遍流式;batch 内用 `ThreadPoolExecutor(max_workers=32)` 并发预测。
- **offline 模式**:ground truth 直接可见地训练 N 个 epoch,每 epoch 后在 val 上评测做**早停**(保留最佳 `get_state()` 快照,inner_loop.py:194-208),训练完再冻结评测。config.yaml 默认 `mode: offline, num_epochs: 1`。
- 全程 `JSONLLogger` 落盘:`train_batch`/`step`/`learn_batch`/`val_epoch`/`checkpoint`(按 `eval_interval` 存完整记忆状态)/`done`(含 tokens/成本) —— 这些 log.jsonl 就是 proposer 下轮要读的**执行轨迹**。
- `evaluate_memory()` 输出 `avg_context_len`(注入上下文字符数),test 阶段通过 `--load-memory` 加载训练好的记忆状态,不重复训练。

### 3.5 评测调度 `benchmark.py`(962 行)

- **自动发现**:`agents/*.py` 全部 glob 为候选(`benchmark.py:39-48`),proposer 无需注册。
- **断点续跑**:`val.json` 已存在且 `accuracy` 可解析则跳过(`_has_usable_result`);目录协议 `logs/{dataset}/{memory}/{model}[_seedN]/` 自带 (dataset, memory, model, seed) 元数据,`load_results()` 聚合多种子。
- **并发与重试**:`asyncio.Semaphore(concurrency=16)`,`max_retries=2`,每 job 独立 log 文件;任务列表 `random.shuffle` 后并发(长任务交错)。
- **双前沿**:`print_frontier()` 同时输出 per-dataset 最优(取 max accuracy,平手取更小 ctx)和全局 **Pareto 前沿**(accuracy vs context chars,`compute_pareto_frontier()` 严格支配定义,benchmark.py:274-293),写入 `frontier_val.json` 的 `_pareto` 字段 —— 外循环的 `update_evolution_summary()` 用它算每个候选的 `delta`,proposer 用它看"当前最好是谁"。
- 内置 **MCE 参考基线数字**(benchmark.py:242-271):ACE(9) 与 MCE 在三个数据集上的已发表分数,打印结果表时并排显示,方便对齐论文。
- 测试评测走 `results/` 独立目录、需要 `--load-memory`(加载搜索期存的记忆状态),与 val 完全分离。

### 3.6 proposer 侧:`claude_wrapper.py` + SKILL.md

**claude_wrapper.py(715 行)** —— 通用 Claude Code headless 封装,构造的命令揭示了 proposer 的隔离策略:

```
claude --dangerously-skip-permissions -p <prompt> --output-format stream-json --verbose
       --model opus --setting-sources ""            # 不继承本地设置
       --tools Read,Glob,Grep,Agent,Write,Edit,Bash # 工具白名单(无 WebSearch/WebFetch!)
       --disable-slash-commands --strict-mcp-config # 禁内置 skills 和 MCP
       --plugin-dir .empty_plugins                  # 空插件目录
       --append-system-prompt "<SKILL.md 全文注入>" --effort max
```

要点:
- **SKILL.md 不是以 skill 机制加载,而是全文注入 system prompt**(claude_wrapper.py:551-557,前缀 "Follow these skill instructions:"),且禁用了本地一切 skills/MCP/插件 —— proposer 是个**干净沙箱**,只带这次搜索的先验。
- `parse_stream_events()` 解析 NDJSON:统计 tokens(**单独累计 cache_creation/cache_read**)、tool_calls、回填 tool_result、`files_read`(按 Read 输出的 `N→` 前缀数行数)/`files_written`。
- `log_session()` 每会话落一个目录:`meta.json`(可扫读)/`response.md`/`events.jsonl`(原始流)/`tools/001_Read.txt`(**每个工具调用一个人类可读文件**)。这正是"wrapper must log proposer interactions"的可审计性要求。
- 超时:双线程读 stdout/stderr 进队列,主循环 0.1s 轮询 + deadline,超时 kill 置 exit 124。

**SKILL.md(文本分类版,131 行)** —— 搜索质量的最强杠杆,内容分五块:

1. **角色约束**:每轮**必须**实现 3 个新记忆系统;禁止写"前沿已最优/停止迭代";禁止委托 subagent(约束会丢失,导致参数级微调)。
2. **Anti-parameter-tuning**:最常见的失败模式是"参数变体"(调 pool 大小/检索条数/上下文预算/相似度度量,几乎必回归或平手)。好的候选必须换**机制**:新检索算法(对比对/多样性感知/图遍历)、新 prompt 架构(按混淆簇组织)、新学习策略(LLM 生成 lesson 摘要)、新记忆结构(快/慢池/层级)。给出 6 个探索轴(A 模板/B 记忆内容/C 选择算法/D 记忆容量/E 学习触发/F 学习期 LLM 用法),连续 3 轮同轴则强制换轴。
3. **Anti-overfitting**:禁止数据集特化 hint、代码/prompt/注释里**禁止出现数据集名**;通用模式(如"优先近邻错误")允许。
4. **强制工作流**:Step 0 补写缺失的 post-eval 报告(≤30 行)→ Step 1 读全部状态文件提出 3 个可证伪假设 → Step 2 **强制原型验证**(在 /tmp 写测试脚本、用真实日志样本跑 2-3 个变体)→ Step 3 复制最优基线再定向修改 + **自我批评**(是否只是参数变体?)→ Step 4 写 `pending_eval.json`(schema 固定:name/file/hypothesis/axis/base_system/components)。
5. **接口契约**:继承 `MemorySystem`、用 `extract_json_field` 提取答案、用 `call_llm`(别碰 `self._llm`)、必须冷启动可用。

### 3.7 LLM 层 `llm.py`(448 行)

- litellm 薄封装,**磁盘缓存**(`~/.cache/text-classification/litellm/`,payload 哈希命名,原子写)—— 同一 (model, prompt, kwargs) 永不重复计费,演化实验重跑成本趋近于零。
- 重试:tenacity 指数退避(2s→32s)+ 随机抖动,6 次封顶,只重试 429/timeout 类。
- **GPT-OSS harmony 解析**:gpt-oss 模型的输出走 openai_harmony 编码器抽 `final` 通道;system prompt 固定 "Reasoning: medium"。
- 细节:`MAX_PROMPT_CHARS=224_000` 超限对半截断加 `[TRUNCATED]` 标记;gpt-oss/温度默认 1.0(其他 0.0);api_base 模式(本地 vllm)并发放开到 16,云端限 4。

### 3.8 数据与评测契约

- `config.yaml` 是唯一事实源:3 个搜索数据集(USPTO 50/30/100、Symptom2Disease 200/50/212、LawBench 200/50/100)+ 默认模型 `openrouter/openai/gpt-oss-120b`(论文实验用的是本地 vllm MXFP4 部署,32K 上下文)。
- `data/` vendored 了 MCE 论文的 5 个数据集(finer/uspto/symptom_diagnosis/crime_prediction/aegis2),另有 9 个 OOD 数据集从 HF 在线加载(AGNews、GoEmotions、Banking77、FinancialPhraseBank、SciCite、TweetEval-hate、Amazon5、SciTail 等)。
- Evaluator 契约:统一 JSON 输出 `{"reasoning": ..., "final_answer": ...}`,`extract_final_answer()` 四级降级解析;各数据集有自己的比较器(F1 类任务返回 `{"was_correct", "metrics": {tp/fp/fn}}`,make_result 聚合 micro/avg F1)。
- **测试兜底** `tests/test_evolution_contracts.py`:用 mock 验证四条演化纪律 —— 默认演化路径永远不会跑 `--test`;finalize 后打印测试表且**阻止继续演化**;benchmark 的 results 目录按 run 隔离;finalize 不完整时允许继续演化。

---

## 4. 参考实现 II:Terminal-Bench 2(scaffold 演化)

(被演化对象从"记忆系统"换成"完整 agent scaffold";评测从本地 inner_loop 换成 harbor 远程沙箱。)

### 4.1 架构与数据流

外循环仍是三层 Phase,但被演化对象是 harbor `Terminus2` agent 的子类,单文件 `agents/<name>.py`,类名强制归一为 `AgentHarness`:

```
外循环 meta_harness.py
  Phase 0:评 kira-baseline / terminus2-baseline → 种入 frontier
  Phase 1..N:
    render_task_prompt()           ← 只给指针:迭代号、父 agent 路径、日志路径
    propose_claude()               ← Opus, max effort, 2400s;工具含 Agent(可用 subagent)
      proposer(SKILL.md):分析 subagent 读 frontier/summary/jobs 轨迹/agents 源码
                        → 实现 subagent 复制 baseline 改写 → import 冒烟
                        → 写 agents/<name>.py + pending_eval.json
    validate_candidate()           ← 子进程 --validate-agent:可导入、是类、是 Terminus2 子类
    smoke_test()                   ← 固定简单任务 extract-elf 上 1 trial,查 result.json/n_errors
    harbor_run()                   ← harbor run -e runloop -n 50,89 任务 × 2 trial
    parse_job_results()            ← 逐 trial 目录读 ground truth,缺失/损坏 = 0 分
    update_frontier/summary        ← per-task 拼接最优 + 账本(含 rollout_metrics 成本)
```

### 4.2 KIRA baseline(`agents/baseline_kira.py`,1185 行)

搜索起点,harbor `Terminus2` 的 **native tool-use 变体**:不用 Terminus2 的 ICL JSON/XML 解析,直接用 litellm `acompletion` 的 `tools` 参数(`drop_params=True`);`reasoning_effort` 设定时强制 temperature=1。核心组件:

- **三个原生工具**:`execute_commands(analysis, plan, commands[{keystrokes, duration}])`(强制先分析后计划)、`task_complete()`、`image_read(file_path, instruction)`(容器内 base64 读图 → 多模态消息 → 单独低推理成本调用)。
- **marker 轮询早停**:每条命令后发 `echo '__CMDEND__<seq>__'`,在 duration 窗口内每 0.5s 轮询 tmux pane,marker 出现立即结束等待 —— fast 命令不傻等;含 marker 的行从输出过滤。
- **双重完成确认**(`_pending_completion`):第一次 `task_complete` 注入三视角(TDE/QA/requester)TODO/DONE 核对清单,第二次才真退出 —— KIRA 相对 vanilla Terminus2 的已知涨分点。
- **上下文管理四件套**:Anthropic prompt caching;溢出时 `_unwind_messages_to_free_tokens`(腾 4000 token)+ 父类 `_summarize()` 子代理摘要 handoff(失败降级为"原始指令+屏幕末 1000 字符");proactive summarization 预防触发;输出截断 30KB(Terminus2 默认 10KB 的 3 倍)。
- **解析容错**:Haiku 会把 `commands` 双重编码成 JSON 字符串(代码注释原话),再 `json.loads` 一次;duration 钳到 ≤60s。

### 4.3 SKILL.md(TB2 版)的差异

与分类版同构但强调点不同:每轮 1 个候选(评测贵);**搜索空间 = 任意 Python**(8 个可 override 的关键方法列表);**One mechanism per candidate**("如果想说 'and also...' 那是第二个候选");**候选间禁止 import、必须复制**(每个候选是独立冻结快照);**禁止修改外循环自身文件**(meta_harness.py/claude_wrapper.py/现有 agent);Anti-overfitting 判据:"这条建议对一个做很多陌生任务的人类开发者也有用吗?"。

### 4.4 评测栈与成本

- `harbor==0.18.0` 管远程沙箱(Runloop/Modal,不需本地 Docker),`terminal-bench@2.0` 89 任务;`run_eval.sh` 封装:参数校验 → 30 任务 hard 白名单或 full → 双层超时(shell `timeout -k 60` + Python 层,`HARBOR_EXTERNAL_TIMEOUT=1` 防双重包裹)→ `harbor run -n 50 --n-attempts 2 --ak temperature=0.7`。
- **成本标价**(README):默认配置一次迭代约 **4–6 小时、约 $500**(Opus 4.6, 89×2, 并发 50)。分级 bring-up(smoke → hard → full)控制浪费;`--full-eval`(5 trial)做成可选项,搜索期只花 2-trial 的钱。
- `anthropic_caching.py`:对最近 3 条消息打 `cache_control: ephemeral` 形成滚动缓存前缀 —— agent loop 每轮只在尾部追加,前缀命中 cache read 后输入成本降约一个数量级;`n_cache_tokens` 在 rollout_metrics 里是一等监控指标。
- `parse_job_results()` 防高估:不信 harbor 顶层汇总快照(可能是 stale),逐 trial 读;无 result.json/无 verifier_result/损坏 JSON/errored 全记 reward=0;平均口径是 **flat** `total_passes/total_trials`(特意注释"NOT the mean of per-task rates")。

---

## 5. 论文实验结果(数字速览)

### 5.1 在线文本分类(3 数据集,Test,Table 2)

| Harness | USPTO | S2D | Law | **Avg** | Ctx↓ |
|---|---|---|---|---|---|
| Zero-Shot | 12.0 | 63.2 | 7.0 | 27.4 | 0 |
| Few-Shot (all) | 15.0 | 78.3 | 29.0 | 40.8 | 12.3K |
| MCE | 14.0 | 83.0 | 23.0 | 40.0 | 28.5K |
| ACE | 16.0 | 77.8 | 29.0 | 40.9 | 50.8K |
| **Meta-Harness** | 14.0 | **86.8** | **45.0** | **48.6** | **11.4K** |

比 ACE +7.7pt 且上下文省 4×;与 OpenEvolve/TTT-Discover 比,**4 次评测就达到它们 60 次评测的最终精度**,最终高出 10+pt(Table 4:Meta-Harness 中位 50.0/最佳 56.7 vs OpenEvolve 39.1/43.3)。**OOD 泛化**(Table 5,9 个未见数据集):平均 73.1% vs ACE 70.2%,6/9 数据集第一 —— 发现的是通用分类策略而非过拟合。

### 5.2 检索增强数学推理(Table 6)

50 万题去污检索语料(8 个开源数据集,前缀+Jaccard≥0.8 双重去污);40 轮迭代、250 题搜索集、109 个候选;用 GPT-OSS-20B 选出**单一** harness,在 200 道 IMO 级问题上跨 **5 个 held-out 模型**(GPT-5.4-nano/mini、Gemini-3.1-Flash-Lite、Gemini-3-Flash、GPT-OSS-20B)评测:对 no-retriever 平均 **+4.7pt**,超过 BM25(+3.4)、dense retrieval(+4.0)、random few-shot(−1.9),且**复用同一 BM25 检索栈**(不引入额外 encoder)。

### 5.3 Terminal-Bench 2(Table 7)

| 基座 | Harness | Pass |
|---|---|---|
| Opus 4.6 | Terminus-KIRA(手工最优开源) | 74.7% |
| Opus 4.6 | ForgeCode(榜首,无法从公开代码复现) | 81.8% |
| Opus 4.6 | **Meta-Harness** | **76.4%**(开源可复现中第一) |
| Haiku 4.5 | Terminus-KIRA | 33.7% |
| Haiku 4.5 | **Meta-Harness** | **37.6%**(全部 Haiku agent 第一) |

搜索与最终评测在同一 89 任务上(作为 discovery problem,与社区手工迭代实践一致),额外做了正则审计 + 人工检查防任务串写。

---

## 6. proposer 行为分析(论文附录 A,TB2 搜索日志)

这是全文最有说服力的部分 —— 展示了**全历史文件访问**带来的因果推理能力(TB2,10 轮,Opus 4.6):

- **轮 1–2**:两个候选都把"合理的结构性修复"(marker 泄露清洗+循环断路器;移除双重确认)与 prompt 模板改动**捆绑**,双双从 64.4% 基线大幅回归(-5.6pp/-6.7pp)。
- **轮 3**:proposer 识别出**混杂因子** —— 两次失败的共同点是 cleanup 类 prompt 改写,而非结构性修复本身,于是提出 `evo_strip_only` 只隔离两个结构性修复(63.3%,-1.1pp,损失大幅收窄,支持诊断)。
- **轮 4–6**:继续直接修 completion 状态机 bug(验证命令错误重置完成标志 → 30–60 步验证螺旋)、smart-waiting 省轮次,仍回归 —— 学到"completion 流和 prompt 是高危区"。
- **轮 7(获胜)**:转向**纯增量**改动 `evo_env_bootstrap` —— 首次 LLM 调用前用一条复合 shell 命令收集环境快照(OS/语言/包管理器//app 内容/内存)注入初始 prompt,"不碰已证明脆弱的部分",成为最佳候选。
- **轮 8**:把 env snapshot 与 marker 清洗两个正交修复组合(论据:5/7 的回归来自 prompt/confirmation 流,两者都不碰)。
- **轮 10**:跨 run 知识迁移 —— 引用另一次搜索的结论("don't cleanup service artifacts" 值 +18pp)。

**文件访问统计(Table 8)**:每轮中位 82 个文件(69–99),源码 41% / 轨迹 40% / 分数摘要 6% / 其他 13% —— 访问模式是**非马尔可夫的**,proposer 主动翻阅大部分历史而非只看最近父代。

---

## 7. 发现的 harness 剖析(论文附录 B)

### 7.1 文本分类:Pareto 前沿是一族记忆策略(Table 9)

8 个非支配变体,精度 40.1→48.6 / 上下文 5.4K→45.5K 平滑分布。两个端点:

- **Draft Verification**(低成本端,2 次短调用):检索 top-5 相似样本出草稿标签 D → 以 (query, D) 二次检索 5 个同标签"确认者"+ 5 个异标签"挑战者" → 让模型决定维持或修改。关键发现:第二次检索**条件于草稿标签**,能定向暴露针对当前猜测的反例。
- **Label-Primed Query**(高精度端,单次大调用):label primer(列出全部合法标签)+ coverage block(每个标签检索一条 query 相关样本)+ query-anchored 对比对(高度相似但标签不同的样本并排,暴露局部决策边界);TF-IDF 检索。

### 7.2 数学检索:四路由 BM25 程序

词法路由(关键词/regex)把每题分到 4 条路由之一:组合数学(BM25@20→去重到 8→难度重排→取 3)、几何(1 个固定 NuminaMath 难题参考 + 2 个原始 BM25 邻居,**不重排**)、数论(BM25@12,重排含"解法早声明技巧"加分)、代数/其他(BM25@10,自适应 K)。最终 harness 是**两条成功搜索谱系的自动合并**(一条贡献几何路由,一条贡献组合数学路由);BM25 索引用保留 LaTeX token 的数学感知分词器。

### 7.3 TB2:环境自举

在 Terminus-KIRA 之上仅加约 80 行:agent loop 开始前跑一条复合 shell 命令收集沙箱快照(cwd、/app 列表截断 20 项、Python/GCC/Node/Java/Rust/Go 版本、pip/apt、内存),注入初始 prompt;15 秒超时保护、失败静默。省掉 2–4 轮环境探索;在需要非预设领域工具的任务上(protein-assembly、path-tracing 等 7 个任务)收益最大。

---

## 8. Harbor pilot 与最终 artifact

### 8.1 Harbor pilot(`experimental/harbor_meta_harness/`):外循环的"正式化"版本

这个目录(2026-07 硬化后发布,git 历史 `44b9942 fix(repo): harden experimental harness release`)把 Meta-Harness 的外层优化循环**本身封装成一个 Harbor 任务** —— 外层 agent 在 Harbor 沙箱里编辑一个 seed harness,通过受限的 `evaluate_harness` 工具在显式 suite 上打分。它与 reference_examples 的关键差异是**从"约定 + prompt 软约束"升级为"机器强制"**:

| 维度 | reference_examples(TB2) | experimental/harbor(正式化) |
|---|---|---|
| proposer | 外部 Claude Code 子进程(Opus, max effort) | Harbor agent 内化(litellm 直调,gpt-5.4-mini) |
| 候选交接 | 文件协议 `pending_eval.json` | 候选就是容器内被编辑的 `/app/harness.py` 本身 |
| 候选校验 | import 检查 + smoke test | **AST 接口校验 + 泄漏 denylist**,花算力前拒绝 |
| 防泄漏 | 仅 prompt 层禁令 | **机器强制**:per-task forbidden_references + 通用 denylist |
| 信任边界 | 外层进程会 import 候选代码 | **候选代码从不被外层进程 import**(进程隔离) |
| 预算 | 无显式预算(~$500/迭代,全量 89 任务) | 显式 `eval_budget`(4 或 8 次),child 用弱模型 |
| 记账 | frontier_val.json + evolution_summary.jsonl | frozen `EvaluationState` 不可变追加历史,入 verifier 校验 |

**controller.py(308 行)= 短生命周期可信评测器**,信任模型写在文件头:"Candidate code is never imported by the outer agent/controller. This process only stages it and launches Harbor child processes, where Harbor imports it."(`controller.py:1-5`)。流程:`evaluate_source()` 收候选源码 → SHA256 → `validate_source()`(大小写不敏感禁词匹配 + `ast.parse` 结构校验:必须有顶层 `class AgentHarness`、`async def run`、继承 `BaseAgent`)**在任何子进程启动之前拒绝** → stage 到 `TemporaryDirectory` 写成 `candidate.py` → 对 suite 每任务串行起 Harbor 子进程(`PYTHONPATH` 前置暴露候选,`harbor run -p <task> --agent candidate:AgentHarness -n 1`)→ glob `result.json` 聚合 reward(mean/min/fraction_solved 三种聚合器)。有专门测试锁定"泄漏源码从未到达 child run"。

**防泄漏的三层闭合**:通用 denylist `("/tests", "test_outputs", "verifier", "/solution", "task.toml")` + suite 内所有任务声明的 `forbidden_references`(手工任务手写;dataset 任务由 `scripts/prepare_collections.py` **自动扫描 environment 目录文件名生成**)+ 拒绝前置于算力消耗。

**`agents/meta_harness.py`(186 行)= 外层优化 agent**:标准 tool-calling 循环,两个工具 —— `run_command`(任务容器内执行)和 `evaluate_harness`(下载容器内被编辑的 harness.py → 起 controller 子进程评测 → 返回 reward/逐任务分/拒绝原因/**剩余预算**;预算耗尽返回 error 但不消耗预算)。`max_turns = max(24, eval_budget*3)`;预算状态用 `@dataclass(frozen=True)` 的 `EvaluationState`(remaining + 不可变 history 元组,`record()` 返回新状态),测试保证不可变性。系统提示给出策略先验:"evaluate_harness is scarce ... Prefer more turns, inspect/validate prompting, and local checks. Do not put benchmark/test/verifier/solution references in the harness."

**`tasks/select-harness` 是一个自指 meta 任务**:任务内容 = "改进一个 Harbor BaseAgent harness";优化器 = 一个 Harbor agent;被优化物与优化器同类。seed `environment/harness.py` 是**故意削弱**的单轮 agent(docstring 明说 "More turns plus inspect/validate prompting is enough to clear that target"),即搜索初始点内嵌在任务定义里。verifier 从 agent 上传的 `evaluation_history.json` 取 max(accepted reward),并校验预算记账自洽(`remaining == budget - len(history)`)—— 注意 **verifier 不重放最终 harness.py 的真实质量**,分数完全信任 agent 上传的历史(README 仅以 "trusted agent code" 一笔带过,是 pilot 的已知简化)。

**声明式 suite**:`suite.toml`(3 个手工数据变换任务,eval_budget=4,聚合 mean)+ `suites/tb2-easy.toml`(4 个 TB2 任务)/`humanevalfix-lite.toml`(10)/`codepde.toml`(4,显式剔除 cns1d,注释 "hung under Modal")。探针结果(openai/gpt-5.4-nano):手工 suite seed 0 → 0(1-turn 弱基线);inspect_validate 满分;tb2-easy 0→0.5、humanevalfix 0→0.7、codepde 0→≥0.75 —— 证明 suite 有可测量的 weak→strong gap。

### 8.2 TB2 artifact(`src/meta-harness-tbench2-artifact/`):最终 harness

**纯产物仓库**:单 commit `57fefdb`,仅 5 个文件(`agent.py` 1321 行、`anthropic_caching.py`、`prompt-templates/terminus-kira.txt`、`pyproject.toml`、`README.md`),**不含 optimizer/轨迹/历史** —— 产生它的搜索循环就是 §4 的 reference_examples 代码。与主仓库 `baseline_kira.py` 逐行 diff 确认:artifact = KIRA baseline + 环境自举;`terminus-kira.txt` 与 `anthropic_caching.py` 与 reference 版**逐字节相同**。

**环境自举(核心新增,即论文 §B.3 的描述)**:`_gather_env_snapshot()`(`agent.py:873-969`)在 agent loop 开始前跑**一条复合命令**(每段 `|| true` 守护)收集 pwd、`ls -la /app/`、python3/gcc/g++/node/java/rustc/go 版本、pip/apt-get、`free -h`;15s 命令超时 + 20s asyncio 超时;输出按 `@@PWD@@` 等标记解析,压缩成短文本块(/app >25 项时只留前 20 行 + 计数);**任何失败返回空串静默降级**,不打断 agent。快照以 `[Environment Snapshot]` 块追加到初始 user prompt(非 system prompt)。README 声称节省 2–5 个早期探索 turn。

**与 baseline_kira 的完整 diff 清单**(共 6 处):env snapshot + prompt 注入;`_total_time_saved` 统计(marker 轮询早退省下的时间累计 —— 演化把 wall-clock 当一阶目标);接通 per-episode prompt/response 落盘与 asciinema marker;保存 `_original_instruction` 供完成确认消息重贴原始任务;`_run_agent_loop` 返回 episode 数;name/version 改为 `terminus-kira-env-bootstrap`/`1.1.0`。

**README 关键数字**:76.4% @ TB2(89 任务 × 5 trials,Opus 4.6);分难度 Easy(4)100.0 / Medium(55)81.1 / Hard(30)64.7;复现命令 `harbor run --agent-import-path agent:AgentHarness -d terminal-bench@2.0 -m anthropic/claude-opus-4-6 -e runloop -n 20 --n-attempts 5`。依赖钉子:`harbor>=0.1.44, litellm<1.82.7`(pilot 侧则 `harbor[modal]==0.18.0, litellm>=1.83.14` —— 1.82.7 附近有 litellm 不兼容变更的暗示)。

---

## 9. 工程经验清单(论文附录 D + 代码印证)

论文直接给出迁移到新领域的实操建议,与代码一一对应:

1. **写好 skill 文本** —— 搜索质量的最强杠杆,比调迭代数/种群大小影响大;skill 应约束"输出与安全相关行为"(禁止什么、产出什么、优化什么),**不要约束诊断过程**;先用 3–5 轮短跑专门调 skill 再上全量。
2. **从"对基线很难"的搜索集开始** —— 用基线答错的样本过滤,或选多样的困难子集;搜索集要小到能支撑 ~50 次完整评测(分类 50–100 例,数学 88 题);"快而有判别力"胜过"大"。
3. **日志一切,且格式可导航** —— JSON、层级目录、一致命名,让 grep/正则好使;轨迹日志是 proposer 的一半精神食粮(40% 的读取)。
4. **(可选)小型查询 CLI** —— 列 Pareto 前沿、top-k、diff 两次 run;对齐 coding agent 的训练分布,省导航 token。
5. **贵评测前先轻校验** —— import + 实例化 + 小样本双方法调用,把失败成本压到近零(代码:`validate_candidates` 30s import 冒烟 + TB2 的 extract-elf smoke test)。
6. **评测在 proposer 之外自动跑** —— proposer 只分析不评测(两个 SKILL.md 第一条都是 "You do NOT run benchmarks")。

代码中额外值得借鉴的机制:pending_eval.json 作为 proposer↔外循环的**文件协议**(配"存在即成功"检查 + 类名归一化容错);三方计费分离(proposer=订阅 / solver=API / 沙箱=Runloop);baseline 结果缓存 + 配置指纹校验;SIGINT 优雅退出;provider-free 单测把超时/校验接线固化(tests/test_meta_harness.py 的 TimeoutWiringTests 用 fake 可执行文件捕获实际命令行断言)。

---

## 10. 复现指南

```bash
# 文本分类:一轮演化(默认 OpenRouter gpt-oss-120b;论文用本地 vllm MXFP4, 32K ctx)
cd src/meta-harness/reference_examples/text_classification
uv sync
uv run python meta_harness.py --iterations 1          # 演化
uv run python meta_harness.py --run-name my-run --test # 封印 + 测试评测

# TB2:单任务检查
cd ../terminal_bench_2
uv sync
uv run bash scripts/run_eval.sh agents.baseline_kira:AgentHarness full 1 1 -i extract-elf
# 需要 .env(Anthropic API key + Runloop/Modal 凭据);注意并发 50 下的吞吐超时问题

# 迁移到新领域
# 让编码 agent 读 ONBOARDING.md 与你对话,产出 domain_spec.md(实现+评测计划)后再动手
```

成本预期:分类域一次演化 = 20 轮 × 3 候选 × 3 数据集;TB2 域一次迭代 ≈ $500/4–6h。磁盘缓存(litellm 层)让重跑几乎免费。

---

## 11. 批判性评价

**强点**
- 外循环刻意极简(无 archive/无变异算子/无父代规则),把智能下放给 coding agent —— 随 agent 能力提升自动受益("Bitter Lesson" 式押注);
- Table 3 消融干净利落地证明了核心假设:全轨迹访问 > 摘要,summary 甚至可能有害;
- 评测纪律(操作隔离的 held-out、finalize 封印、flat 口径、防 stale 快照)在代码层有测试兜底;
- 工程可复现性诚意高:两个参考实现都是"清理过的论文代码",依赖 pin 死,测试 provider-free。

**局限与软肋**
- **proposer 单一**:全部实验只用 Claude Code + Opus,未做跨 proposer 消融(论文自己承认);
- **防泄露靠 prompt**:TB2 的 hard 白名单任务名就在 run_eval.sh 里,proposer 理论上可读到;SKILL.md 禁令 + "通用性判据"是仅有的软约束(代码层无强制检查);分类域靠数据集名禁令同理;
- **搜索成本不低**:TB2 每迭代 $500;分类域虽便宜但依赖本地 vllm 的吞吐;
- **测试集操作隔离**:数据在公开仓库里,纪律靠 `finalized.json` 机制与使用者自觉;
- 论文把 harness 定义为单文件 Python,放弃多文件结构 —— 对复杂 harness 可能是约束,但也保证了 proposer 的编辑原子性与校验简单性。

**与本工作区其他调研的关系**
- 属于本 wiki RSI 调研线的**相邻工作**：准确说是外部编码 agent 驱动的 harness 搜索/自动优化；若广义定义包含外围工作流演化，可称弱 RSI，严格递归 RSI 口径下则不算，因为 proposer 和搜索循环本身不自我改进。它与 RRSI(arXiv:2609.24972，给 harness 演化加正则化、过滤 benchmark 特化)等工作存在方法承接关系；WHALE 交替做模型微调与 harness 搜索。概念区分见[项目调研报告](../%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md)。
- 与 `docs/cross-project/` 的上下文工程对比报告呼应:Meta-Harness 的观点是"上下文管理策略本身可以被搜索",ACE/MCE 是它的被搜基线;
- ONBOARDING.md 的 domain_spec.md 流程可直接用于 jiuwen-autoResearch 等项目的 harness 自动化实验设计。

---

## 附:关键文件索引(src/meta-harness/)

| 文件 | 行数 | 角色 |
|---|---|---|
| `ONBOARDING.md` | 125 | 新领域引导 prompt |
| `reference_examples/text_classification/meta_harness.py` | 629 | 外循环(演化 + finalize 纪律) |
| `reference_examples/text_classification/inner_loop.py` | 825 | 内循环(online/offline 训练评测) |
| `reference_examples/text_classification/benchmark.py` | 962 | 评测调度 + Pareto 前沿 |
| `reference_examples/text_classification/memory_system.py` | 127 | 被演化对象接口 |
| `reference_examples/text_classification/claude_wrapper.py` | 715 | Claude Code headless 封装 + 会话日志 |
| `reference_examples/text_classification/llm.py` | 448 | litellm 封装(缓存/重试/harmony) |
| `reference_examples/text_classification/.claude/skills/meta-harness/SKILL.md` | 131 | proposer 先验(分类域) |
| `reference_examples/text_classification/tests/test_evolution_contracts.py` | 193 | held-out 隔离契约测试 |
| `reference_examples/terminal_bench_2/meta_harness.py` | 964 | 外循环(TB2:校验/冒烟/评分) |
| `reference_examples/terminal_bench_2/agents/baseline_kira.py` | 1185 | KIRA scaffold(搜索起点) |
| `reference_examples/terminal_bench_2/.claude/skills/meta-harness-terminal-bench-2/SKILL.md` | 130 | proposer 先验(TB2) |
| `reference_examples/terminal_bench_2/scripts/run_eval.sh` | 99 | harbor run 封装 |
| `reference_examples/terminal_bench_2/anthropic_caching.py` | 62 | 滚动 prompt caching |
| `experimental/harbor_meta_harness/` | — | Harbor 框架 pilot(§8.1) |
