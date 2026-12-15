# 课程自学笔记

<p class="study-intro">第一次学，先挑一门课，跟着一道题把过程走完。回来复习，可以直接去<a href="#first-pass">第一轮练习</a>、<a href="#_3">动手读图</a>或<a href="#_4">查各章学时</a>。</p>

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

## 第一轮，做到哪一步可以往下读 { #first-pass }

先挑一个能在纸上做完的任务。把例题的解答收起来，写下第一步，再展开核对。能继续算，就少看一行提示。卡住了，记下自己从哪一行开始看不懂，下次回来从那里接着做。

| 课内课程 | 第一次动笔 | 合上笔记，试着解释 |
| --- | --- | --- |
| 计算机网络 | [拆开一次传输的两段时间](networks/ch01-introduction.md#link-delay)，先改发送速率，再改距离 | 为什么换一条更长的线，发送端把最后一个比特送上线路的时刻可以不变？ |
| 编译原理 | [跟踪一条赋值语句](compilers/ch01-introduction.md#12)，圈出常数 60 在每一步的去向 | 属性字里写的是 4，编译器怎么找回 60？ |
| 数据库系统 | [画出两个柜台各卖一张票的过程](databases/ch09-concurrency.md#91)，把库内余票和柜台读到的余票分两列写 | 哪一步让两笔交易只扣了一张票？换成你来加锁，最晚要从哪一步保护？ |
| 机器学习 | [试着移动直线上的解](ml/ch00-math-foundations.md#free-variable)，再给[邮件分类](ml/ch01-introduction.md#12) | 两个未知数为什么只用一个滑块？调阈值时看过的邮件为什么不能再当独立测试样本？ |

这是四个试读入口。做完一题就能看出，接下来需要从基础定义读起，还是可以去相应章节做变式。进入章末自测后，先点“展开全部题面”，遇到引用的例题可以就地回看。答完一题再对一题，隔一段时间重做昨天写错的那一步。

## 阅读与自测 { #_3 }

课内章节开头有“图解目录”。展开后可以按缩略图找回刚才的例子。点原图或“查看大图”后，再点图中某处放大细节。按 Esc 或点“关闭大图”回到原文。第一次读时，可以在下表挑一个实验，先猜下一步会变什么，再动手核对。

| 课程 | 可以动手读的图 |
| --- | --- |
| 计算机网络 | [分开发送和传播时延](networks/ch01-introduction.md#link-delay) · [对照线路编码波形](networks/ch02-physical-layer.md#manchester-waveform) · [同一帧丢失，谁要重传](networks/ch03-data-link-layer.md#net03-retries) · [逐步选最短路](networks/ch05-network-layer.md#dijkstra-route) · [改变 BGP 出口偏好](networks/ch05b-routing-ipv6.md#bgp-preference) · [滑动 TCP 窗口](networks/ch06-transport-layer.md#tcp-window-scale) |
| 编译原理 | [逐步操作 LL(1) 分析栈](compilers/ch05-top-down-parsing.md#ll1-walkthrough) · [跟着 LR 分析栈查 ACTION 和 GOTO](compilers/ch07-lr-parsing.md#lr-walkthrough) · [看表达式树生成四元式](compilers/ch08-syntax-directed-translation.md#typed-expression-tree) · [找出第一条算错的 ACC 指令](compilers/ch12-code-generation.md#acc-repair) |
| 数据库系统 | [沿线数班级和学生](databases/ch01-introduction.md#db01-follow) · [基数要读哪一端](databases/ch07-database-design.md#db07-cardinality) · [改变必修课清单](databases/ch02-relational-model.md#db02-division) · [先筛单科还是先算均分](databases/ch03-sql.md#db03-groups) · [逐格追赶，判断分解是否无损](databases/ch06-relational-design-theory.md#chase-tableau) · [改变断电时刻](databases/ch08-recovery.md#db08-crash) · [撤销事务，观察等待环](databases/ch09-concurrency.md#wait-cycle) · [按问题找图](databases/index.md#picture-route) |
| 机器学习 | [自由变量与解空间](ml/ch00-math-foundations.md#free-variable) · [阈值怎样改变误报和漏报](ml/ch02-model-evaluation.md#ml02-threshold) · [改变斜率看残差](ml/ch03-linear-models.md#ml03-residuals) · [决策树分组](ml/ch06-decision-trees.md#shop-split) · [旋转 PCA 投影轴](ml/ch08-dimensionality-reduction.md#pca-axis) · [移动切线读聚类](ml/ch09-clustering.md#dendrogram-cut) · [两簇共享一个边界点](ml/ch09-clustering.md#ml09-border) · [Sarsa 与 Q-学习的下一步](ml/ch10-reinforcement-learning.md#ml10-step) · [比较输出和斜率](ml/ch11-neural-networks.md#sigmoid-tangent) |
| 操作系统 | [比较两条磁头路径](os/ch11-mass-storage.md#disk-head-scan) · [逐级查页表](os/ch09-main-memory.md#two-level-address) |
| 计算机组成原理 | [寄存器和 PC 各自怎么更新](architecture/ch04-processor.md#load-branch-loops) · [逐拍跟踪流水线前递](architecture/ch04b-pipeline.md#pipeline-hazard) · [缓存缺失和缺页](architecture/ch05-memory-hierarchy.md#load-cache-path) · [改变块长，比较 Cache 缺失](architecture/practice.md#cache-controls) |

1. 双击构建后的 `site/index.html`，保留整个 `site` 目录。浏览器可以离线搜索、看公式和图、切换深浅色。
2. 从课程路线选章节。桌面端可用页眉按钮分别收起或展开课程目录和本页目录。章首可展开例题解答或前往自测。
3. 完成课程后，用术语表查概念、用速查页默写公式。做模拟卷时按页首分值计分。
4. 计算机网络的真题按来源与证据分组。编译、数据库和机器学习的训练重点是对课程材料的推断。操作系统与计组按课外自学组织。
5. 正文含完整图表和练习数据，需要追查出处时再点小节角标。

## 全部章节建议学时 { #_4 }

四门课内课程合计 **199.5 小时**，含阅读、复算和自测。若打算四周读完，每天平均约需 7.1 小时。下面把上、下篇分列，操作系统与计组另计。

时间紧时，第一遍先读动机和关键例题，独立做一次同类题。能讲清理由且能算对，就标出还没读的推导，留到第二遍。等你能独立做题，再用[计网](networks/mock-exam.md)、[编译](compilers/mock-exam.md)、[数据库](databases/mock-exam.md)、[机器学习](ml/mock-exam.md)四份模拟卷查缺口。做错的题先找出漏掉的条件或算错的那一步，再回到相应小节。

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
