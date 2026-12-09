# 课程自学笔记

<p class="study-intro">六门课都从基础讲起。每章都有知识图、逐步例题和可折叠的自测答案。</p>

## 选一门课

<div class="study-course-list" markdown>

- **[计算机网络](networks/index.md)** <span class="study-course-meta">9 章 · 50 小时</span>

    从分层与链路开始，练习路由、子网、TCP 和应用协议。

- **[编译原理](compilers/index.md)** <span class="study-course-meta">12 章 · 45 小时</span>

    从文法和自动机开始，沿词法、语法、翻译走到生成代码。

- **[数据库系统](databases/index.md)** <span class="study-course-meta">9 章 · 44 小时</span>

    用选课数据练查询、关系设计、恢复与并发。

- **[机器学习](ml/index.md)** <span class="study-course-meta">12 讲 · 60.5 小时</span>

    从向量和评估开始，手算分类、聚类、强化学习与反向传播。

- **[操作系统](os/index.md)** <span class="study-course-meta">课外自学 · 15 章</span>

    跟着一次程序启动，学进程、线程、内存和文件怎么工作。

- **[计算机组成原理](architecture/index.md)** <span class="study-course-meta">课外自学 · 6 章</span>

    跟着一条 RISC-V 指令，走过运算、流水线、缓存和多核。

</div>

## 阅读与自测

