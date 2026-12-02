# 计算机组成原理

<p class="study-intro">按 Patterson 和 Hennessy 的 RISC-V 第 2 版读六章。从一句程序开始，看指令怎样进入处理器，电路怎样运算，数据怎样搬运，最后把一份工作分给多个核心或多台机器。</p>

[按教材节号找笔记](book-guide.md) · [教材版本、图号与讲义对照](sources.md)

## 顺着教材读

同一章有时分成几页。下表是各页的入口，按节次往下读可用[教材逐节对照](book-guide.md)。第一遍读正文和图表，理解了再做章末自测。遇到流水线或地址翻译，先对着表数一遍数据和信号，再回头看公式。段尾角标可以查纸页或电子附页。

| 教材章节 | 站内阅读顺序 | 建议学时 |
| --- | --- | ---: |
| **1 计算机抽象与技术** | [抽象与性能](ch01-abstraction-performance.md) → [整台机器、制造与实测](book01-machine-cost.md) | 13 h |
| **2 指令与程序** | [RISC-V 指令与编码](ch02-riscv-isa.md) → [汇编、调用与栈](ch02b-assembly-programs.md) → [同步、链接与完整排序](book02-c-system.md) → [指令集比较和 C 矩阵乘法](book02-isa-comparison.md) | 31 h |
| **3 计算机算术** | [整数与浮点](ch03-arithmetic.md) → [乘除器、浮点数据通路和向量](book03-arithmetic-hardware.md) | 15 h |
| **4 处理器** | [单周期](ch04-processor.md) → [流水线与冒险](ch04b-pipeline.md) → [多周期、异常与并行发射](book04-control-and-ilp.md) | 28 h |
| **5 存储层次** | [地址与 Cache](ch05-memory-hierarchy.md) → [缓存控制、性能与复用](book05-cache-performance.md) → [虚拟机、虚拟内存与可靠存储](book05-virtual-and-reliable.md) | 26 h |
| **6 并行处理器** | [并行基础](ch06-parallel.md) → [GPU 的线程、存储与数据流](book06-gpu-dataflow.md) → [多核、集群与性能扩展](book06-cluster-and-scaling.md) | 22 h |
| **附录 A、C** | [从逻辑门、ALU 到有限状态机与微程序](book04-logic-appendix.md)，可在第 4 章前查阅。附录 B 的计算模型融入 GPU 篇，附录 D 的常见比较融入指令集篇。 | 6 h |

整条路线约 **141 小时**，可按已有基础跳过熟悉的部分。第 2–4 章的机器例子以 RV64I 为主，使用扩展、其他指令集或特定芯片时会交代条件。

## 同一个程序，换几个角度看

教材让[矩阵乘法](ch01-abstraction-performance.md#matrix-multiply-throughline)贯穿六章。可以先看[矩阵循环怎样维护地址和部分和](book02-isa-comparison.md#matrix-in-c)，再看向量运算怎样让多条通道一起算，流水线怎样利用多串独立累加。最后读[缓存分块](book05-cache-performance.md#cache-blocking)和[多线程分块](book06-cluster-and-scaling.md#threaded-matmul)。一直算的是同一类结果，改动分别发生在编译、指令、处理器和存储系统里。

[中英术语表](glossary.md)适合查缩写，[原理速查](cheatsheet.md)适合复盘步骤。想亲手更新几行缓存，再打开[离线 Cache 实验](practice.md)。讲义用来补图或核对符号，整套笔记沿教材组织。
