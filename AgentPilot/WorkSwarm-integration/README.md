# WorkSwarm × AgentPilot 接入分析

> **2026-11-28 更新：** 本文走的是 Harness 插件路线，已被 [交接文档.md](%E4%BA%A4%E6%8E%A5%E6%96%87%E6%A1%A3.md)（系统插件 + work 模式）取代，后续以交接文档为准。

优化对象是 WorkSwarm 0.2.10 里那一份 Expert Harness 插件。AgentPilot 负责选父代、提方向、配对录取和更新策略。录取后的版本沿 RSI 已有的插件热加载进入正在运行的 Agent，从而改掉这份 Harness。不要把 Harbor 的 Terminus 2，或 WorkSwarm 自己的迭代搜索，当成这个对象。

模型供应商留到联调时决定。本次只核对了包、源码和接口，没有启动搜索。

## 用哪一份代码

用户给出的运行包是 `/Users/jiuwen/Downloads/20261128/workswarm-0.2.10-py3-none-any.whl`。包内 `jiuwenswarm/resources/build-metadata.json` 写明版本 `0.2.10`、构建日期 `2026-11-28`。它的 `Requires-Dist` 把 `openjiuwen` 固定在 `cb90a61a351e676948e1ce38da91560ff9e56862`。

旁边的 Git 工作树是另一份代码，不能当成这个包：

