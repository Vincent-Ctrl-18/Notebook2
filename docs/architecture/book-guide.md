# 按教材节号找笔记

这里对应 Patterson 和 Hennessy 的《Computer Organization and Design RISC-V Edition: The Hardware/Software Interface》第 2 版。表里写的是书的节号。每一章从上往下就是阅读顺序。想只看某个主题，可以直接跳到对应的段落。教材纸页、电子附页、讲义页码及勘误另见[参考资料](sources.md)。

## 第 1 章 计算机抽象与技术

| 教材节号 | 笔记里从哪里读 |
| --- | --- |
| §1.1–1.2 计算机如何分类，常见设计思想 | [不同机器的任务](book01-machine-cost.md#classes) → [抽象与性能](ch01-abstraction-performance.md#program-to-machine) |
| §1.3–1.4 从程序到底层，主要硬件部件 | [从一行加法看软件和硬件](ch01-abstraction-performance.md#program-to-machine) → [跟着一帧图认部件](book01-machine-cost.md#frame-buffer) |
| §1.5 芯片和存储器的制造技术 | [晶圆、裸片数量和良率](book01-machine-cost.md#die-yield) |
| §1.6 为什么要一起数指令、周期和秒 | [性能公式与算例](ch01-abstraction-performance.md#cpu-time) → [测量的三个来源](book01-machine-cost.md#measurement) |
| §1.7–1.8 功耗墙与多核转向 | [从芯片功率到整机负载](book01-machine-cost.md#power) |
| §1.9 实际性能测试 | [读基准表和功率曲线](book01-machine-cost.md#benchmark) |
| §1.10 全书的矩阵乘法 | [从 Python 到向量、分块和多线程](ch01-abstraction-performance.md#matrix-multiply-throughline) |
| §1.11–1.12 常见误读与回顾 | [性能口径与章末小结](ch01-abstraction-performance.md#summary) |
| §1.13 历史电子附页 | [指标为何从测速一条指令走到测速整段程序](book01-machine-cost.md#history)。历史附页其余年表用作选读。 |
| §1.14–1.15 自学检查与习题 | [本章自测](ch01-abstraction-performance.md#self-test)，对应基本概念与计算方法。 |

## 第 2 章 指令与程序

| 教材节号 | 笔记里从哪里读 |
| --- | --- |
| §2.1–2.6 运算、寄存器、位宽、机器码、逻辑 | [RISC-V 指令与编码](ch02-riscv-isa.md#register-addresses) |
| §2.7–2.8 判断、跳转和调用函数 | [分支与寻址](ch02-riscv-isa.md#branches) → [汇编、调用与栈](ch02b-assembly-programs.md#procedure-call) |
| §2.9 字节、字符与程序输入输出 | [ASCII、UTF-8 和逐字节字符串复制](ch02-riscv-isa.md#byte-strings) |
| §2.10 大立即数和寻址 | [U 型字段、PC 相对地址、分支偏移](ch02-riscv-isa.md#upper-immediate) |
| §2.11 原子同步 | [两核更新同一个数会怎样](book02-c-system.md#atomic-update) → [锁与内存顺序](book02-c-system.md#lock-ordering) |
| §2.12 编译、汇编、链接、装载 | [目标文件与重定位](book02-c-system.md#object-and-relocation) → [程序怎样跑到 main](book02-c-system.md#program-start) |
| §2.13 完整的 C 排序 | [交换两项](book02-c-system.md#sort-swap) → [两层循环、栈与完整 RV64 汇编](book02-c-system.md#sort-translation) |
| §2.14 数组与指针 | [同一个循环怎样生成地址](book02-c-system.md#pointer-and-compiler) |
| §2.15 编译 C、解释 Java 的电子附页 | [同一段循环怎样变成字节码](book02-c-system.md#bytecode-and-jit) |
| §2.16–2.19 MIPS、Armv7、AArch64、x86 | [把相同操作写进几套指令集](book02-isa-comparison.md#mips-condition) |
| §2.20 RISC-V 其他指令和扩展 | [RV64I、可选扩展和不可以推定的能力](book02-isa-comparison.md#riscv-extensions) |
| §2.21 用 C 写矩阵乘法 | [同一份式子放进寄存器](book02-isa-comparison.md#matrix-in-c) |
| §2.22–2.23 陷阱与回顾 | [用相同工作量比较机器](book02-isa-comparison.md#isa-pitfalls) |
| §2.24 历史选读 | [几套指令集做了哪些不同取舍](book02-isa-comparison.md#isa-pitfalls)，历史附页的完整演变保留作原书选读。 |
| §2.25–2.26 自学检查与习题 | [指令自测](ch02-riscv-isa.md#self-test)和[程序自测](ch02b-assembly-programs.md#self-test)。 |

## 第 3 章 计算机算术

| 教材节号 | 笔记里从哪里读 |
| --- | --- |
| §3.1–3.2 整数加减法、补码、溢出 | [先用四位宽手算](ch03-arithmetic.md#integer-add) |
| §3.3 乘法 | [整数乘法](ch03-arithmetic.md#multiply) → [三版乘法器怎样用加法器](book03-arithmetic-hardware.md#33) |
| §3.4 除法 | [做一次恢复余数](ch03-arithmetic.md#divide) → [合并寄存器、不恢复与商位](book03-arithmetic-hardware.md#34) |
| §3.5 浮点 | [IEEE 754、特殊值、对阶](ch03-arithmetic.md#floating-point) → [加法器、乘法器和 FMA](book03-arithmetic-hardware.md#35) |
| §3.6–3.7 子字并行与 x86 向量 | [两像素分别进位](ch03-arithmetic.md#packed-arithmetic) → [向量装载与不同精度](book03-arithmetic-hardware.md#3637) |
| §3.8 向量矩阵乘法 | [四条通道怎样同时累加](book03-arithmetic-hardware.md#38) |
| §3.9–3.10 常见数值误读与回顾 | [精度、舍入与结合律](book03-arithmetic-hardware.md#39) |
| §3.11 历史选读 | [整数与浮点的硬件区别](book03-arithmetic-hardware.md#35)可作背景。原书电子资料列出的标准历史可另读。 |
| §3.12–3.13 自学检查与习题 | [位运算和浮点自测](ch03-arithmetic.md#self-test)。 |

## 第 4 章 处理器

| 教材节号 | 笔记里从哪里读 |
| --- | --- |
| §4.1–4.4 设计约定、数据通路、单周期实现 | [从取指到写回](ch04-processor.md#datapath) |
| §4.5 多周期实现 | [同一部件分拍复用](ch04-processor.md#multi-cycle) → [控制器怎样保存当前状态](book04-control-and-ilp.md#45) |
| §4.6–4.7 流水线和随指令向前走的控制信号 | [看一条 LOAD 在五级里的位置](ch04b-pipeline.md#stage-latches) |
| §4.8–4.9 数据和控制冒险 | [前递、load-use、猜错后清空](ch04b-pipeline.md#pipeline-hazards) |
| §4.10 异常 | [停止执行后，哪些结果应留下](book04-control-and-ilp.md#410) |
| §4.11 指令级并行 | [静态双发射和动态调度](book04-control-and-ilp.md#411) |
| §4.12 两颗真实处理器 | [Cortex-A53 与 i7 的不同取舍](book04-control-and-ilp.md#412-cortex-a53-core-i7-6700) |
| §4.13 为矩阵乘法展开指令 | [把独立累加放到一起](book04-control-and-ilp.md#413) |
| §4.14 硬件描述和补充流水线图 | [沿时钟边沿写 HDL](book04-control-and-ilp.md#414) → [逻辑与控制基础](book04-logic-appendix.md#truth-table) |
| §4.15–4.16 陷阱与回顾 | [读处理器图的收尾检查](book04-control-and-ilp.md#415416) |
| §4.17–4.19 历史、自查与习题 | [单周期](ch04-processor.md#self-test)和[流水线](ch04b-pipeline.md#self-test)的章末自测。硬件史作为原书选读。 |

## 第 5 章 存储层次

| 教材节号 | 笔记里从哪里读 |
| --- | --- |
| §5.1–5.3 存储技术、Cache 组织 | [地址拆分与写入策略](ch05-memory-hierarchy.md#address-fields) → [从 SRAM、DRAM 到层次设计](book05-cache-performance.md#memory-technology) |
| §5.4 Cache 性能 | [测量两级缓存](book05-cache-performance.md#cache-metrics) → [并行缺失、预取和带宽](book05-cache-performance.md#cache-parallelism) |
| §5.5 故障与可靠存储 | [MTTF、MTTR、可用性与校验](book05-virtual-and-reliable.md#dependable-storage) |
| §5.6 虚拟机 | [客户机与宿主机怎样分两次翻译地址](book05-virtual-and-reliable.md#virtual-machines) |
| §5.7 虚拟内存 | [页表和虚拟地址](book05-virtual-and-reliable.md#virtual-addresses) → [权限、TLB 和缺页](book05-virtual-and-reliable.md#translation-protection) → [换页](book05-virtual-and-reliable.md#page-replacement) |
| §5.8 统一框架 | [四个问题比较缓存和虚拟内存](book05-cache-performance.md#cache-framework) |
| §5.9 Cache 有限状态机 | [先保旧行、再填新行的状态变化](book05-cache-performance.md#cache-controller) |
| §5.10 缓存一致性 | [多核读写和 MSI](ch05-memory-hierarchy.md#coherence) |
| §5.11 RAID | [镜像、奇偶校验、降级和重建](book05-virtual-and-reliable.md#raid) |
| §5.12–5.13 控制器电子附页和真实系统 | [控制器与两种实现](book05-cache-performance.md#cache-controller) → [Arm 和 Intel 的组织差别](book05-cache-performance.md#cache-case-studies) |
| §5.14 RISC-V 系统与特殊指令 | [地址空间、ASID 和翻译同步](book05-virtual-and-reliable.md#riscv-system) |
| §5.15 矩阵乘法分块 | [按 A、B、C 的工作集计算复用](book05-cache-performance.md#cache-blocking) |
| §5.16–5.17 陷阱与回顾 | [Cache 的指标、相联和一致性](book05-cache-performance.md#cache-framework)与[存储层次小结](ch05-memory-hierarchy.md#summary)。 |
| §5.18–5.20 历史、自查和习题 | [存储层次自测](ch05-memory-hierarchy.md#self-test)和[缓存动手实验](practice.md#cache-controls)。历史器件沿革留作原书选读。 |

## 第 6 章 从个人设备到云端的并行处理器

| 教材节号 | 笔记里从哪里读 |
| --- | --- |
| §6.1–6.3 并行难点、SISD／MIMD／SIMD／SPMD | [拆一张图之前先找依赖](ch06-parallel.md#tasks) |
| §6.4 硬件多线程 | [一个线程束等待时可发别的工作](book06-gpu-dataflow.md#scheduling)，CPU 的 SMT 和同核资源冲突见[并行基础](ch06-parallel.md#smt)。 |
| §6.5 多核和共享内存 | [共享地址、同步与 NUMA](book06-cluster-and-scaling.md#shared-addresses) |
| §6.6 GPU | [从程序启动到块内协作和存储](book06-gpu-dataflow.md#host-device) |
| §6.7 领域专用计算 | [GPU 与矩阵阵列各怎么用](book06-gpu-dataflow.md#accelerators) |
| §6.8 消息传递和仓库级计算 | [交换数据边界](book06-cluster-and-scaling.md#message-passing) → [服务器如何一起服务请求](book06-cluster-and-scaling.md#warehouse) |
| §6.9–6.10 拓扑和集群网络 | [组消息、算链路与共享截面](book06-cluster-and-scaling.md#network) |
| §6.11 测试与模型 | [Roofline](ch06-parallel.md#roofline) → [强扩展和弱扩展的不同问题](book06-cluster-and-scaling.md#scaling) |
| §6.12 TPU 和 GPU 实测 | [芯片、程序和整机分别怎么比较](book06-cluster-and-scaling.md#accelerator-benchmark) |
| §6.13 多线程矩阵乘法 | [把输出矩阵分给线程](book06-cluster-and-scaling.md#threaded-matmul) |
| §6.14–6.15 陷阱与回顾 | [并行效率与串行开销](book06-cluster-and-scaling.md#scaling)和[并行基础小结](ch06-parallel.md#summary)。 |
| §6.16–6.18 历史、自查和习题 | [并行自测](ch06-parallel.md#self-test)。历史机型和原书书后题留作选读。 |

## 书后附录从哪里接上

| 附录 | 笔记里从哪里读 |
| --- | --- |
| A 数字逻辑基础 | [门、选择器、逐位 ALU、进位与时序元件](book04-logic-appendix.md#truth-table)。 |
| B 图形和计算 GPU | [启动、调度、合并访存、共享区、稀疏数据](book06-gpu-dataflow.md#host-device)。历史 GPU 图形管线与完整机型参数可接着读原书。 |
| C 控制怎样映射到硬件 | [状态机](book04-logic-appendix.md#control-fsm)和[微程序](book04-logic-appendix.md#microcode)。 |
| D 指令集综览 | [MIPS、Arm、x86 和 RV64 的同类操作](book02-isa-comparison.md#mips-condition)可作入口。VAX、IBM 360/370 等机型留在原书作为历史选读。 |

这一套笔记按独立自学安排。主要机制、成组实例和案例分析用正文展开。原书的序言、全文索引、术语索引、文献目录和原版习题可以留给后来查阅，书中各章的图号能在[资料对照](sources.md)里找到。
