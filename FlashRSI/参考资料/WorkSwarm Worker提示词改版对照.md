# WorkSwarm Worker 提示词改版对照

核对日期为 2026 年 12 月 4 日。改动落在 Meta-Harness 给 WorkSwarm Worker 的**当轮用户任务附录**，以及它拿到的插件参考资料索引。正文是按实际英文模板翻译的中文对照。正式运行继续使用英文模板。 [现行提示词源码](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/meta_harness/_prompts.py#L35) · 旧版实际 Worker 请求（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）

## 改动摘要

新版只交代**候选包在哪里、系统插件怎么注册、怎样查宿主接口、怎样验证能跑起来**。诊断问题、挑选事件和设计改动由 Worker 决定。按同一轮实际历史目录渲染，WorkSwarm 专用附录从 **1,517 个字符**缩短到 **887 个字符**。通用 Meta-Harness 提案任务和 Worker 的系统编辑指令仍沿用同一份模板。 [通用提案模板](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/meta_harness/_prompts.py#L3) · [通用 Worker 指令](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/_worker_prompt.py#L3)

| 对照项 | 改前 | 改后 |
|---|---|---|
| 编辑范围 | 只能改 `plugin/`，先从清单和现有扩展模块读起，并逐项说明固定的宿主条件。 | 候选文件放在 `plugin/`，保持初始包标识和 AgentServer 域。目录和宿主边界仍由实验组件配置与通用任务约束。 |
| 怎么用系统插件 | 介绍包清单、`create_extension()`、`register(registrar)` 和注册 API。 | 保留这条装载和注册链。 |
| 选择哪些事件 | 提到初始 `prompt.section`，点名 `prompt.compose`、`tool.register`、`tool.call`、`agent.spawn` 供探索。 | 直接说明 Worker 自己选择宿主开放的事件和 Ops，可添加、替换或移除 Handler。 |
| 怎么查接口 | 给出事件索引，也在参考资料里单独指出初始 `prompt.section` 的触发点。 | 保留固定版本源码、事件索引和包示例。让 Worker 根据自己选的事件反查对应触发点。 |
| 怎么分析失败 | 专门要求按超时前最后记录阶段归因，并把缺失阶段视为未知。 | 插件附录不指定某类失败的分析步骤。读历史、区分观测和假设由通用 Worker 指令负责。 |
| 怎么验证 | 检查包和 Handler，逐项报告路径、事件、匹配条件、预期效果等。 | 检查包和已编辑的 Handler。有原生宿主时验证安装、激活和事件派发。报告改动、已验证事项和待验证事项。 |

候选目录约束（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)） · [参考资料索引](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/meta_harness/_prompts.py#L55)

## 改前完整中文对照

> **WorkSwarm 系统插件**
>
> 只编辑 `plugin/` 下的候选包。先查看 `plugin/manifest.json` 和扩展模块，保留初始包标识和 AgentServer 域。WorkSwarm 宿主及其模型、运行配置、源码与凭据固定。AgentServer 根据清单安装包。后端模块的 `create_extension()` 返回扩展对象，该对象在 `register(registrar)` 里通过 `ExtensionRegistrar.register_event_handler` 注册 Handler。
>
> 根据失败证据选事件。可为当前 WorkSwarm 宿主暴露的任意事件添加、替换或移除 Handler。初始的 `prompt.section` Handler 是示例，可替换或移除。探索适用事件，例如 `prompt.compose`、`tool.register`、`tool.call` 和 `agent.spawn`，并使用对应 Handler 可调用的 Ops。
>
> 从 `{history}/plugin-references/README.md` 找到固定版本的源码和事件索引。对每个选中的事件，核对当前宿主的触发点、匹配规则、输入输出类型和 Ops。按事件契约使用 `next_handler` 继续事件链。把超时题最后一个已记录阶段作为证据，日志缺失的阶段视为未知。
>
> 检查清单、入口和编辑后的 Handler。运行时可用时，验证原生激活和所选事件是否触发。报告编辑路径、事件和匹配条件、预期行为变化、已拿到的证据和待验证事项。

## 改后完整中文对照

> **WorkSwarm 系统插件**
>
> 候选改动都放在 `plugin/` 下。保留 `plugin/manifest.json` 里的初始包标识和 AgentServer 域。AgentServer 加载清单声明的后端模块，并调用 `create_extension()`。返回的扩展实现 `register(registrar)`，并通过 `ExtensionRegistrar.register_event_handler` 注册 Handler。
>
> 固定版本源码和 API 索引位于 `{history}/plugin-references/README.md`。由你决定使用宿主开放的哪些事件和 Ops，可以添加、替换或移除 Handler。对照宿主触发点与事件契约，核对匹配规则、输入输出类型、可用的 Ops 和 `next_handler` 的调用方式。
>
> 检查清单、入口和已编辑的 Handler。有原生宿主时，验证安装、激活和事件派发。报告改动、已完成的检查，以及仍待完成的检查。

## 已验证的行为

- 实际 Meta-Harness 提案入口仍会把参考源码和索引交给 Worker，并在候选提交前移除这份临时参考资料。测试覆盖了 Worker 工作目录重定位和参考资料清理。 集成测试（本地引用见[归档说明](../../%E5%BD%92%E6%A1%A3%E8%AF%B4%E6%98%8E.md)）
- 旧模板在改后的回归测试中失败，因为它点名了事件。更新后，WorkSwarm Worker 和 Meta-Harness 的 **22 项定向测试通过**。这是提示词传递与编辑边界验证，留出集提分仍待下一次正式实验观测。 [Meta-Harness 调用入口](https://github.com/RUC-NLPIR/FlashRSI/blob/42d2a30d36e307ed8dee9ebedefeb22b0f651362/flashrsi/algorithms/meta_harness/__init__.py#L128)