| 入口 | 身份 | 和 0.2.10 包的关系 |
|---|---|---|
| [workswarm/](https://github.com/openJiuwen-ai/jiuwenswarm/tree/6da23affef288411dd9e43774108da4562c014fc) `6da23aff` | 源码版本 `0.2.9.beta5`，`openjiuwen` 固定为 `61421984` | RSI 模块除换行外，只有工作区根不同。包用 `get_user_workspace_dir()/rsi`，这份源码用 `get_rsi_dir()` |
| [agent-core/](https://github.com/openJiuwen-ai/agent-core/tree/914ea370ddde3e87c61d7ca20cad9cb5a3f0a3e1) `914ea370` | 2026-11-27 的上游 | 不是包所钉的 `cb90a61`。下面引用的编排器字段来自这份树，联调前要在 `cb90a61` 上再对一次 |
| [AgentPilot](https://github.com/HKUDS/AgentPilot/tree/e5a81e7635009869d34dde8fbfd045d191296f3f) `e5a81e7` | 2026-11-12 | 外层搜索保持这个提交 |

## AgentPilot 要的优化对象

正式实验改的是一个 Git 程序树。Terminal-Bench 把可编辑根定成 `src/harbor/agents/terminus_2`，评测器树另外固定。一批动作先按冻结策略规划完，编码 worker 在租约内改这个树并提交；结构偏离、没做完、或者结果对不上方向，都不记成失败样本。录取看抽样 B 上父子配对差的收缩下界。可见 A 的轨迹给提议者读，不进伯努利奖励。留出 C 在搜索结束后由 `finalize` 另开。

环境工厂每个批返回 `Environment`。和接入有关的五件事是：

| 字段 | 必须交出去的东西 |
|---|---|
| `search_inputs` | 可搜索程序和已经记过的结果。根程序序号是 0 |
| `action_runner` | 在本批租约内改程序、提交，再跑冻结评测，返回 `ExecutionResult` |
| `evaluation_plan_freezer` | 动作执行前冻住题目和配对测量 |
| `trace_store` | 每个可选程序在可见 A 上的轨迹清单和逐题事件 |
| `definition_reader` | 从父代不可变快照里读定义 |

`ExecutionResult` 把两件事分开：`worker` 是实现是否完成、是否遵循、子提交哈希和改过的文件；`outcome` 是配对测量。实现偏离时不能带评测分。接口原文在 [environment-adapters.md](https://github.com/HKUDS/AgentPilot/blob/e5a81e7635009869d34dde8fbfd045d191296f3f/agentpilot/docs/environment-adapters.md)，类型在 [bindings.py](https://github.com/HKUDS/AgentPilot/blob/e5a81e7635009869d34dde8fbfd045d191296f3f/agentpilot/src/agentpilot/app/bindings.py) 和 [contracts.py](https://github.com/HKUDS/AgentPilot/blob/e5a81e7635009869d34dde8fbfd045d191296f3f/agentpilot/src/agentpilot/app/contracts.py)。

## 系统里改 Harness 的那条插件路径

产品里的「系统插件」是 `package_type: extension`，挂已有事件和 Ops，安装在扩展包目录。它的开发说明写明不改平台源码。RSI 改正在运行的 Harness 时不走这种包。

RSI 用的是 `package_type: plugin` 的 Harness 插件，经 `DeepAgent.load_plugin` 热加载。路径在源码 `6da23aff` 上核对，和 0.2.10 包里的 RSI 模块除工作区根以外一致：

1. `register_harness_plugin` 把不可变版本抄进普通插件目录，标识是 `rsi-harness-` 加内容哈希前 16 位。目录里已有同标识且内容不同时拒绝覆盖。
2. `RsiHarnessInstaller` 写好激活指针后调用 `broadcast_rsi_harness_change`。广播只打到 `agent` 和 `code` 两种门面。
3. 门面执行 `apply_rsi_harness_install`，卸掉上一份 RSI 的 `LoadRecord`，再 `load_plugin`。加载接受 `manifest.json`，也接受旧的 `harness_config.yaml`。
4. 会话的 `plugin_names` 里最多一个 `rsi-harness-*`。选中后替换全局默认；清空后回到默认。单测 `test_session_harness_selection.py` 用提示段内容验证了替换和恢复。

基线包 `rsi-native-agent-baseline` 自己不带额外能力。宿主原有工具、Rail 和提示先留着；一旦某个版本被加载，包里声明的提示段、技能、工具和 Rail 就绑到这个 Agent 上。同名提示段会被这份包换掉。

`914ea370` 上的单 Harness 编排器把可改动作收成五组：`prompt`、`skill`、`tool`、`rail`、`config`。提示只允许 `prompt_section`。identity、soul、subagent 和 Team Skill 保持关闭。`runtime.yaml` 里它允许改的是 `max_iterations` 和 `on_max_iterations`。这组边界来自旁边的 agent-core 树，接到包所钉的 `cb90a61` 时要再核对。

评测侧也是同一条加载。`case_backend` 先建一个 DeepAgent，再 `await agent.load_plugin(harness_path)`，然后跑这一题。父子比较就用这个入口，各加载自己的包。

## 搜索仍不要嵌进去

`HarnessProvider.run` 会组装 `IterativeSingleHarnessRequest`，交给单 Harness 编排器自己做基线、候选、门控和发布。AgentPilot 已经负责这些。再调用它，配对分会打在一次搜索上。

`RsiHarnessInstaller.install` 只接受本机 RSI 任务已经完成且状态为 `published` 的结果。搜索里的测量不走这条安装。它直接 `register_harness_plugin`，再在单独的 DeepAgent 上 `load_plugin`。这不会替换用户正在使用的 agent 和 code 门面。

编排器的 `EngineEvent` 只有进度和节点阶段。可见 A 的轨迹取单题执行落盘的轨迹。

## 适配器

工厂是 `workswarm_agentpilot.environment:create_dependencies`，代码在 adapter/（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。一个动作先把方向写进 `plugin/manifest.json` 的 `agentpilot_direction` 提示段并提交，再对父代和子代各做一次：

1. `register_harness_plugin` 把该版本登记成 `rsi-harness-<哈希前 16 位>`。
2. `DeepAgent.load_plugin` 把这份插件绑到一个新的 DeepAgent。
3. 用 `cases_path` 里的题跑这个 Agent。`expect` 出现在回答里记通过。
4. 配对均值和收缩下界写进 `PairedOutcome`，交给 AgentPilot 录取。

配置在 adapter/workswarm.memory.toml（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）。运行前把 `adapter/` 放进 `PYTHONPATH`，并让 `agentpilot` 可导入。做题模型读 `model_config_ref`，策略模型读 `AGENTPILOT_API_KEY`。题目文件里的示例题只用来接通这条加载，不是基准。

```bash
cd AgentPilot/code
PYTHONPATH="../WorkSwarm-integration/adapter" \
  uv run --project agentpilot --no-sync agentpilot run \
  --config ../WorkSwarm-integration/adapter/workswarm.memory.toml \
  --run-id workswarm --batch-id batch-1 --rounds 1
```

## 还没做的

- 示例题只检查回答里有没有 `expect`。正式任务集和 A/B/C 划分还没换上。
- 做题模型写在 `adapter/model.example.yaml`，策略模型写在 toml 的 `openai` 供应商。两边的 key 都还是环境变量名。
- 旁边的 agent-core 是 `914ea370`，包钉的是 `openjiuwen@cb90a61`。`load_plugin` 要在那个提交上再对一次。
