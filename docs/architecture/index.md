# 计算机组成原理

<p class="study-intro">按 Patterson 和 Hennessy 的 RISC-V 第 2 版读六章。从一句程序开始，看指令怎样进入处理器，电路怎样运算，数据怎样搬运，最后把一份工作分给多个核心或多台机器。</p>

[按教材节号找笔记](book-guide.md) · [教材版本、图号与讲义对照](sources.md)

## 核心主线（8 篇，约 78 小时）

初学者从这八篇起步。读正文和图表后做章末自测，遇到流水线或地址翻译就先按图跟踪数据与控制信号。第 2–4 章以 RV64I 为主，涉及扩展或特定芯片的地方会注明条件。

| 章节 | 建议学时 |
| --- | ---: |
| [1 抽象与性能](ch01-abstraction-performance.md) | 8 h |
| [2 RISC-V 指令和编码](ch02-riscv-isa.md) | 10 h |
| [2 汇编程序、调用与栈](ch02b-assembly-programs.md) | 8 h |
| [3 计算机中的算术](ch03-arithmetic.md) | 9 h |
| [4 单周期处理器](ch04-processor.md) | 10 h |
| [4 流水线与冒险](ch04b-pipeline.md) | 11 h |
| [5 存储层次与 Cache](ch05-memory-hierarchy.md) | 12 h |
| [6 并行处理器](ch06-parallel.md) | 10 h |

## 教材专题补读（10 篇，约 63 小时）

主线小节末尾给出对应补读，补读页首可以回到先修位置。附录 A、C 也可在读单周期处理器时查阅；附录 B 的计算模型在 GPU 篇，附录 D 的指令集在比较篇。

| 专题 | 建议学时 |
| --- | ---: |
| [1 整台机器、制造与实测](book01-machine-cost.md) | 5 h |
| [2 同步、链接与完整程序](book02-c-system.md) | 7 h |
| [2 指令集比较和 C 矩阵乘法](book02-isa-comparison.md) | 6 h |
| [3 乘除器、浮点通路与向量](book03-arithmetic-hardware.md) | 6 h |
| [4 多周期、异常与指令级并行](book04-control-and-ilp.md) | 7 h |
| [附录 A、C 逻辑门、ALU 与控制](book04-logic-appendix.md) | 6 h |
| [5 缓存控制、性能与复用](book05-cache-performance.md) | 7 h |
| [5 虚拟机、虚拟内存与可靠存储](book05-virtual-and-reliable.md) | 7 h |
| [6 GPU 的线程、存储与数据流](book06-gpu-dataflow.md) | 6 h |
| [6 多核、集群与性能扩展](book06-cluster-and-scaling.md) | 6 h |

## 同一个程序，换几个角度看

教材让[矩阵乘法](ch01-abstraction-performance.md#matrix-multiply-throughline)贯穿六章。可以先看[矩阵循环怎样维护地址和部分和](book02-isa-comparison.md#matrix-in-c)，再看向量运算怎样让多条通道一起算，流水线怎样利用多串独立累加。最后读[缓存分块](book05-cache-performance.md#cache-blocking)和[多线程分块](book06-cluster-and-scaling.md#threaded-matmul)。一直算的是同一类结果，改动分别发生在编译、指令、处理器和存储系统里。

[中英术语表](glossary.md)适合查缩写，[原理速查](cheatsheet.md)适合复盘步骤。想亲手更新几行缓存，再打开[离线 Cache 实验](practice.md)。讲义用来补图或核对符号，整套笔记沿教材组织。
