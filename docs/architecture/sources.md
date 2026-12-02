---
search:
  exclude: true
---

# 计算机组成原理参考资料

正文和题目可以独立阅读。下表按章节记录可选出处。p. 指 PDF 从封面开始数的物理页，§ 指教材节号。

前四章讲义为本地 Chapter_01-RISC-V-new.pdf、Chapter_02-RISC-V-2nd-new.pdf、Chapter_03-RISC-V-1.pdf、Chapter_04-RISC-V1.pdf。教材为 Patterson 与 Hennessy 的 Computer Organization and Design RISC-V Edition 第二版。§ 按教材印刷版的节号。

可选规范与教材目录： [Patterson 与 Hennessy 教材第 2 版](https://shop.elsevier.com/books/book-companion/9780128203316) · [RISC-V 非特权 ISA](https://docs.riscv.org/reference/isa/unpriv/unpriv-index.html) · [RISC-V psABI 整数调用约定](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/#_integer_calling_convention)。

## 第1章 计算机抽象、部件与性能 { #ch01-abstraction-performance }

[返回本章](ch01-abstraction-performance.md)

- <span id="ch01-abstraction-performance-r1">[1]</span> 1.1 从一行加法下到机器 · 📄 课件 ch1 p.6–18
- <span id="ch01-abstraction-performance-r2">[2]</span> 1.1 从一行加法下到机器 · 📄 课件 ch1 p.23–28
- <span id="ch01-abstraction-performance-r3">[3]</span> 1.2 处理器、存储与设备分工 · 📄 课件 ch1 p.18–33
- <span id="ch01-abstraction-performance-r4">[4]</span> 1.3 响应时间、吞吐量与 CPU 时间 · 📄 课件 ch1 p.34–39
- <span id="ch01-abstraction-performance-r5">[5]</span> 1.4 频率、指令数、CPI 怎样一起算 · 📄 课件 ch1 p.40–48
- <span id="ch01-abstraction-performance-r6">[6]</span> 1.4 频率、指令数、CPI 怎样一起算 · 📄 课件 ch1 p.61
- <span id="ch01-abstraction-performance-r7">[7]</span> 1.5 局部优化、功耗和靠谱比较 · 📄 课件 ch1 p.49–61


## 第2章 RISC-V 指令、编码与寻址 { #ch02-riscv-isa }

[返回本章](ch02-riscv-isa.md)

- <span id="ch02-riscv-isa-r1">[1]</span> 2.1 寄存器和字节地址 · 📄 课件 ch2 p.2–15
- <span id="ch02-riscv-isa-r2">[2]</span> 2.2 位宽、补码和加载时的扩展 · 📄 课件 ch2 p.9–10
- <span id="ch02-riscv-isa-r3">[3]</span> 2.2 位宽、补码和加载时的扩展 · 📄 课件 ch2 p.17–27
- <span id="ch02-riscv-isa-r4">[4]</span> 2.3 怎样把汇编手工排成 32 位机器码 · 📄 课件 ch2 p.29–40
- <span id="ch02-riscv-isa-r5">[5]</span> 2.4 与、或、异或和位移怎样拆字段 · 📄 课件 ch2 p.42–52
- <span id="ch02-riscv-isa-r6">[6]</span> 2.5 分支、跳转和相对地址 · 📄 课件 ch2 p.53–60
- <span id="ch02-riscv-isa-r7">[7]</span> 2.5 分支、跳转和相对地址 · 📄 课件 ch2 p.137–147


## 第2章 用 RISC-V 写循环、函数和程序 { #ch02b-assembly-programs }

[返回本章](ch02b-assembly-programs.md)

- <span id="ch02b-assembly-programs-r1">[1]</span> 2b.1 从条件和循环写出一条程序路径 · 📄 课件 ch2 p.53–60
- <span id="ch02b-assembly-programs-r2">[2]</span> 2b.1 从条件和循环写出一条程序路径 · 📄 课件 ch2 p.121–128
- <span id="ch02b-assembly-programs-r3">[3]</span> 2b.1 从条件和循环写出一条程序路径 · 📄 课件 ch2 p.161–173
- <span id="ch02b-assembly-programs-r4">[4]</span> 2b.2 函数怎样交接参数和寄存器 · 📄 课件 ch2 p.62–85
- <span id="ch02b-assembly-programs-r5">[5]</span> 2b.2 函数怎样交接参数和寄存器 · 📄 课件 ch2 p.87–119
- <span id="ch02b-assembly-programs-r6">[6]</span> 2b.3 大常数、PC 相对引用和原子协作 · 📄 课件 ch2 p.129–136
- <span id="ch02b-assembly-programs-r7">[7]</span> 2b.3 大常数、PC 相对引用和原子协作 · 📄 课件 ch2 p.138–147
- <span id="ch02b-assembly-programs-r8">[8]</span> 2b.3 大常数、PC 相对引用和原子协作 · 📄 课件 ch2 p.151–154
- <span id="ch02b-assembly-programs-r9">[9]</span> 2b.4 目标文件怎样变成运行的程序 · 📄 课件 ch2 p.155–160


## 第3章 计算机里的加减、乘除与浮点 { #ch03-arithmetic }

[返回本章](ch03-arithmetic.md)

- <span id="ch03-arithmetic-r1">[1]</span> 3.1 加法器怎样认识进位与溢出 · 📄 课件 ch3 p.2–4
- <span id="ch03-arithmetic-r2">[2]</span> 3.1 加法器怎样认识进位与溢出 · 📘 教材 ch3 §3.2
- <span id="ch03-arithmetic-r3">[3]</span> 3.2 乘法把二进制长乘变成移位与累加 · 📄 课件 ch3 p.5–9
- <span id="ch03-arithmetic-r4">[4]</span> 3.2 乘法把二进制长乘变成移位与累加 · 📘 教材 ch3 §3.3
- <span id="ch03-arithmetic-r5">[5]</span> 3.3 除法怎样逐步选出商位 · 📘 教材 ch3 §3.4
- <span id="ch03-arithmetic-r6">[6]</span> 3.4 浮点字段怎样表示很大和很小的数 · 📄 课件 ch3 p.10–23
- <span id="ch03-arithmetic-r7">[7]</span> 3.5 浮点加法为什么需要对阶和舍入 · 📄 课件 ch3 p.24–27
- <span id="ch03-arithmetic-r8">[8]</span> 3.5 浮点加法为什么需要对阶和舍入 · 📘 教材 ch3 §3.5


## 第4章 处理器（上）｜一条指令怎样穿过电路 { #ch04-processor }

[返回本章](ch04-processor.md)

- <span id="ch04-processor-r1">[1]</span> 4.1 运算信号一直在变，结果何时记住 · 📄 课件 ch4 p.4–12
- <span id="ch04-processor-r2">[2]</span> 4.2 给数据一条路，给控制器一个开关 · 📄 课件 ch4 p.13–30
- <span id="ch04-processor-r3">[3]</span> 4.3 加载、存储与分支要打开哪些开关 · 📄 课件 ch4 p.31–42
- <span id="ch04-processor-r4">[4]</span> 4.4 为什么快指令也得等满一整拍 · 📘 教材 ch4 §4.4–4.5


## 第4章 处理器（下）｜流水线与冒险 { #ch04b-pipeline }

[返回本章](ch04b-pipeline.md)

- <span id="ch04b-pipeline-r1">[1]</span> 4.6 流水线让谁更快 · 📄 课件 ch4 p.44–50
- <span id="ch04b-pipeline-r2">[2]</span> 4.7 在表上找结构冲突和数据依赖 · 📄 课件 ch4 p.66–116
- <span id="ch04b-pipeline-r3">[3]</span> 4.8 分支猜错要撤掉哪几步 · 📄 课件 ch4 p.117–144
- <span id="ch04b-pipeline-r4">[4]</span> 4.9 发射更宽以后，谁还在排队 · 📘 教材 ch4 §4.11–4.12


## 第5章 存储层次｜让常用的数据留在手边 { #ch05-memory-hierarchy }

[返回本章](ch05-memory-hierarchy.md)

- <span id="ch05-memory-hierarchy-r1">[1]</span> 5.1 为什么数组里一个字节没命中，硬件却带回一整行 · 📘 教材 ch5 §5.1–5.2
- <span id="ch05-memory-hierarchy-r2">[2]</span> 5.2 用地址的三段找到缓存中的位置 · 📘 教材 ch5 §5.3
- <span id="ch05-memory-hierarchy-r3">[3]</span> 5.3 写入后什么时候下层才收到数据 · 📘 教材 ch5 §5.3–5.4
- <span id="ch05-memory-hierarchy-r4">[4]</span> 5.4 区分局部缺失率和每条指令的停顿 · 📘 教材 ch5 §5.4–5.5
- <span id="ch05-memory-hierarchy-r5">[5]</span> 5.5 Cache、TLB 和虚拟内存解决不同问题 · 📘 教材 ch5 §5.6–5.8
- <span id="ch05-memory-hierarchy-r6">[6]</span> 5.6 两个核心各自有副本时，写入谁负责 · 📘 教材 ch5 §5.9–5.11


## 第6章 并行处理器｜让多个人一起画完一张图 { #ch06-parallel }

[返回本章](ch06-parallel.md)

- <span id="ch06-parallel-r1">[1]</span> 6.1 算力加多以前，先画出工作怎么分 · 📘 教材 ch6 §6.1–6.5
- <span id="ch06-parallel-r2">[2]</span> 6.2 为什么一张图前面那段串行代码会拖住所有核心 · 📘 教材 ch6 §6.2–6.3
- <span id="ch06-parallel-r3">[3]</span> 6.2 为什么一张图前面那段串行代码会拖住所有核心 · 📘 教材 ch6 §6.11
- <span id="ch06-parallel-r4">[4]</span> 6.3 SIMD、SIMT 和 GPU 怎么排队 · 📘 教材 ch6 §6.3–6.6
- <span id="ch06-parallel-r5">[5]</span> 6.4 数据走不过来时，更大的算力也要等 · 📘 教材 ch6 §6.7–6.8
- <span id="ch06-parallel-r6">[6]</span> 6.4 数据走不过来时，更大的算力也要等 · 📘 教材 ch6 §6.11
- <span id="ch06-parallel-r7">[7]</span> 6.5 多核怎样共享，多台机器怎样合作 · 📘 教材 ch6 §6.5–6.11
