# 深度学习框架演进与 PyTorch 崛起

本文以 2010—2020 年为主，选取能代表不同技术路线的框架，并补充 2023 年 PyTorch 2.0 的变化。表中年份对应早期论文、开源或关键版本。调研依据是框架论文、发布记录和采用者公告，采用趋势使用当时的会议论文文本统计。

**PyTorch 首先在科研中跑出来。** 它让研究者用普通 Python 写模型和训练过程，运行时能检查中间结果，同时把求导和重计算交给原生后端。随着论文实现、预训练权重和扩展库变多，使用 PyTorch 也让复用别人的工作更容易。1.0 之后，分布式和部署能力逐步成熟，团队可以把更多项目留在同一个框架上。

## 1. 当年有哪些框架

2012 年的 AlexNet 团队公开了自己编写的 GPU 卷积和训练代码。后来框架把这类重复劳动做成公共设施，让用户可以集中在模型结构、训练算法或部署上。不同项目优先解决的是不同环节。 [AlexNet 原始论文](https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)

| 项目 | 当时重点做什么 | 给用户提供了什么能力 |
| --- | --- | --- |
| **Theano（2010）** | 把用 Python 描述的数学表达式做成可优化的符号图，再编译执行。 | 自动求导、图重写、CPU/GPU 执行。用户可以写新的损失函数和矩阵表达式，再把它们编译成反复调用的函数。 [2010 年论文](https://doi.org/10.25080/MAJORA-92BF1922-003) |
| **Torch7（2011）** | 用 LuaJIT 提供类似 MATLAB 的数值计算环境，结合 C 实现的张量库和神经网络组件。 | 在脚本里直接操作张量、拼网络模块、自己写训练逻辑，并使用 CPU/GPU 后端。使用者主要在 Lua 生态里写模型。 [Torch7 论文](https://publications.idiap.ch/publications/show/2240) |
| **Caffe（2014）** | 把视觉网络的层定义、训练配置与底层算子分开，重点支持卷积网络和模型复用。 | 用 `prototxt` 定义网络和训练配置，从 Model Zoo 下载权重，直接推理或微调。新结构超出现成层的组合范围时，需要扩展层实现。 [Caffe 论文](https://arxiv.org/abs/1408.5093)、[网络定义](https://caffe.berkeleyvision.org/tutorial/net_layer_blob.html)、[Model Zoo](https://caffe.berkeleyvision.org/model_zoo.html) |
| **CNTK（2015 开源，2016 上 GitHub）** | 从微软语音识别项目出发，把网络表示为计算图，优化多 GPU 并行训练。 | 搭建前馈、卷积和循环网络，做 CPU/GPU 训练。分布式训练可以用 1-bit SGD 压缩梯度通信，微软曾用它训练会话语音识别系统。 [微软开源记录](https://www.microsoft.com/en-us/research/blog/microsoft-computational-network-toolkit-offers-most-efficient-distributed-deep-learning-computational-performance/)、[CNTK 技术报告](https://www.microsoft.com/en-us/research/publication/an-introduction-to-computational-networks-and-the-computational-network-toolkit/)、[语音识别实验](https://www.microsoft.com/en-us/research/wp-content/uploads/2017/08/ms_swbd17-2.pdf) |
| **Keras（2015 起）** | 把常用建模和训练接口做成 Python 高层 API。早期支持 Theano 和 TensorFlow 后端。 | 用 `Sequential` 或 Functional API 组模型，用 `compile`、`fit` 和回调配置训练。适合快速搭常见模型，底层执行由后端提供。 [Keras 1.2.2](https://github.com/keras-team/keras/tree/1.2.2)、[2017 年 TensorFlow 集成计划](https://github.com/keras-team/keras/issues/5299) |
| **Chainer（2015）** | 采用 define-by-run，让本次前向执行决定本次求导图。 | 用原生 Python 循环、分支和递归定义网络，处理可变结构。提供自动求导，配合 CuPy 使用 GPU，后续也支持分布式训练。 [2015 年论文](https://learningsys.org/papers/LearningSys_2015_paper_33.pdf)、[2019 年框架论文](https://arxiv.org/abs/1908.00213) |
| **MXNet（2015，2017 加入 Gluon）** | 在同一运行时组合命令式张量计算与符号图，重点做异构设备和分布式执行。 | 用 NDArray 直接算，用 Symbol 描述可优化的图，在多个设备间调度执行。Gluon 增加了可以直接运行、也可以转为符号图的高层建模接口。 [MXNet 论文](https://arxiv.org/abs/1512.01274)、[Gluon 发布公告](https://aws.amazon.com/blogs/aws/introducing-gluon-a-new-library-for-machine-learning-from-aws-and-microsoft/) |
| **TensorFlow（2015 开源）** | 用统一的数据流图表达训练和推理，把图中的操作放到单机或集群的不同设备执行。 | TF 1.x 的典型用法是先建图，再由 `Session.run` 执行。用户可用自动求导、设备放置和分布式运行，后续有 Serving、Lite 等部署工具。2019 年 TF 2.0 默认 eager，以 Keras 为高层入口，用 `tf.function` 将适合的计算转成图。 [TensorFlow 系统论文](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/abadi)、[TF 2.0 发布](https://github.com/tensorflow/tensorflow/releases/tag/v2.0.0) |
| **PaddlePaddle（2016 开源）** | 把百度内部的深度学习训练能力开放出来，支持从模型开发到工业部署。 | 使用模型组件开展训练，把计算扩展到多设备，后续配套覆盖视觉、语言等应用的模型和面向多平台的推理引擎。 [百度开源公告](https://www.globenewswire.com/news-release/2016/09/01/1188805/0/en/Baidu-to-Open-Source-New-Platform-for-Deep-Learning-Community.html)、[百度 2020 年报](https://baidu.gcs-web.com/static-files/175cb0a9-9c28-424a-9af0-fdb1cccbfc97) |
| **DyNet（2017 年论文）** | 面向序列、树等输入结构可变的任务，重点优化动态计算图。 | 针对每条输入定义运算路径，自动求导，并可由系统将动态计算中的兼容算子自动组成批次。 [DyNet 论文](https://arxiv.org/abs/1701.03980)、[动态批处理论文](https://papers.nips.cc/paper_files/paper/2017/file/c902b497eb972281fb5b4e206db38ee6-Paper.pdf) |
| **Caffe2（2016 已用于移动端，2018 并入 PyTorch）** | Facebook 推进的可部署训练与推理框架，强调模块化、硬件集成和移动端运行。 | 可以用其运行移动端视觉模型，也可以部署服务端神经机器翻译。其生产相关能力与 PyTorch 1.0 的演进合流。 [端侧实践](https://engineering.fb.com/2016/11/08/android/delivering-real-time-ai-in-the-palm-of-your-hand/)、[服务端翻译实践](https://engineering.fb.com/2017/08/03/ml-applications/transitioning-entirely-to-neural-machine-translation/)、[合流说明](https://engineering.fb.com/2018/12/05/ai-research/fair-fifth-anniversary/) |
| **PyTorch（2017 发布，2018 年 1.0）** | 把 NumPy 风格张量、命令式执行、动态自动求导和高性能设备算子放进同一个 Python 工具箱。 | 用 `nn.Module` 组模型，自写训练循环，按需定制数据、梯度和算子，使用 CPU/GPU 与分布式训练。1.0 增加 JIT、TorchScript 和 C++ 前端相关能力。 [PyTorch 论文](https://arxiv.org/abs/1912.01703)、[1.0 发布记录](https://github.com/pytorch/pytorch/releases/tag/v1.0.0) |
| **JAX（2018）** | 以 Python/NumPy 风格的函数为基础，提供可组合的程序变换和加速器编译。 | 用 `grad` 求导、`vmap` 批量化、`jit` 编译，组合这些变换来写数值算法。这一层主要提供数组计算与函数变换。 [2018 年技术论文](https://research.google/pubs/compiling-machine-learning-programs-via-high-level-tracing/)、[JAX 项目仓库](https://github.com/jax-ml/jax) |

## 2. PyTorch 为什么先在科研中脱颖而出

### 写模型、训练和调试用的是同一套 Python

比如要让模型根据当前输入选择运行哪个子网络，PyTorch 可以在 `forward` 里用 Python 的 `if`。前向调用经过哪些需追踪梯度的运算，autograd 就记录哪些运算，`backward()` 再沿这条路径求梯度。研究者可以直接查看中间张量、插断点，或决定哪部分参数这一步更新。在 TF 1.x 的典型图模式下，依赖运行时张量值的分支可以用 `tf.cond` 表达，先把分支定义进图，再由执行器根据输入决定走哪条。这里的差别在于模型逻辑、调试工具和实际执行如何衔接。 [PyTorch 论文 §4](https://proceedings.neurips.cc/paper_files/paper/2019/file/bdbca288fee7f92f2bfa9f7012727740-Paper.pdf)、[TensorFlow 的 `tf.cond` 文档](https://www.tensorflow.org/api_docs/python/tf/cond)

这个设计影响的是整个实验。PyTorch 原始论文用 GAN 举例，训练循环先更新判别器，再更新生成器，并用 `detach()` 控制更新判别器时的梯度传播。这样的操作可以写在训练循环里，和数据读取、损失计算、调试代码一起改。OpenAI 在 2020 年宣布把 PyTorch 作为主要框架，并报告其生成建模项目的想法迭代周期由数周缩短到数天。这是采用方对一个工作场景的自报，描述的是研发迭代时间。 [PyTorch 论文示例 2](https://proceedings.neurips.cc/paper_files/paper/2019/file/bdbca288fee7f92f2bfa9f7012727740-Paper.pdf)、[OpenAI 迁移公告](https://openai.com/index/openai-pytorch/)

### Python 容易改，底层也能支撑规模化

张量算子、常用梯度公式和求导引擎由原生后端承担，计算密集的工作可交给 GPU。用户保留自定义层、训练循环和求导规则的能力。逐算子执行仍有调度成本，特别是大量小算子时，编译和算子融合可以提供优化空间。PyTorch 的价值在于常见实验在 eager 模式就有可用的性能，新模型可以先调通，再针对瓶颈优化。原始论文比较的是特定模型和硬件配置下的表现。 [PyTorch 论文 §5—6](https://proceedings.neurips.cc/paper_files/paper/2019/file/bdbca288fee7f92f2bfa9f7012727740-Paper.pdf)

### 已有实现和权重影响下一次选型

Chainer 和 DyNet 已经证明了动态建图的价值。PyTorch 的增长还发生在可复用代码越来越多的时候。FAIR 在 2019 年用 PyTorch 重写并发布 Detectron2，用户可以直接改现有检测、分割实现。Hugging Face 的 Transformers 把不同预训练模型纳入统一 API，当时同时提供 PyTorch 和 TensorFlow 支持。2019 年 12 月，Chainer 的开发方 Preferred Networks 宣布将主要研发平台迁到 PyTorch，并把吸收最新研究、复用已有资产以及让原型走向生产列为理由。由这些案例可以推断，选择一个框架时，能直接接上的代码和权重会影响后续研发成本。 [Detectron 项目回顾](https://ai.meta.com/blog/detectron-everingham-prize/)、[Transformers 论文](https://aclanthology.org/2020.emnlp-demos.6/)、[Preferred Networks 迁移公告](https://www.preferred.jp/en/news/pr20191205)

## 3. 采用拐点与后续演进

Horace He 对会议论文正文做的统计显示，若干会议中 PyTorch 在 2018 年的命中数还落后，到了 2019 年已领先。下表摘录原调查的计数。主图的统计口径排除了同时提及两者的论文，以及有 Google 或 Facebook 作者的论文。数据描述的是按框架名称筛选出的论文趋势，对所有论文或生产部署市场的占比没有直接估计。 [原始统计与方法](https://thegradient.pub/state-of-ml-frameworks-2019-pytorch-dominates-research-tensorflow-dominates-industry/)、[统计项目仓库](https://github.com/Chillee/pytorch-vs-tensorflow)

| 会议 | PyTorch 2018 → 2019 | TensorFlow 2018 → 2019 |
| --- | ---: | ---: |
| CVPR | 82 → 280 | 116 → 125 |
| ACL | 26 → 103 | 34 → 33 |
| ICLR | 24 → 70 | 54 → 53 |
| ICML | 23 → 69 | 40 → 53 |

**生产部署有自己的时间线。** TensorFlow 在 2017 年已有 TensorFlow Serving，能加载和切换模型版本并对外提供推理服务，TensorFlow Lite 则面向移动端部署。2018 年 12 月，PyTorch 1.0 发布，合流 Caffe2 的生产部署相关能力，并提供 TorchScript 和 C++ 路径。2019 年 9 月，TensorFlow 2.0 把 eager 设为默认，并保留 `tf.function` 图执行路径。两个项目都逐渐提供了交互开发和图执行，默认工作流在早期分化最明显。 [TensorFlow Serving 论文](https://research.google/pubs/tensorflow-serving-flexible-high-performance-ml-serving/)、[PyTorch 1.0 发布记录](https://github.com/pytorch/pytorch/releases/tag/v1.0.0)、[Caffe2 合流说明](https://engineering.fb.com/2018/12/05/ai-research/fair-fifth-anniversary/)、[TF 2.0 发布](https://github.com/tensorflow/tensorflow/releases/tag/v2.0.0)

**规模化训练和编译让优势延续。** 2019 年，NVIDIA 的 Megatron-LM 在 PyTorch 上实现了大模型的层内模型并行，将部分层的张量计算拆到多块 GPU 上。到 2020 年，PyTorch 的 DDP 已经能把梯度分桶，让反向计算与跨设备通信重叠。2023 年 PyTorch 2.0 引入 `torch.compile`，让用户在保留 eager 开发方式的基础上选择编译优化。这些里程碑说明 PyTorch 后来能覆盖更大的训练和优化场景。2023 年的编译能力属于科研采用拐点之后的发展。 [Megatron-LM 论文](https://arxiv.org/abs/1909.08053)、[PyTorch DDP 论文](https://arxiv.org/abs/2006.15704)、[PyTorch 2.0 发布](https://pytorch.org/blog/pytorch-2-0-release/)

## 4. 追问记录

### 2026-11-17｜现在是不是只有 PyTorch 还火，其他框架都退去了

对照第 3 节的采用趋势，**PyTorch 是开源大模型开发的主要入口，其他框架的活跃度随场景变化。** Hugging Face 的 Transformers v5 将 PyTorch 定为唯一直接支持的模型后端，移除了原生 TensorFlow 和 Flax 支持，同时继续和 JAX 生态合作维持模型兼容。这是一个广泛使用的模型库的产品选择。 [Transformers v5 公告](https://huggingface.co/blog/transformers-v5)、[v5 迁移指南](https://github.com/huggingface/transformers/blob/main/MIGRATION_GUIDE_V5.md)

| 项目 | 现在还有什么活跃工作 |
| --- | --- |
| **JAX** | 仍在发布新版本，在部分前沿大模型训练中有实际采用。Google DeepMind 的模型卡明确写明 Gemini 3 Flash 使用 JAX 和 ML Pathways 在 TPU 上训练。 [JAX 发布日志](https://docs.jax.dev/en/latest/changelog.html)、[Gemini 3 Flash 模型卡](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-3-Flash-Model-Card.pdf) |
| **TensorFlow / Keras** | TensorFlow 在 2026 年发布了 2.21，继续服务生产场景。Google 将端侧推理的开发重心转到 LiteRT。Keras 3 作为高层 API 继续演进，可使用 TensorFlow、JAX 或 PyTorch 后端。 [TensorFlow 2.21 公告](https://developers.googleblog.com/whats-new-in-tensorflow-221/)、[Keras 官方入门文档](https://keras.io/getting_started/) |
| **PaddlePaddle** | 框架和应用工具仍在发布，PaddleOCR 是文档解析、OCR 方向的活跃例子。 [PaddlePaddle 发布记录](https://github.com/PaddlePaddle/Paddle/releases)、[PaddleOCR 发布记录](https://github.com/PaddlePaddle/PaddleOCR/releases) |
| **Chainer、MXNet、Caffe2** | Chainer 转入维护，MXNet 于 2023 年退役并转入 Apache Attic，Caffe2 的相关能力在 2018 年随 PyTorch 1.0 合流。 [Chainer 公告](https://chainer.org/announcement/2019/12/05/released-v7.html)、[Apache Attic](https://attic.apache.org/projects/mxnet.html)、[PyTorch 1.0 合流说明](https://engineering.fb.com/2018/05/02/ai-research/announcing-pytorch-1-0-for-both-research-and-production/) |

组织层面的使用更分散。Linux Foundation 2025 年的一项调查中，154 名参与定制 AI 方案开发的受访者回答了组织使用哪些开源 AI 开发与部署工具，71% 选了 PyTorch，55% 选了 TensorFlow/Keras，6% 选了 JAX。题目允许多选，调查把 TensorFlow 与 Keras 合并统计，数字衡量该样本的工具采用。 [Linux Foundation 调查，第 20 页](https://www.linuxfoundation.org/hubfs/Research%20Reports/lfr_sovereign_ai25_082525a.pdf)

训练框架和部署引擎也可以分别选择。例如，用 PyTorch 完成开发和训练后，可以用 vLLM 提供在线推理，或将兼容模型转换为 GGUF 后用 llama.cpp 在本地运行。PyTorch 在模型开发中的普及可以与多种推理引擎并存。 [vLLM 项目说明](https://github.com/vllm-project/vllm)、[llama.cpp 项目说明](https://github.com/ggml-org/llama.cpp)

### 2026-11-17｜深度学习框架的演进对 RSI 框架有什么启发

对照第 2 节，PyTorch 带来的用户价值是缩短从修改想法到获得实验结果的时间。把这个判断迁到 RSI，建议首先缩短**从看到失败，到验证一次具体改动，再让下一轮加载这个版本**的时间。入口可以从接入已有 Agent 开始，用户提供父代、可改范围、任务和评分方式，就能试一个手写补丁或 Agent 生成的补丁。 [PyTorch 原始论文](https://arxiv.org/abs/1912.01703)、[OpenAI 采用公告](https://openai.com/index/openai-pytorch/)、[现有 RSI 框架设计](../RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/RSI%20%E6%A1%86%E6%9E%B6%E8%AE%BE%E8%AE%A1.md)

1. **让实验闭环里的每一步可单独调用。** 跑一个用例、看一次工具轨迹、改一份 Harness、对比父子版本，都可用同一套接口完成。用户可以从人工试改开始，之后接入 Meta Agent 执行相同步骤。常见流程可提供开箱即用的配置，研究者仍能自行写搜索和训练循环。
2. **优先稳定候选、执行证据和晋升的接口。** 框架统一记录实际加载的版本、可改范围、每次执行、原始轨迹、评测条件和父子回执。优化插件负责生成候选，评测器负责验证，晋升策略负责决定能否成为下一轮父代。多轮反复使用的晋升集会参与搜索，最终效果可另用一批未参与选版的用例衡量。 [现有协同优化方案，第 4、5、7 节](../RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/%E6%96%B9%E6%A1%88%E8%AE%BE%E8%AE%A1.md)
3. **让用户拿到可接着做的东西。** 可复用的示例应包含可加载的 Agent/Harness 版本、补丁、评测配置和复跑方法，同时保留一次拒绝案例的逐题证据。Caffe 的 Model Zoo 让用户可以直接从可用模型开始，RSI 的对应做法是让别人能接着复跑、换策略、沿候选版本继续试。 [Caffe Model Zoo](https://caffe.berkeleyvision.org/model_zoo.html)

建议在已有的占位插件验收之外，加一个真实的首版用例。选一个已有 Agent、固定模型和一套可客观评分的任务，只开放 Harness 的一处改动。例如修改工具超时处理，在同批用例上比较目标问题、其他用例回归及耗时，产生能追溯到逐题轨迹的接受或拒绝结果。再换一个 Agent 或评测器，观察需要补多少适配代码。可记录从接入到首次可信对照的耗时，以及一次修改后到拿到回执的耗时。这个例子是建议的验收场景，本次未运行。 [现有方案验收范围](../RSI%20%E5%8D%8F%E5%90%8C%E4%BC%98%E5%8C%96%E6%A1%86%E6%9E%B6/%E6%96%B9%E6%A1%88%E8%AE%BE%E8%AE%A1.md)
