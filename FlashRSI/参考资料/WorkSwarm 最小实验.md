# WorkSwarm 系统插件最小实验

2026-12-02。用 Terminal-Bench 2.0 的 `log-summary-date-ranges` 跑 1 道题、尝试 1 个 Meta-Harness 候选。该题在 FlashRSI 固定清单中属于 train，本次用它做单题试验，未运行 held-out test。 [FlashRSI 分题清单](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/examples/experiments/splits/terminalbench.json) · [Terminal-Bench 固定任务版本](https://github.com/laude-institute/terminal-bench-2/tree/69671fbaac6d67a7ef0dfec016cc38a64ef7a77c/log-summary-date-ranges)

## 结果

| 版本 | Snapshot 前缀 | 官方检查 | 产物得分 |
| --- | --- | --- | ---: |
| 初始插件 | `a371a6ef5093330` | 2 项通过 | 1/1 |
| Worker 候选 | `1586100ceb1621c` | 2 项通过 | 1/1 |

两次基线调用和一次候选调用都生成了 `summary.csv`。表中采用第二次基线的产物。评分用官方 `tests/test_outputs.py`，在独立禁网容器里运行，与 WorkSwarm 进程隔离。两种版本均遇到 `Kernel still has active resource leases`。FlashRSI 的自动评估因此中止，表中的分数来自另行执行的官方产物评分。单题同分只用于验证当前接入，收敛性还需多轮同口径对照。

## 配置与修改

- Target 使用 WorkSwarm 原生系统插件模式，挂载 WorkSwarm `a7a03ee0` 和 agent-core `a12113d7`，模型为 `DeepSeek-V4.1-Flash-1017`。Worker 使用 MiniAgent 和 `DeepSeek-V4-Pro`。两个模型通过 `公司的key` 中主 Key 所配套的公司网关调用。
- WorkSwarm 每次从官方生成器产生的相同输入出发。复用本地 ARM64 镜像。运行环境是 WorkSwarm 容器，官方评分器在另一个容器执行。
- Worker 查阅了插件资料索引和历史记录。候选只改 `plugin/prompt_guide/instructions.md`，增加提交前核对产物路径、文件是否为空、分隔符、表头和行结构的要求。 插件初始包（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)） · [Worker 资料入口](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/meta_harness/_prompts.py)
- Worker 共请求 6 次。网关报告 214,590 输入 token，其中 169,216 为缓存输入，另有 1,979 输出 token。首个递归列目录结果约 12 万字符，是后续输入量增加的主要来源。Target token 用量随原生关闭错误丢失。

## 运行状态

已补上每题结束后的原生会话清理调用。与插件相关的 52 项回归和禁网假模型 A → B → A 验证通过。真实任务仍复现资源 lease 报错。 WorkSwarm case host（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）

## 关闭错误的根因

带诊断的真实 Target 复跑显示，`chat.send` 已返回，随后该会话的 `PluginRuntimeManager.close()` 报 `Plugin closing_timeout: resources are still closing`。清理流程在这一步抛出异常，跳过后面的 lease 释放。Kernel 关闭时只剩 1 个 lease，由该会话的 `JiuwenSwarmCodeAdapter` 持有，资源类型为 `model`。FlashRSI 在 `finally` 中关闭 Worker，最终收到的是 Kernel 的后续异常。 [会话适配器清理顺序](https://atomgit.com/openJiuwen/jiuwenswarm/blob/a7a03ee00845060d9a37781f2811b5599da1b55b/jiuwenswarm/server/runtime/agent_adapter/interface_deep.py#L17302)

禁网对照给内置 `agent-memory-plugin` 的 `CodePluginMemoryRail` 注入 36 秒的后台写入延迟，复现同一错误。插件管理器每次给关闭操作 10 秒加 5 秒宽限，Code Memory Rail 会等待已提交的写入，单次写入允许最多 130 秒。对照组在 `chat.send` 显式传入 `plugin_names: []`，保留候选系统插件的 V2 安装流程和相同的 Bash 操作，case 正常结束，Kernel 的 lease 计数为 0。真实复跑确认了插件关闭超时，未记录记忆服务内部具体是哪一条请求耗时。 [会话插件关闭逻辑](https://atomgit.com/openJiuwen/jiuwenswarm/blob/a7a03ee00845060d9a37781f2811b5599da1b55b/jiuwenswarm/server/runtime/agent_adapter/plugin_runtime.py#L85) · [Code Memory Rail 等待后台写入](https://atomgit.com/openJiuwen/agent-core/blob/a12113d7311230812f5fbae03f108141718accf3/openjiuwen/harness/rails/memory/jiuwen_memory_coding_rail.py)

## 关闭原生记忆后的复跑

FlashRSI 在 `system_plugin` 模式的每题 WorkSwarm 原生配置写入 `memory.plugin.default_enabled: false`。禁网复测用正式适配器启动，确认候选提示词进入模型请求、3 次 Bash 调用执行、记忆写入未启动，Kernel 退出时 lease 为 0。 [适配器配置](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/agents/jiuwenswarm/__init__.py#L245)

复用候选 `1586100ceb1621c` 和 164 份原始输入，用同一公司模型 `DeepSeek-V4.1-Flash-1017` 复跑一次 Target。WorkSwarm 返回 `finished` 并正常退出，插件激活回执匹配同一 Snapshot 和同一个 ZIP SHA-256。轨迹记录 5 次工具调用和 `chat.request_completed`。独立的官方评分器再次通过 2 项检查，得分 1/1。本次复跑覆盖该题的执行、退出和产物验收。
