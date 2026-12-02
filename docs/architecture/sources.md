---
search:
  exclude: true
---

# 计算机组成原理参考资料

正文、图和题目可以独立阅读。下面的页码供想对照原图时使用。讲义的 p. 指从封面开始数的 PDF 页序。教材的「印刷 p.」指页面上印的页码。这个 PDF 夹有电子附页，两种页码的差值会变，找教材时可先在书签里定位 § 节号。

主教材是 David A. Patterson 和 John L. Hennessy 的 *Computer Organization and Design RISC-V Edition: The Hardware/Software Interface* 第 2 版，Morgan Kaufmann，2021，ISBN 978-0-12-820331-6。教材第 1–6 章对应本课程第 1–6 章。前四章同时参照本地讲义，第 5–6 章的机制与案例主要依据同版教材。

| 对照哪一章 | 本地 PDF 讲义 | 先看教材哪个位置 |
| --- | --- | --- |
| 1 抽象与性能 | Chapter_01-RISC-V-new.pdf | §1.2 p.10 看设计思想，§1.6 p.29 看性能，§1.10 p.49 看全书的矩阵乘法主线。 |
| 2 指令和程序 | Chapter_02-RISC-V-2nd-new.pdf | §2.5 p.87 看指令字段，§2.8 p.104 看调用，§2.12 p.131 看编译、链接和装载。 |
| 3 算术 | Chapter_03-RISC-V-1.pdf | §3.2 p.190 看加减，§3.5 p.208 看浮点，§3.6 p.233 看子字并行。 |
| 4 处理器 | Chapter_04-RISC-V1.pdf | §4.3 p.261 看单条指令的数据通路，§4.7 p.296 看流水级之间传什么。 |
| 5 存储层次 | 以教材为主 | §5.3 p.398 看 Cache 基础，§5.4 p.412 看性能改进，§5.15 p.488 看矩阵分块。 |
| 6 并行处理器 | 以教材为主 | §6.3 p.527 区分并行类型，§6.6 p.542 看 GPU，§6.11 p.561 看性能模型。 |

**讲义与教材对照时容易读岔的地方**

- 第 1 章讲义 p.14 列八项设计思想，教材第 2 版 §1.2 p.10–12 列七项。讲义多列了按摩尔定律预估设计完成时的技术条件。教材在该节末解释了版次变化，也单独讨论了集成度增长放缓的影响。
- 第 2 章讲义 p.166 的栈恢复行写成了 <code>sd</code>。取回已保存的 64 位寄存器应该用 <code>ld</code>。调用点要保持栈 16 字节对齐，所以正文为五个 8 字节保存槽预留 48 字节。讲义 p.171 按 8 字节走下一个元素，教材 §2.14 印刷 p.149–150 的 <code>int</code> 按 4 字节走。
- 第 3 章讲义 p.21 把次正规数的缩放指数写成 $-\mathrm{Bias}$。与教材 §3.5 印刷 p.233 上半页核对后，正文采用 $1-\mathrm{Bias}$。单精度为 −126，因此最小正次正规数是 $2^{-149}$。讲义 p.23 的表仍可用来区分正常数、次正规数与特殊值的字段。
- 第 4 章讲义 p.42–43 在 BEQ 一行给出的操作码为 1100111。正文用分支类正确的 1100011，1100111 属于 JALR。数据通路中的控制信号名则允许随实现变化。

