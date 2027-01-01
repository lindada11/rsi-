# RSI 调研报告归档

这里汇集已有的递归式自我改进（RSI）项目调研、Agent 运行时专题、实验数据和跨项目综述。索引覆盖 **42 个专题目录**，包括 **35 份项目主报告**、**3 份项目总结**、**1 个协同优化框架设计专题**和 **3 个 HTML 课程专题**。

项目表可直达原报告、汇报稿、实验数据和配套材料。已有源码引用尽量对应报告采用的上游版本。论文结果、历史本地验证和教学案例仍以原文的证据说明为准。HTML 报告可下载到本地浏览器打开，整仓下载可同时取得相对链接需要的附件。

[原项目索引与阅读推荐](原项目索引.md) · [归档说明及引用缺口](归档说明.md) · [共用参考资料](参考资料/) · [报告模板](项目调研报告模板.md)

## 外部 RSI 项目

| 项目 | 调研入口 | 实验数据 | 配套阅读 |
| --- | --- | --- | --- |
| AIDE² | [项目调研报告](AIDE%C2%B2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](AIDE%C2%B2/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](AIDE%C2%B2/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| AgentPilot | [项目调研报告](AgentPilot/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](AgentPilot/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [WorkSwarm 适配专题](AgentPilot/WorkSwarm-integration/) · [参考资料](AgentPilot/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| AutoSaddler | [项目调研报告](AutoSaddler/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](AutoSaddler/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](AutoSaddler/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Beagle / DarwinX | [项目调研报告](Beagle/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Beagle/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Beagle/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| DGM | [项目调研报告](DGM/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](DGM/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](DGM/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](DGM/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| DGMH | [项目总结](DGMH/%E6%80%BB%E7%BB%93.md)（仅有总结稿） | [实验数据](DGMH/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](DGMH/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Dream-RSI | [项目调研报告](Dream-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Dream-RSI/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Dream-RSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| EVO 2 | [项目总结](EVO%202/%E6%80%BB%E7%BB%93.md)（仅有总结稿） | [实验数据](EVO%202/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](EVO%202/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| FlashRSI | [项目调研报告](FlashRSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | — | [实验与对比报告](#flashrsi-实验与对比报告) · [参考资料](FlashRSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Harness-Zero | [项目调研报告](Harness-Zero/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Harness-Zero/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Harness-Zero/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Harness² | [项目调研报告](Harness2/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Harness2/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Harness2/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| HarnessDev | [项目调研报告](HarnessDev/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](HarnessDev/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](HarnessDev/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Hermit | [项目调研报告](Hermit/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Hermit/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Hermit/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| MASS | [项目调研报告](MASS/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](MASS/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](MASS/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Meta-Harness | [项目调研报告](Meta-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Meta-Harness/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](Meta-Harness/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](Meta-Harness/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| MetaRSI-v1 / RSI² | [项目调研报告](MetaRSI-v1/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](MetaRSI-v1/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](MetaRSI-v1/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](MetaRSI-v1/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Model or Harness | [项目调研报告](Model%20or%20Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Model%20or%20Harness/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](Model%20or%20Harness/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](Model%20or%20Harness/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| OOHarness | [项目总结](OOHarness/%E6%80%BB%E7%BB%93.md)（仅有总结稿） | [实验数据](OOHarness/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](OOHarness/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| PenguinHarness | [项目调研报告](PenguinHarness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](PenguinHarness/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](PenguinHarness/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](PenguinHarness/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Qwen-Planner-Agent | [项目调研报告](Qwen-Planner-Agent/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Qwen-Planner-Agent/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Qwen-Planner-Agent/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RHE | [行为准则驱动的 Harness 演化 · HTML 离线课程](RHE/RHE-Harness-Evolution.html)（下载后用浏览器打开） | 课程内解读论文实验 | [arXiv v1](https://arxiv.org/abs/2612.33053v1) · 未发现官方实现仓库 |
| RRSI | [项目调研报告](RRSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](RRSI/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](RRSI/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](RRSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RSI Arena | [项目调研报告](RSI%20Arena/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](RSI%20Arena/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](RSI%20Arena/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RSI-Anything | [项目调研报告](RSI-Anything/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](RSI-Anything/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](RSI-Anything/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](RSI-Anything/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RSI-Env | [项目调研报告](RSI-Env/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](RSI-Env/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](RSI-Env/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RSIFlow | [项目调研报告](RSIFlow/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](RSIFlow/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](RSIFlow/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RSIHub | [项目调研报告](RSIHub/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](RSIHub/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](RSIHub/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| SPADE | [项目调研报告](SPADE/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](SPADE/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](SPADE/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Self-Direction | [项目调研报告](Self-Direction/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Self-Direction/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Self-Direction/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Self-HPO | [项目调研报告](Self-HPO/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Self-HPO/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Self-HPO/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Self-Harness | [项目调研报告](Self-Harness/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Self-Harness/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [汇报版](Self-Harness/%E6%B1%87%E6%8A%A5%E7%89%88.md) · [参考资料](Self-Harness/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Terminal-RSI | [项目调研报告](Terminal-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Terminal-RSI/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Terminal-RSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| UMM-RSI | [项目调研报告](UMM-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](UMM-RSI/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](UMM-RSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| VideoHarness-RSI | [项目调研报告](VideoHarness-RSI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](VideoHarness-RSI/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](VideoHarness-RSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Ruler-SI | [候选验证 · HTML 离线课程](Ruler-SI/2026-12-31-rsi-01-ruler-si.html) · [Markdown 总结](Ruler-SI/2026-12-31-rsi-01-summary.md) | 79 次搜索离线回放 | [arXiv v1](https://arxiv.org/abs/2612.43788v1) · [固定源码](https://github.com/zmli6/ruler-si/tree/301963fdada00a07155ab1ef7992be8e3448a328) |
| EviMap | [第 2 课 · 一次答对，算修复吗？](EviMap/2027-01-01-rsi-02-evimap.html) · [Markdown 总结](EviMap/2027-01-01-rsi-02-summary.md) | 教学数值复算，论文基准见课程 | [arXiv v1](https://arxiv.org/abs/2612.48915v1) · [固定源码](https://github.com/EviMap/EviMap/tree/7ce12395a216fe863c8a87e07a9f91167bd4b960) |

## Agent 运行时专题

| 项目 | 调研入口 | 实验数据 | 配套阅读 |
| --- | --- | --- | --- |
| Codex CLI | [项目调研报告](Codex%20CLI/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | — | [提示词与工具矩阵](Codex%20CLI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E6%A8%A1%E5%9E%8B%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E7%9F%A9%E9%98%B5.md) · [参考资料](Codex%20CLI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| Grok Bot | [项目调研报告](Grok%20Bot/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](Grok%20Bot/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](Grok%20Bot/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |

## 自研框架与 WorkSwarm 专题

| 项目 | 调研入口 | 实验数据 | 配套阅读 |
| --- | --- | --- | --- |
| WorkSwarm | [项目调研报告](WorkSwarm/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](WorkSwarm/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](WorkSwarm/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| WorkSwarm 论文优化 | [项目调研报告](WorkSwarm-Paper/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](WorkSwarm-Paper/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](WorkSwarm-Paper/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| WorkSwarm 程序优化 | [项目调研报告](WorkSwarm-Program/%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md) | [实验数据](WorkSwarm-Program/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [参考资料](WorkSwarm-Program/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/) |
| RSI 协同优化框架 | [方案设计](RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/%E6%96%B9%E6%A1%88%E8%AE%BE%E8%AE%A1.md) | [实验数据](RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/%E5%AE%9E%E9%AA%8C%E6%95%B0%E6%8D%AE.md) | [项目计划](RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/RSI-native%20Harness%20%E8%AE%A1%E5%88%92.md) · [框架设计](RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/RSI%20%E6%A1%86%E6%9E%B6%E8%AE%BE%E8%AE%A1.md) · [事件日志规范](RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/%E4%BA%8B%E4%BB%B6%E6%97%A5%E5%BF%97%20schema%20v0.md) |

## FlashRSI 实验与对比报告

- [FlashRSI 项目调研 · HTML 版](FlashRSI/FlashRSI%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.html)
- [FlashRSI 项目调研 · 历史副本](FlashRSI/FlashRSI%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A_%E5%89%AF%E6%9C%AC.html)
- [12-18 · 三框架逐项深度对比](FlashRSI/%E4%B8%89%E6%A1%86%E6%9E%B6%E9%80%90%E9%A1%B9%E6%B7%B1%E5%BA%A6%E5%AF%B9%E6%AF%94%E6%8A%A5%E5%91%8A1218.html)
- [12-18 · 三框架逐项深度对比历史副本](FlashRSI/%E4%B8%89%E6%A1%86%E6%9E%B6%E9%80%90%E9%A1%B9%E6%B7%B1%E5%BA%A6%E5%AF%B9%E6%AF%94%E6%8A%A5%E5%91%8A1218_%E5%89%AF%E6%9C%AC.html)
- [12-06 · WorkSwarm 与 MiniAgent 实验对比](FlashRSI/WorkSwarm%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A1206.html)
- [12-16 · WorkSwarm 与 MiniAgent 受控基线及五步演化](FlashRSI/WorkSwarm%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A1216.html)
- [12-17 · WorkSwarm 与 DeepSeek Harness 接入及泛化](FlashRSI/WorkSwarm%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A1217.html)
- [12-22 · DeepSeek Harness 两轮实验深度对比](FlashRSI/DSH%E4%B8%A4%E8%BD%AE%E5%AE%9E%E9%AA%8C%E6%B7%B1%E5%BA%A6%E5%AF%B9%E6%AF%94%E6%8A%A5%E5%91%8A1222.html)
- [12-24 · WorkSwarm 实验问题归因与升级适配](FlashRSI/WorkSwarm%E6%9C%80%E6%96%B0%E4%B8%A4%E8%BD%AE%E5%AE%9E%E9%AA%8C%E9%97%AE%E9%A2%98%E5%BD%92%E5%9B%A0%E4%B8%8E%E5%8D%87%E7%BA%A7%E9%80%82%E9%85%8D%E6%8A%A5%E5%91%8A1224.html)
- [12-24 · WorkSwarm 插件能力缺口与演进分析](FlashRSI/WorkSwarm%E6%8F%92%E4%BB%B6%E8%83%BD%E5%8A%9B%E7%BC%BA%E5%8F%A3%E4%B8%8E%E6%BC%94%E8%BF%9B%E5%88%86%E6%9E%90%E6%8A%A5%E5%91%8A1224.html)
- [FlashRSI Meta-Harness 与 WorkSwarm 接入改动](FlashRSI/%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/FlashRSI-MetaHarness%E4%B8%8EWorkSwarm%E6%8E%A5%E5%85%A5%E6%94%B9%E5%8A%A8%E6%80%BB%E7%BB%93.html)

## 综述与共用资料

- [GEPA 反思式优化课程](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/GEPA-%E5%8F%8D%E6%80%9D%E5%BC%8F%E4%BC%98%E5%8C%96%E8%AF%BE%E7%A8%8B.md) · [HTML 离线版](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/GEPA-%E5%8F%8D%E6%80%9D%E5%BC%8F%E4%BC%98%E5%8C%96%E8%AF%BE%E7%A8%8B.html)（从 GitHub 文件页下载后用浏览器打开） · 论文与源码对照、逐题 Pareto 手算、WorkSwarm Harness 接入设计。
- [RSI 项目全景调研与综述整合](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/rsi-project-survey-2026-10-12.md)
- [面向 Agent RSI 框架的项目筛选与架构参考](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/agent-rsi-framework-selection-2026-10-12.md)
- [七个自演进 Agent 与 Harness 项目技术调研](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E4%B8%83%E4%B8%AA%E8%87%AA%E6%BC%94%E8%BF%9BAgent%E4%B8%8EHarness%E9%A1%B9%E7%9B%AE%E6%8A%80%E6%9C%AF%E8%B0%83%E7%A0%94-2026-10-14.md)
- [近期 RSI 论文调研报告](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E8%BF%91%E6%9C%9FRSI%E8%AE%BA%E6%96%87%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A-2026-10-15.md)
- [Harness 优化的共性](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/RSI%E9%80%9A%E7%94%A8%E6%B5%81%E7%A8%8B%E4%B8%8E%E9%A1%B9%E7%9B%AE%E5%B7%AE%E5%BC%82-2026-10-15.md)
- [Harness 提示词与工具的模型适配对比](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/Harness%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E7%9A%84%E6%A8%A1%E5%9E%8B%E9%80%82%E9%85%8D%E5%AF%B9%E6%AF%94-2026-11-18.md)
- [Harness 提示词与工具的模型适配对比 · HTML 版](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/Harness%E6%8F%90%E7%A4%BA%E8%AF%8D%E4%B8%8E%E5%B7%A5%E5%85%B7%E7%9A%84%E6%A8%A1%E5%9E%8B%E9%80%82%E9%85%8D%E5%AF%B9%E6%AF%94-2026-11-18.html)
- [深度学习框架演进与 PyTorch 崛起](%E7%BB%BC%E8%BF%B0%E4%B8%8E%E5%AF%B9%E6%AF%94/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E6%A1%86%E6%9E%B6%E6%BC%94%E8%BF%9B%E4%B8%8EPyTorch%E5%B4%9B%E8%B5%B7.md)
- [RSI 项目筛选记录](rsi%E9%A1%B9%E7%9B%AE%E7%AD%9B%E9%80%89.md)
- [共用 RSI 实验报告](%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/RSI%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A.md)