| 课程 | 可以动手读的图 |
| --- | --- |
| 计算机网络 | [逐步选最短路](networks/ch05-network-layer.md#dijkstra-route) · [分开发送和传播时延](networks/ch01-introduction.md#link-delay) · [滑动 TCP 窗口](networks/ch06-transport-layer.md#tcp-window-scale) · [对照线路编码波形](networks/ch02-physical-layer.md#manchester-waveform) |
| 编译原理 | [看表达式树生成四元式](compilers/ch08-syntax-directed-translation.md#typed-expression-tree) · [逐步操作 LL(1) 分析栈](compilers/ch05-top-down-parsing.md#ll1-walkthrough) |
| 数据库系统 | [逐格追赶，判断分解是否无损](databases/ch06-relational-design-theory.md#chase-tableau) · [撤销事务，观察等待环](databases/ch09-concurrency.md#wait-cycle) |
| 机器学习 | [移动切线读聚类](ml/ch09-clustering.md#dendrogram-cut) · [旋转 PCA 投影轴](ml/ch08-dimensionality-reduction.md#pca-axis) |
| 操作系统 | [比较两条磁头路径](os/ch11-mass-storage.md#disk-head-scan) · [逐级查页表](os/ch09-main-memory.md#two-level-address) |
| 计算机组成原理 | [逐拍跟踪流水线前递](architecture/ch04b-pipeline.md#pipeline-hazard) · [改变块长，比较 Cache 缺失](architecture/practice.md#cache-controls) |

1. 双击构建后的 `site/index.html`，保留整个 `site` 目录。浏览器可以离线搜索、看公式和图、切换深浅色。
2. 从课程路线选章节。桌面端可用页眉按钮分别收起或展开课程目录和本页目录。章首可展开例题解答或前往自测。
3. 完成课程后，用术语表查概念、用速查页默写公式。做模拟卷时按页首分值计分。
4. 计算机网络的真题按来源与证据分组。编译、数据库和机器学习的训练重点是对课程材料的推断。操作系统与计组按课外自学组织。
5. 正文含完整图表和练习数据，需要追查出处时再点小节角标。

## 全部章节建议学时

上、下篇分列。四门课内课程 **199.5 h**，另有两门课外自学。

### 计算机网络（50 h）

| 章节 | 建议学时 |
|---|---:|
| [1 引言](networks/ch01-introduction.md) | 4 h |
| [2 物理层](networks/ch02-physical-layer.md) | 5 h |
| [3 数据链路层](networks/ch03-data-link-layer.md) | 6 h |
| [4 MAC 子层](networks/ch04-mac.md) | 7 h |
| [5 网络层（上）](networks/ch05-network-layer.md) | 5.5 h |
| [5 网络层（下）](networks/ch05b-routing-ipv6.md) | 3.5 h |
| [6 传输层](networks/ch06-transport-layer.md) | 7 h |
| [7 应用层](networks/ch07-application-layer.md) | 6 h |
| [8 网络安全](networks/ch08-network-security.md) | 3 h |
| [9 新型网络与技术](networks/ch09-modern-networks.md) | 3 h |

### 编译原理（45 h）

| 章节 | 建议学时 |
|---|---:|
| [1 引论](compilers/ch01-introduction.md) | 2 h |
| [2 形式语言概论](compilers/ch02-formal-languages.md) | 4 h |
| [3 有穷自动机](compilers/ch03-finite-automata.md) | 5 h |
| [4 词法分析](compilers/ch04-lexical-analysis.md) | 2.5 h |
| [5 自上而下语法分析](compilers/ch05-top-down-parsing.md) | 5 h |
| [6 自下而上语法分析](compilers/ch06-bottom-up-parsing.md) | 2.5 h |
| [7 LR 分析（上）](compilers/ch07-lr-parsing.md) | 3.5 h |
| [7 LR 分析（下）](compilers/ch07b-lr1-lalr.md) | 3.5 h |
| [8 语法制导翻译法](compilers/ch08-syntax-directed-translation.md) | 6 h |
| [9 运行阶段存储](compilers/ch09-runtime-storage.md) | 3 h |
| [10 符号表](compilers/ch10-symbol-tables.md) | 2 h |
| [11 代码优化](compilers/ch11-code-optimization.md) | 3 h |
| [12 目标代码生成](compilers/ch12-code-generation.md) | 3 h |

### 数据库系统（44 h）

| 章节 | 建议学时 |
|---|---:|
| [1 绪论](databases/ch01-introduction.md) | 3 h |
| [2 关系模型](databases/ch02-relational-model.md) | 5 h |
| [3 SQL 上篇](databases/ch03-sql.md) | 5 h |
| [3 SQL 下篇](databases/ch03b-sql-updates-views.md) | 3 h |
| [4 数据库安全性](databases/ch04-security.md) | 3 h |
| [5 数据库完整性](databases/ch05-integrity.md) | 4 h |
| [6 关系数据理论](databases/ch06-relational-design-theory.md) | 7 h |
| [7 数据库设计](databases/ch07-database-design.md) | 5 h |
| [8 数据库恢复技术](databases/ch08-recovery.md) | 4 h |
| [9 并发控制](databases/ch09-concurrency.md) | 5 h |

### 机器学习（60.5 h）

| 章节 | 建议学时 |
|---|---:|
| [0 数学基础提要](ml/ch00-math-foundations.md) | 4 h |
| [1 概论](ml/ch01-introduction.md) | 2 h |
| [2 模型评估与选择](ml/ch02-model-evaluation.md) | 5 h |
| [3 线性模型](ml/ch03-linear-models.md) | 6 h |
| [4 贝叶斯分类器](ml/ch04-bayesian-classifiers.md) | 5 h |
| [5 支持向量机](ml/ch05-support-vector-machines.md) | 5 h |
| [6 决策树](ml/ch06-decision-trees.md) | 5 h |
| [7 集成学习](ml/ch07-ensemble-learning.md) | 4 h |
| [8 降维与度量学习](ml/ch08-dimensionality-reduction.md) | 5 h |
| [9 聚类](ml/ch09-clustering.md) | 6 h |
| [10 强化学习](ml/ch10-reinforcement-learning.md) | 5.5 h |
| [11 神经网络](ml/ch11-neural-networks.md) | 8 h |

### 操作系统（课外自学，73 h）

| 章节 | 建议学时 |
|---|---:|
| [1 导论](os/ch01-introduction.md) | 3.5 h |
| [2 操作系统结构](os/ch02-os-structure.md) | 4 h |
| [3 进程](os/ch03-processes.md) | 5.5 h |
| [4 线程](os/ch04-threads.md) | 4.5 h |
| [5 CPU 调度](os/ch05-cpu-scheduling.md) | 6 h |
| [6 同步工具](os/ch06-sync-tools.md) | 6 h |
| [7 同步实例](os/ch07-sync-examples.md) | 5 h |
| [8 死锁](os/ch08-deadlocks.md) | 5 h |
| [9 主存管理](os/ch09-main-memory.md) | 6 h |
| [10 虚拟内存](os/ch10-virtual-memory.md) | 6 h |
| [11 大容量存储](os/ch11-mass-storage.md) | 4 h |
| [12 I/O 系统](os/ch12-io-systems.md) | 4.5 h |
| [13 文件系统接口](os/ch13-file-interface.md) | 4.5 h |
| [14 文件系统实现](os/ch14-file-implementation.md) | 5 h |
| [15 文件系统内部](os/ch15-file-internals.md) | 3.5 h |

### 计算机组成原理（课外自学）

第一遍沿 **核心主线 8 篇，约 78 h** 理解一条指令怎样执行。读完对应小节后，再按兴趣选读 **教材专题补读 10 篇，约 63 h**。[课程路线](architecture/index.md)标出了两条线的衔接，[教材逐节对照](architecture/book-guide.md)可按 RISC-V 第 2 版节号定位。

#### 核心主线

| 章节 | 建议学时 |
| --- | ---: |
| [1 抽象与性能](architecture/ch01-abstraction-performance.md) | 8 h |
| [2 RISC-V 指令和编码](architecture/ch02-riscv-isa.md) | 10 h |
| [2 汇编程序、调用与栈](architecture/ch02b-assembly-programs.md) | 8 h |
| [3 计算机中的算术](architecture/ch03-arithmetic.md) | 9 h |
| [4 单周期处理器](architecture/ch04-processor.md) | 10 h |
| [4 流水线与冒险](architecture/ch04b-pipeline.md) | 11 h |
| [5 存储层次与 Cache](architecture/ch05-memory-hierarchy.md) | 12 h |
| [6 并行处理器](architecture/ch06-parallel.md) | 10 h |

#### 教材专题补读

| 专题 | 建议学时 |
| --- | ---: |
| [1 整台机器、制造与实测](architecture/book01-machine-cost.md) | 5 h |
| [2 同步、链接与完整程序](architecture/book02-c-system.md) | 7 h |
| [2 指令集比较和 C 矩阵乘法](architecture/book02-isa-comparison.md) | 6 h |
| [3 乘除器、浮点通路与向量](architecture/book03-arithmetic-hardware.md) | 6 h |
| [4 多周期、异常与指令级并行](architecture/book04-control-and-ilp.md) | 7 h |
| [附录 A、C 逻辑门、ALU 与控制](architecture/book04-logic-appendix.md) | 6 h |
| [5 缓存控制、性能与复用](architecture/book05-cache-performance.md) | 7 h |
| [5 虚拟机、虚拟内存与可靠存储](architecture/book05-virtual-and-reliable.md) | 7 h |
| [6 GPU 的线程、存储与数据流](architecture/book06-gpu-dataflow.md) | 6 h |
| [6 多核、集群与性能扩展](architecture/book06-cluster-and-scaling.md) | 6 h |