可选规范与教材目录： [Patterson 与 Hennessy 教材第 2 版](https://shop.elsevier.com/books/book-companion/9780128203316) · [RISC-V 非特权 ISA](https://docs.riscv.org/reference/isa/unpriv/unpriv-index.html) · [RISC-V psABI 整数调用约定](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/#_integer_calling_convention)。

延伸规范：[RISC-V 主管模式的 Sv39](https://docs.riscv.org/reference/isa/priv/supervisor.html) · [CUDA 内存访问合并](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#coalesced-access-to-global-memory)。

## 第1章 计算机抽象、部件与性能 { #ch01-abstraction-performance }

[返回本章](ch01-abstraction-performance.md)

- <span id="ch01-abstraction-performance-r1">[1]</span> 1.1 从一行加法下到机器 · 📄 课件 ch1 p.6–18
- <span id="ch01-abstraction-performance-r2">[2]</span> 1.1 从一行加法下到机器 · 📄 课件 ch1 p.23–28
- <span id="ch01-abstraction-performance-r3">[3]</span> 1.1 从一行加法下到机器 · 📘 教材 ch1 §1.2–1.3 · 印刷 p.10–15
- <span id="ch01-abstraction-performance-r4">[4]</span> 1.2 处理器、存储与设备分工 · 📄 课件 ch1 p.18–33
- <span id="ch01-abstraction-performance-r5">[5]</span> 1.3 响应时间、吞吐量与 CPU 时间 · 📄 课件 ch1 p.34–39
- <span id="ch01-abstraction-performance-r6">[6]</span> 1.4 频率、指令数、CPI 怎样一起算 · 📄 课件 ch1 p.40–48
- <span id="ch01-abstraction-performance-r7">[7]</span> 1.4 频率、指令数、CPI 怎样一起算 · 📄 课件 ch1 p.61
- <span id="ch01-abstraction-performance-r8">[8]</span> 1.5 局部优化、功耗和靠谱比较 · 📄 课件 ch1 p.49–61
- <span id="ch01-abstraction-performance-r9">[9]</span> 1.5 局部优化、功耗和靠谱比较 · 📘 教材 ch1 §1.7–1.8 · 印刷 p.40–43
- <span id="ch01-abstraction-performance-r10">[10]</span> 1.6 追踪一次真正的取指、运算和写回 · 📘 教材 ch1 §1.3–1.6
- <span id="ch01-abstraction-performance-r11">[11]</span> 1.7 比较前先统一指令、周期、时间 · 📄 课件 ch1 p.40–48
- <span id="ch01-abstraction-performance-r12">[12]</span> 1.8 用代表任务测机器，比例才有解释 · 📄 课件 ch1 p.53–56
- <span id="ch01-abstraction-performance-r13">[13]</span> 1.8 用代表任务测机器，比例才有解释 · 📘 教材 ch1 §1.9
- <span id="ch01-abstraction-performance-r14">[14]</span> 1.8 用代表任务测机器，比例才有解释 · 📘 教材 ch1 §1.10 · 印刷 p.49–50 · 图 1.20
- <span id="ch01-abstraction-performance-r15">[15]</span> 1.9 看吞吐时，把资源在时间线上排开 · 📄 课件 ch1 p.34–39
- <span id="ch01-abstraction-performance-r16">[16]</span> 1.9 看吞吐时，把资源在时间线上排开 · 📄 课件 ch1 p.51–52
- <span id="ch01-abstraction-performance-r17">[17]</span> 1.10 从裸片成本到做完一项工作的总能量 · 📄 课件 ch1 p.29–33
- <span id="ch01-abstraction-performance-r18">[18]</span> 1.10 从裸片成本到做完一项工作的总能量 · 📄 课件 ch1 p.49–52
- <span id="ch01-abstraction-performance-r19">[19]</span> 1.10 从裸片成本到做完一项工作的总能量 · 📄 课件 ch1 p.60

## 第2章 RISC-V 指令、编码与寻址 { #ch02-riscv-isa }

[返回本章](ch02-riscv-isa.md)

- <span id="ch02-riscv-isa-r1">[1]</span> 2.1 寄存器和字节地址 · 📄 课件 ch2 p.2–15
- <span id="ch02-riscv-isa-r2">[2]</span> 2.1 寄存器和字节地址 · 📘 教材 ch2 §2.3 · 印刷 p.73–77，图 2.2–2.3
- <span id="ch02-riscv-isa-r3">[3]</span> 2.2 位宽、补码和加载时的扩展 · 📄 课件 ch2 p.9–10
- <span id="ch02-riscv-isa-r4">[4]</span> 2.2 位宽、补码和加载时的扩展 · 📄 课件 ch2 p.17–27
- <span id="ch02-riscv-isa-r5">[5]</span> 2.3 怎样把汇编手工排成 32 位机器码 · 📄 课件 ch2 p.29–40
- <span id="ch02-riscv-isa-r6">[6]</span> 2.3 怎样把汇编手工排成 32 位机器码 · 📘 教材 ch2 §2.5 · 印刷 p.87–92，图 2.5
- <span id="ch02-riscv-isa-r7">[7]</span> 2.4 与、或、异或和位移怎样拆字段 · 📄 课件 ch2 p.42–52
- <span id="ch02-riscv-isa-r8">[8]</span> 2.4 与、或、异或和位移怎样拆字段 · 📘 教材 ch2 §2.6 · 印刷 p.95–97
- <span id="ch02-riscv-isa-r9">[9]</span> 2.5 分支、跳转和相对地址 · 📄 课件 ch2 p.53–60
- <span id="ch02-riscv-isa-r10">[10]</span> 2.5 分支、跳转和相对地址 · 📄 课件 ch2 p.137–147
- <span id="ch02-riscv-isa-r11">[11]</span> 2.5 分支、跳转和相对地址 · 📄 课件 ch2 p.184
- <span id="ch02-riscv-isa-r12">[12]</span> 2.6 长立即数、U 格式与 PC 相对地址 · 📘 教材 ch2 §2.5
- <span id="ch02-riscv-isa-r13">[13]</span> 2.6 长立即数、U 格式与 PC 相对地址 · 📘 教材 ch2 §2.10
- <span id="ch02-riscv-isa-r14">[14]</span> 2.7 RV64 的字运算与六位移位量 · 📘 教材 ch2 §2.6
- <span id="ch02-riscv-isa-r15">[15]</span> 2.7 RV64 的字运算与六位移位量 · 📘 教材 ch2 §2.20
- <span id="ch02-riscv-isa-r16">[16]</span> 2.8 机器字怎样接成正在执行的循环 · 📘 教材 ch2 §2.5–2.7
- <span id="ch02-riscv-isa-r17">[17]</span> 2.8 机器字怎样接成正在执行的循环 · 📘 教材 ch2 §2.10
- <span id="ch02-riscv-isa-r18">[18]</span> 2.8 机器字怎样接成正在执行的循环 · 📘 教材 ch2 §2.12
- <span id="ch02-riscv-isa-r19">[19]</span> 2.9 部分写入、加载宽度与汇编缩写 · 📘 教材 ch2 §2.3–2.5
- <span id="ch02-riscv-isa-r20">[20]</span> 2.9 部分写入、加载宽度与汇编缩写 · 📘 教材 ch2 §2.8
- <span id="ch02-riscv-isa-r21">[21]</span> 2.9 部分写入、加载宽度与汇编缩写 · 📘 教材 ch2 §2.20

## 第2章 用 RISC-V 写循环、函数和程序 { #ch02b-assembly-programs }

[返回本章](ch02b-assembly-programs.md)

- <span id="ch02b-assembly-programs-r1">[1]</span> 2b.1 从条件和循环写出一条程序路径 · 📄 课件 ch2 p.53–60
- <span id="ch02b-assembly-programs-r2">[2]</span> 2b.1 从条件和循环写出一条程序路径 · 📄 课件 ch2 p.121–128
- <span id="ch02b-assembly-programs-r3">[3]</span> 2b.1 从条件和循环写出一条程序路径 · 📄 课件 ch2 p.161–173
- <span id="ch02b-assembly-programs-r4">[4]</span> 2b.1 从条件和循环写出一条程序路径 · 📘 教材 ch2 §2.14 · 印刷 p.148–151，图 2.28
- <span id="ch02b-assembly-programs-r5">[5]</span> 2b.2 函数怎样交接参数和寄存器 · 📄 课件 ch2 p.62–85
- <span id="ch02b-assembly-programs-r6">[6]</span> 2b.2 函数怎样交接参数和寄存器 · 📄 课件 ch2 p.87–119
- <span id="ch02b-assembly-programs-r7">[7]</span> 2b.2 函数怎样交接参数和寄存器 · 📄 课件 ch2 p.166
- <span id="ch02b-assembly-programs-r8">[8]</span> 2b.2 函数怎样交接参数和寄存器 · 📘 教材 ch2 §2.8 · 印刷 p.104–113，图 2.10–2.11
- <span id="ch02b-assembly-programs-r9">[9]</span> 2b.3 大常数、PC 相对引用和原子协作 · 📄 课件 ch2 p.129–136
- <span id="ch02b-assembly-programs-r10">[10]</span> 2b.3 大常数、PC 相对引用和原子协作 · 📄 课件 ch2 p.138–147
- <span id="ch02b-assembly-programs-r11">[11]</span> 2b.3 大常数、PC 相对引用和原子协作 · 📄 课件 ch2 p.151–154
- <span id="ch02b-assembly-programs-r12">[12]</span> 2b.4 目标文件怎样变成运行的程序 · 📄 课件 ch2 p.155–160
- <span id="ch02b-assembly-programs-r13">[13]</span> 2b.4 目标文件怎样变成运行的程序 · 📘 教材 ch2 §2.12 · 印刷 p.131–138，图 2.20–2.21

## 第3章 计算机里的加减、乘除与浮点 { #ch03-arithmetic }

[返回本章](ch03-arithmetic.md)

- <span id="ch03-arithmetic-r1">[1]</span> 3.1 加法器怎样认识进位与溢出 · 📄 课件 ch3 p.2–4
- <span id="ch03-arithmetic-r2">[2]</span> 3.1 加法器怎样认识进位与溢出 · 📘 教材 ch3 §3.2
- <span id="ch03-arithmetic-r3">[3]</span> 3.2 乘法把二进制长乘变成移位与累加 · 📄 课件 ch3 p.5–9
- <span id="ch03-arithmetic-r4">[4]</span> 3.2 乘法把二进制长乘变成移位与累加 · 📘 教材 ch3 §3.3
- <span id="ch03-arithmetic-r5">[5]</span> 3.3 除法怎样逐步选出商位 · 📘 教材 ch3 §3.4
- <span id="ch03-arithmetic-r6">[6]</span> 3.4 浮点字段怎样表示很大和很小的数 · 📄 课件 ch3 p.10–23
- <span id="ch03-arithmetic-r7">[7]</span> 3.4 浮点字段怎样表示很大和很小的数 · 📘 教材 ch3 §3.5 · 印刷 p.232–233
- <span id="ch03-arithmetic-r8">[8]</span> 3.5 浮点加法为什么需要对阶和舍入 · 📄 课件 ch3 p.24–27
- <span id="ch03-arithmetic-r9">[9]</span> 3.5 浮点加法为什么需要对阶和舍入 · 📘 教材 ch3 §3.5
- <span id="ch03-arithmetic-r10">[10]</span> 3.6 一个加法器为什么能同时处理几个像素 · 📘 教材 ch3 §3.2 · 印刷 p.193
- <span id="ch03-arithmetic-r11">[11]</span> 3.6 一个加法器为什么能同时处理几个像素 · 📘 教材 ch3 §3.6–3.7 · 印刷 p.233–234

## 第4章 处理器（上）｜一条指令怎样穿过电路 { #ch04-processor }

[返回本章](ch04-processor.md)

- <span id="ch04-processor-r1">[1]</span> 4.1 运算信号一直在变，结果何时记住 · 📄 课件 ch4 p.4–12
- <span id="ch04-processor-r2">[2]</span> 4.2 给数据一条路，给控制器一个开关 · 📄 课件 ch4 p.13–30
- <span id="ch04-processor-r3">[3]</span> 4.2 给数据一条路，给控制器一个开关 · 📘 教材 ch4 §4.3 · 印刷 p.266–268，图 4.9–4.11
- <span id="ch04-processor-r4">[4]</span> 4.3 加载、存储与分支要打开哪些开关 · 📄 课件 ch4 p.31–42
- <span id="ch04-processor-r5">[5]</span> 4.3 加载、存储与分支要打开哪些开关 · 📄 课件 ch4 p.42–43 · BEQ opcode 勘误
- <span id="ch04-processor-r6">[6]</span> 4.3 加载、存储与分支要打开哪些开关 · 📘 教材 ch4 §4.4 · 印刷 p.275–281，图 4.19–4.26
- <span id="ch04-processor-r7">[7]</span> 4.4 为什么快指令也得等满一整拍 · 📄 课件 ch4 p.44 · 单周期加载路径
- <span id="ch04-processor-r8">[8]</span> 4.4 为什么快指令也得等满一整拍 · 📘 教材 ch4 §4.4–4.5 · 印刷 p.282、电子补页 282.e1–e4、282.e9–e11

## 第4章 处理器（下）｜流水线与冒险 { #ch04b-pipeline }

[返回本章](ch04b-pipeline.md)

- <span id="ch04b-pipeline-r1">[1]</span> 4.6 流水线让谁更快 · 📄 课件 ch4 p.44–50
- <span id="ch04b-pipeline-r2">[2]</span> 4.6 流水线让谁更快 · 📄 课件 ch4 p.75–76、83–87 · 写回编号与分级控制
- <span id="ch04b-pipeline-r3">[3]</span> 4.6 流水线让谁更快 · 📘 教材 ch4 §4.7 · 印刷 p.305–312，图 4.43、4.48–4.51
- <span id="ch04b-pipeline-r4">[4]</span> 4.7 在表上找结构冲突和数据依赖 · 📄 课件 ch4 p.66–116
- <span id="ch04b-pipeline-r5">[5]</span> 4.7 在表上找结构冲突和数据依赖 · 📘 教材 ch4 §4.8 · 印刷 p.319–325，前递选择、停顿和存储末级旁路
- <span id="ch04b-pipeline-r6">[6]</span> 4.8 分支猜错要撤掉哪几步 · 📄 课件 ch4 p.117–144
- <span id="ch04b-pipeline-r7">[7]</span> 4.8 分支猜错要撤掉哪几步 · 📄 课件 ch4 p.118–121 · MEM 与 ID 的分支决定
- <span id="ch04b-pipeline-r8">[8]</span> 4.8 分支猜错要撤掉哪几步 · 📘 教材 ch4 §4.9 · 印刷 p.326–329，图 4.63–4.64
- <span id="ch04b-pipeline-r9">[9]</span> 4.9 发射更宽以后，谁还在排队 · 📄 课件 ch4 p.148–155 · 双发射包、依赖和展开
- <span id="ch04b-pipeline-r10">[10]</span> 4.9 发射更宽以后，谁还在排队 · 📘 教材 ch4 §4.11 · 印刷 p.343–350，图 4.69–4.72
- <span id="ch04b-pipeline-r11">[11]</span> 4.9 发射更宽以后，谁还在排队 · 📘 教材 ch4 §4.12 · 印刷 p.354–362

## 第5章 存储层次与缓存 { #ch05-memory-hierarchy }

[返回本章](ch05-memory-hierarchy.md)

- <span id="ch05-memory-hierarchy-r1">[1]</span> 5.1 为什么数组里一个字节没命中，硬件却带回一整行 · 📘 教材 ch5 §5.1–5.2
- <span id="ch05-memory-hierarchy-r2">[2]</span> 5.2 用地址的三段找到缓存中的位置 · 📘 教材 ch5 §5.3
- <span id="ch05-memory-hierarchy-r3">[3]</span> 5.3 写入后什么时候下层才收到数据 · 📘 教材 ch5 §5.3 · 印刷 p.408–412
- <span id="ch05-memory-hierarchy-r4">[4]</span> 5.4 区分局部缺失率和每条指令的停顿 · 📘 教材 ch5 §5.4–5.5
- <span id="ch05-memory-hierarchy-r5">[5]</span> 5.5 Cache、TLB 和虚拟内存解决不同问题 · 📘 教材 ch5 §5.6–5.8
- <span id="ch05-memory-hierarchy-r6">[6]</span> 5.6 两个核心各自有副本时，写入谁负责 · 📘 教材 ch5 §5.10 · 印刷 p.475–478
- <span id="ch05-memory-hierarchy-r7">[7]</span> 5.6 两个核心各自有副本时，写入谁负责 · 📘 教材 ch5 §5.12 · 电子附页 480.e11–480.e14，图 e5.12.10
- <span id="ch05-memory-hierarchy-r8">[8]</span> 5.7 Cache 的容量为什么比标称数据容量大 · 📘 教材 ch5 §5.3–5.4
- <span id="ch05-memory-hierarchy-r9">[9]</span> 5.8 从 CPU 请求到替换时，缓存控制器做了什么 · 📘 教材 ch5 §5.4
- <span id="ch05-memory-hierarchy-r10">[10]</span> 5.8 从 CPU 请求到替换时，缓存控制器做了什么 · 📘 教材 ch5 §5.9 · 印刷 p.471–475，图 5.38
- <span id="ch05-memory-hierarchy-r11">[11]</span> 5.9 一次 TLB miss 怎样走完三级页表 · 📘 教材 ch5 §5.7–5.8
- <span id="ch05-memory-hierarchy-r12">[12]</span> 5.10 数据位翻转后，错误控制码怎样找出位置 · 📘 教材 ch5 §5.5
- <span id="ch05-memory-hierarchy-r13">[13]</span> 5.11 DRAM 里，先开行，还是直接读列 · 📘 教材 ch5 §5.2
- <span id="ch05-memory-hierarchy-r14">[14]</span> 5.12 让循环顺序与内存排布对上 · 📘 教材 ch5 §5.4 · 印刷 p.427–429，图 5.21
- <span id="ch05-memory-hierarchy-r15">[15]</span> 5.12 让循环顺序与内存排布对上 · 📘 教材 ch5 §5.15 · 印刷 p.488–489，图 5.49
- <span id="ch05-memory-hierarchy-r16">[16]</span> 5.13 如何把缺失换成 CPI，而不是把两个平均时间混加 · 📘 教材 ch5 §5.4 · 印刷 p.413–415、429
- <span id="ch05-memory-hierarchy-r17">[17]</span> 5.13 如何把缺失换成 CPI，而不是把两个平均时间混加 · 📄 课件 ch4 p.52

## 第6章 并行处理器 { #ch06-parallel }

[返回本章](ch06-parallel.md)

- <span id="ch06-parallel-r1">[1]</span> 6.1 算力加多以前，先画出工作怎么分 · 📘 教材 ch6 §6.1–6.2 · 印刷 p.520–526
- <span id="ch06-parallel-r2">[2]</span> 6.1 算力加多以前，先画出工作怎么分 · 📘 教材 ch6 §6.3 · 印刷 p.527–531
- <span id="ch06-parallel-r3">[3]</span> 6.2 为什么一张图前面那段串行代码会拖住所有核心 · 📘 教材 ch6 §6.2–6.3
- <span id="ch06-parallel-r4">[4]</span> 6.2 为什么一张图前面那段串行代码会拖住所有核心 · 📘 教材 ch6 §6.11
- <span id="ch06-parallel-r5">[5]</span> 6.3 SIMD、SIMT 和 GPU 怎么排队 · 📘 教材 ch6 §6.3 · 印刷 p.528–531
- <span id="ch06-parallel-r6">[6]</span> 6.3 SIMD、SIMT 和 GPU 怎么排队 · 📘 教材 ch6 §6.6 · 印刷 p.543–547，图 6.9、6.11
- <span id="ch06-parallel-r7">[7]</span> 6.4 数据走不过来时，更大的算力也要等 · 📘 教材 ch6 §6.7–6.8
- <span id="ch06-parallel-r8">[8]</span> 6.4 数据走不过来时，更大的算力也要等 · 📘 教材 ch6 §6.11 · 印刷 p.565–569，图 6.19、6.21
- <span id="ch06-parallel-r9">[9]</span> 6.5 多核怎样共享，多台机器怎样合作 · 📘 教材 ch6 §6.5–6.11
- <span id="ch06-parallel-r10">[10]</span> 6.6 数清工作量和关键路径，再问需要几个核心 · 📘 教材 ch6 §6.2–6.5
- <span id="ch06-parallel-r11">[11]</span> 6.7 核太多时，协调开销会吃掉收益 · 📘 教材 ch6 §6.2–6.5
- <span id="ch06-parallel-r12">[12]</span> 6.7 核太多时，协调开销会吃掉收益 · 📘 教材 ch6 §6.11
- <span id="ch06-parallel-r13">[13]</span> 6.8 GPU 要一起做什么，也要一起从哪里取数 · 📘 教材 ch6 §6.6 · 印刷 p.543–548，图 6.9、6.10
- <span id="ch06-parallel-r14">[14]</span> 6.9 跨核心或跨机器，通信要画在图上 · 📘 教材 ch6 §6.8–6.11
- <span id="ch06-parallel-r15">[15]</span> 6.10 加速器快，往返搬数据也得算进时间 · 📘 教材 ch6 §6.7
- <span id="ch06-parallel-r16">[16]</span> 6.10 加速器快，往返搬数据也得算进时间 · 📘 教材 ch6 §6.13 · 印刷 p.580–582，图 6.31–6.32
- <span id="ch06-parallel-r17">[17]</span> 6.10 加速器快，往返搬数据也得算进时间 · 📄 课件 ch4 p.169–170
