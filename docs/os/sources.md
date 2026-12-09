---
search:
  exclude: true
---

# 操作系统参考资料

正文和题目可以独立阅读。下表按章节记录可选出处。p. 指 PDF 从封面开始数的物理页，§ 指教材节号。

本地 OperateSystem/PPT 的第 1–15 章 PDF。补充阅读见 Operating System Concepts 第 10 版和 Operating Systems: Three Easy Pieces。

可选拓展阅读： [Operating System Concepts 第 10 版](https://os-book.com/OS10/) · [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/) · [MIT xv6 RISC-V 教材](https://pdos.csail.mit.edu/6.S081/2025/xv6/book-riscv-rev5.pdf)。xv6 第 4 章的 Code: Calling system calls 可以对照 ecall 和分派流程。

## 第1章 导论 { #ch01-introduction }

[返回本章](ch01-introduction.md) · 课件：<code>第1章.pdf</code>（共 63 页）

- <span id="ch01-introduction-r1">[1]</span> 1.1 应用为什么需要操作系统 · 📄 课件 ch1 p.2–11
- <span id="ch01-introduction-r2">[2]</span> 1.2 CPU 怎样回应外部事件 · 📄 课件 ch1 p.13–18
- <span id="ch01-introduction-r3">[3]</span> 1.3 一颗 CPU 怎么让人感觉很多程序都在动 · 📄 课件 ch1 p.20–41
- <span id="ch01-introduction-r4">[4]</span> 1.4 CPU 为什么要区分用户态和内核态 · 📄 课件 ch1 p.42–52
- <span id="ch01-introduction-r5">[5]</span> 1.5 从按电源键到第一个应用 · 📄 课件 ch1 p.13–15
- <span id="ch01-introduction-r6">[6]</span> 1.6 把 CPU 时间、等设备时间与总耗时分开 · 📄 课件 ch1 p.20–41
- <span id="ch01-introduction-r7">[7]</span> 1.7 用两条规则理解受限执行 · 📄 课件 ch1 p.42–52

原正文逐项定位：p.4、p.16、p.32、p.45。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.4。** 从最下方 computer hardware 向上看，先经过 OS，再到应用和用户。这里的上下位置表示依赖关系。CPU 依然直接执行大多数普通应用指令，应用遇到需要内核服务的操作才进入内核。

**读课件 p.16。** 先顺右图从外设触发向下读，再去左图找中断向量表。向量表能帮 CPU 找到入口。PC、寄存器等现场能帮处理器在适当时机恢复执行。回到原程序时，从哪条指令继续取决于事件种类，某些异常处理后会重试原指令。

**读课件 p.32。** 对照右侧就绪队列的第 1 行和第 2 行。第一个用户执行完一片后出现在队尾，正对应上表 A 的移动。

**读课件 p.45。** 看图中 user mode 到 kernel mode 的下行箭头和返回的上行箭头。图演示系统调用。外部事件也能触发内核入口，两者的起因分别是应用请求和设备通知。

</details>


## 第2章 操作系统结构 { #ch02-os-structure }

[返回本章](ch02-os-structure.md) · 课件：<code>第2章.pdf</code>（共 47 页）

- <span id="ch02-os-structure-r1">[1]</span> 2.1 用户接口、应用 API 和内核接口 · 📄 课件 ch2 p.2–12
- <span id="ch02-os-structure-r2">[2]</span> 2.2 一次 read 请求怎么走到内核 · 📄 课件 ch2 p.14–20
- <span id="ch02-os-structure-r3">[3]</span> 2.3 内核怎样拆分工作 · 📄 课件 ch2 p.22–37
- <span id="ch02-os-structure-r4">[4]</span> 2.4 用入口栈和分派表跟一次请求 · 📄 课件 ch2 p.14–20
- <span id="ch02-os-structure-r5">[5]</span> 2.5 同一批字节为什么要分层缓冲 · 📄 课件 ch2 p.14–25
- <span id="ch02-os-structure-r6">[6]</span> 2.6 比较边界，拆开机制与策略 · 📄 课件 ch2 p.27–37

原正文逐项定位：p.2、p.19、p.33。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.2。** 先在服务框图找到最上面的 GUI 和 command line，再往下找 system calls 横条。前者是人的入口，后者是程序向内核要服务的入口。

**读课件 p.19。** 认图中蓝框的 `ecall`，再沿箭头找 `syscalls[num]`。图用教学内核的 `fork` 举例，`ecall` 进入统一处理入口，查表才决定服务。调用号和寄存器约定随平台或内核 ABI 而变。

**读课件 p.33。** 看 U 盘、鼠标、网卡驱动与下方 USB 管理的图。它说明真实系统能同时按功能划分模块，并在模块内部采用层次结构。

</details>


## 第3章 进程 { #ch03-processes }

[返回本章](ch03-processes.md) · 课件：<code>第3章.pdf</code>（共 81 页）

- <span id="ch03-processes-r1">[1]</span> 3.1 一份程序启动两次，有什么不同 · 📄 课件 ch3 p.2–20
- <span id="ch03-processes-r2">[2]</span> 3.2 为什么设备好了，进程还得等一下 · 📄 课件 ch3 p.21–31
- <span id="ch03-processes-r3">[3]</span> 3.3 fork、exec、wait 如何配合 · 📄 课件 ch3 p.33–62
- <span id="ch03-processes-r4">[4]</span> 3.4 进程之间怎样交换数据 · 📄 课件 ch3 p.64–67
- <span id="ch03-processes-r5">[5]</span> 3.5 沿分支逐条追踪创建、替换和回收 · 📄 课件 ch3 p.33–62
- <span id="ch03-processes-r6">[6]</span> 3.6 用两种关系理解文件引用和消息 · 📄 课件 ch3 p.33–67

原正文逐项定位：p.3、p.8、29、p.8、p.29、p.25–27、p.67。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.3。** 先找右侧代码里的 `malloc`，箭头所指的 heap 存分配到的对象。局部变量 `values` 保存对象的地址。**指针所在的位置**与**它指向的位置**是两件事。

**读课件 p.8、29。** p.8 沿 `I/O or event completion` 的箭头看终点是 ready。p.29 横向看保存 PCB 与恢复 PCB 之间的动作，从图上区分进入内核和实际换到另一个进程。

**读课件 p.67。** 找中部的「匿名管道」和「阻塞条件，单方面关闭的后果」。第二次返回 1 字节是因为管道里只剩一个 C，读取最多 2 字节并不要求攒满。如果仍有写端打开，读空的阻塞式管道可能继续等数据。所有写端关闭且缓冲区为空时，读取者才看到 EOF。

</details>


## 第4章 线程 { #ch04-threads }

[返回本章](ch04-threads.md) · 课件：<code>第4章.pdf</code>（共 31 页）

- <span id="ch04-threads-r1">[1]</span> 4.1 Thread 是一条独立推进的执行线 · 📄 课件 ch4 p.2–9
- <span id="ch04-threads-r2">[2]</span> 4.2 用户线程怎样映射到内核执行对象 · 📄 课件 ch4 p.11–17
- <span id="ch04-threads-r3">[3]</span> 4.3 主线程怎么知道工作已完成 · 📄 课件 ch4 p.19–28
- <span id="ch04-threads-r4">[4]</span> 4.4 线程之间怎样传参数并发布结果 · 📄 课件 ch4 p.2–9
- <span id="ch04-threads-r5">[5]</span> 4.4 线程之间怎样传参数并发布结果 · 📄 课件 ch4 p.19–28
- <span id="ch04-threads-r6">[6]</span> 4.5 有限的工作线程怎样接很多任务 · 📄 课件 ch4 p.19–28
- <span id="ch04-threads-r7">[7]</span> 4.6 为什么核数翻倍，速度未必翻倍 · 📄 课件 ch4 p.11–17

原正文逐项定位：p.6–7、p.6、p.7、p.13–16、p.19–23。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.6–7。** 在 p.6 的右图横着比较几列，`registers / stack / PC` 每列都有一套，`code / data / files` 只有一套。p.7 画出的共享地址空间也容纳了各线程的栈，所以「每个栈有主使用者」不意味着栈内存对其他线程完全不可访问。一旦把某个栈地址交给别的线程，就必须考虑数据是否会被改动，以及对象何时失效。

**读课件 p.13–16。** 从用户空间的波浪线沿映射线往下数。如果四条波浪线最终接到同一条 kernel thread，另一核没办法同时执行这四项工作中的另一项。

**读课件 p.19–23。** 先找创建线程时传入的函数及参数，再找主线程等待完成的位置。读程序时分别标出「启动」「工作线程写结果」「确认完成」「读取结果」，最后看这四件事的先后约束。

</details>

**RISC-V 内核切换示例。** 第 4.1 节伪汇编采用教学用的栈上保存区。寄存器角色和 16 字节栈对齐见 [RISC-V ABI 寄存器约定](https://docs.riscv.org/reference/abi/riscv-cc-register-convention.html)、[整数调用约定](https://docs.riscv.org/reference/abi/v1.0/riscv-cc-procedure-calling-convention.html)。xv6 也通过 `ra` 恢复执行位置，并演示首次调度的启动入口。xv6 将寄存器保存在进程结构中的 `context`，还经过独立的调度器线程。[xv6 RISC-V 教材第 8 章](https://mit-pdos.github.io/xv6-riscv-book/sched.html)


## 第5章 CPU 调度 { #ch05-cpu-scheduling }

[返回本章](ch05-cpu-scheduling.md) · 课件：<code>第5章.pdf</code>（共 76 页）

- <span id="ch05-cpu-scheduling-r1">[1]</span> 5.1 CPU 在什么时刻换人 · 📄 课件 ch5 p.2–10
- <span id="ch05-cpu-scheduling-r2">[2]</span> 5.2 从时间轴读出五种指标 · 📄 课件 ch5 p.11–14
- <span id="ch05-cpu-scheduling-r3">[3]</span> 5.3 先来先服务、最短作业与最短剩余时间 · 📄 课件 ch5 p.15–25
- <span id="ch05-cpu-scheduling-r4">[4]</span> 5.4 时间片轮转、优先级与多级反馈 · 📄 课件 ch5 p.26–46
- <span id="ch05-cpu-scheduling-r5">[5]</span> 5.5 多核时要同时选进程和 CPU · 📄 课件 ch5 p.47–64
- <span id="ch05-cpu-scheduling-r6">[6]</span> 5.6 给时间片加上切换成本 · 📄 课件 ch5 p.10–14
- <span id="ch05-cpu-scheduling-r7">[7]</span> 5.6 给时间片加上切换成本 · 📄 课件 ch5 p.26–29
- <span id="ch05-cpu-scheduling-r8">[8]</span> 5.7 优先级会随等待改变 · 📄 课件 ch5 p.30–46
- <span id="ch05-cpu-scheduling-r9">[9]</span> 5.8 何时值得把任务迁到另一核 · 📄 课件 ch5 p.47–54

原正文逐项定位：p.7–10、p.7–9、p.10、p.27–29、p.27。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.7–10。** 在 p.7–9 找「运行转等待」和「运行转就绪」，对应两种不同的队列。p.10 的三项切换动作属于分派，跟前面的选人规则分开看。

**读课件 p.27–29。** 顺着左侧整数时刻读，先画执行区间，再看区间末哪些进程加入队尾。课件 p.27 的时刻 1 先选刚到的 B，使用了与本例相同的边界约定。

</details>


## 第6章 同步工具 { #ch06-sync-tools }

[返回本章](ch06-sync-tools.md) · 课件：<code>第6章.pdf</code>（共 72 页）

- <span id="ch06-sync-tools-r1">[1]</span> 6.1 一次加法怎样丢失 · 📄 课件 ch6 p.2–7
- <span id="ch06-sync-tools-r2">[2]</span> 6.2 Peterson 算法为何兼顾互斥与让步 · 📄 课件 ch6 p.8–27
- <span id="ch06-sync-tools-r3">[3]</span> 6.3 Atomic、spinlock 与 mutex 各管哪一步 · 📄 课件 ch6 p.24–38
- <span id="ch06-sync-tools-r4">[4]</span> 6.4 Semaphore 的许可证与条件变量 · 📄 课件 ch6 p.39–55
- <span id="ch06-sync-tools-r5">[5]</span> 6.4 Semaphore 的许可证与条件变量 · 📄 课件 ch6 p.60–61
- <span id="ch06-sync-tools-r6">[6]</span> 6.5 等待与进展问题 · 📄 课件 ch6 p.56–61
- <span id="ch06-sync-tools-r7">[7]</span> 6.6 一次失败的 CAS 应怎样重算 · 📄 课件 ch6 p.19–38
- <span id="ch06-sync-tools-r8">[8]</span> 6.7 先得到通知，再重新判断是否轮到自己 · 📄 课件 ch6 p.39–55
- <span id="ch06-sync-tools-r9">[9]</span> 6.7 先得到通知，再重新判断是否轮到自己 · 📄 课件 ch6 p.60–61
- <span id="ch06-sync-tools-r10">[10]</span> 6.8 为什么高优先级任务也会被拖住 · 📄 课件 ch6 p.56–61

原正文逐项定位：p.2、p.17。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.2。** 先找右侧绿色 `register1` 和粉色 `register2` 两个框。分别在本表的 T0、T1 栏追踪三步，各自最后一行才写回共享变量。

**读课件 p.17。** 对比两段代码中 `turn` 的赋值和等待式，各自先把机会让给另一个线程。两边不是等待同一个相等判断。

</details>


## 第7章 同步实例 { #ch07-sync-examples }

[返回本章](ch07-sync-examples.md) · 课件：<code>第7章.pdf</code>（共 53 页）

- <span id="ch07-sync-examples-r1">[1]</span> 7.1 Producer–consumer：有空位才放，有产品才取 · 📄 课件 ch7 p.2–8
- <span id="ch07-sync-examples-r2">[2]</span> 7.2 Readers–writers：把多个读者看成一组 · 📄 课件 ch7 p.9–16
- <span id="ch07-sync-examples-r3">[3]</span> 7.3 Dining philosophers：拿了一件又等另一件 · 📄 课件 ch7 p.17–30
- <span id="ch07-sync-examples-r4">[4]</span> 7.4 用许可表达先后关系 · 📄 课件 ch7 p.31–43
- <span id="ch07-sync-examples-r5">[5]</span> 7.5 环形队列怎样让下标回到开头 · 📄 课件 ch7 p.2–8
- <span id="ch07-sync-examples-r6">[6]</span> 7.6 睡眠理发师：队列满后去哪里 · 📄 课件 ch7 p.31–33
- <span id="ch07-sync-examples-r7">[7]</span> 7.7 多层任务依赖怎样决定最早完成 · 📄 课件 ch7 p.34–35

原正文逐项定位：p.5–6、p.5、p.6、p.34、p.37–43。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.5–6。** p.5 按两列代码对齐生产者的 `V(full)` 和消费者的 `P(full)`。p.6 先过「大圈」代表先预订一格，再进「小圈」独占修改队列。

**读课件 p.34。** 在 P6 左边对照入边 e、f、g，P6 要分别取到这三个前驱完成的许可。若多个边共用一个计数器，则需要保证每份许可代表一个不同的前驱完成，且不能被其他等待者误领。

</details>


## 第8章 死锁 { #ch08-deadlocks }

[返回本章](ch08-deadlocks.md) · 课件：<code>第8章.pdf</code>（共 66 页）

- <span id="ch08-deadlocks-r1">[1]</span> 8.1 谁在等谁 · 📄 课件 ch8 p.2–11
- <span id="ch08-deadlocks-r2">[2]</span> 8.2 预防、避免、检测与恢复 · 📄 课件 ch8 p.12–18
- <span id="ch08-deadlocks-r3">[3]</span> 8.3 安全序列与银行家算法 · 📄 课件 ch8 p.19–39
- <span id="ch08-deadlocks-r4">[4]</span> 8.4 用当前请求检测，用可恢复操作解锁 · 📄 课件 ch8 p.40–55
- <span id="ch08-deadlocks-r5">[5]</span> 8.5 做两份表，区别不安全与当前卡住 · 📄 课件 ch8 p.19–39
- <span id="ch08-deadlocks-r6">[6]</span> 8.5 做两份表，区别不安全与当前卡住 · 📄 课件 ch8 p.40–55
- <span id="ch08-deadlocks-r7">[7]</span> 8.6 划掉可完成行，再跟踪解除后的变化 · 📄 课件 ch8 p.40–55
- <span id="ch08-deadlocks-r8">[8]</span> 8.7 当最便宜的恢复对象总是同一个 · 📄 课件 ch8 p.48–55

原正文逐项定位：p.10–11、p.34、p.34–35、p.35。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.10–11。** 先读图例里请求和分配的箭头方向，再找资源框里画了几个实例。沿边走一圈后，仍需问「环外还有没有能归还的一份」。

**读课件 p.34–35。** p.34 每个进程的 `Max` 减 `Allocation` 填 `Need`。p.35 的表按进程编号排版。按底部安全序列跳行读，把 P1 的 `Work+Alloc` 接到 P3 的 `Work`，再接到 P4、P2、P0。只要找出一条能走完的序列即可。

</details>


## 第9章 主存管理 { #ch09-main-memory }

[返回本章](ch09-main-memory.md) · 课件：<code>第9章.pdf</code>（共 113 页）

- <span id="ch09-main-memory-r1">[1]</span> 9.1 地址绑定、MMU 与保护 · 📄 课件 ch9 p.2–22
- <span id="ch09-main-memory-r2">[2]</span> 9.2 连续分配与两种碎片 · 📄 课件 ch9 p.23–43
- <span id="ch09-main-memory-r3">[3]</span> 9.3 分页、页表与 TLB · 📄 课件 ch9 p.45–77
- <span id="ch09-main-memory-r4">[4]</span> 9.4 页表层次与分段 · 📄 课件 ch9 p.79–101

原正文逐项定位：p.30、p.65、p.80。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.30。** 比较首次适应与最佳适应两行。一个先比较地址，一个先比较容量，但都要先确认能容纳本次请求。

**读课件 p.65。** 沿图里的 2 先找到页表那一行的 8，然后看图底部“8、452”的拼接。452 代表在一页里走到第几字节，因此会直接带到新页框。

**读课件 p.80。** 从图下方的 $p_1$、$p_2$、$d$ 顺序看：$p_1$ 先定位哪一张二级表，$p_2$ 才是那张表里的下标。$d$ 不查表，最后原样放回物理地址。

</details>


## 第10章 虚拟内存 { #ch10-virtual-memory }

[返回本章](ch10-virtual-memory.md) · 课件：<code>第10章.pdf</code>（共 101 页）

- <span id="ch10-virtual-memory-r1">[1]</span> 10.1 从地址空间到按需调页 · 📄 课件 ch10 p.2–28
- <span id="ch10-virtual-memory-r2">[2]</span> 10.2 物理帧分配与页面置换 · 📄 课件 ch10 p.30–52
- <span id="ch10-virtual-memory-r3">[3]</span> 10.3 近似 LRU、工作集与抖动 · 📄 课件 ch10 p.53–78

原正文逐项定位：p.18、p.41、p.40、p.46、p.48、p.46。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.18。** 从图上的“内存满否”开始看，有空闲帧时跳过换出。有换出时继续判断“该页被修改否”。图中两处“阻塞”提示了设备工作与 CPU 调度可以交错。

**读课件 p.40、p.46、p.48。** 课件把每次访问画成表里的一列，这里把每次访问记成一行。先沿“走向”确定本次请求。课件有些命中列省略不变的块内容，读这类列时把前一列状态原样带下来。p.46 倒数第 2 列换出 2，本表按靠左优先换出 3。两者都不会再访问，最后一步的 5 都是命中，缺页总数同为 7。

</details>


## 第11章 大容量存储 { #ch11-mass-storage }

[返回本章](ch11-mass-storage.md) · 课件：<code>第11章.pdf</code>（共 46 页）

- <span id="ch11-mass-storage-r1">[1]</span> 11.1 HDD 与 SSD 的访问成本 · 📄 课件 ch11 p.2–9
- <span id="ch11-mass-storage-r2">[2]</span> 11.2 磁盘调度：用表跟踪磁头 · 📄 课件 ch11 p.10–28
- <span id="ch11-mass-storage-r3">[3]</span> 11.3 分区、启动、坏块与 RAID · 📄 课件 ch11 p.29–36

原正文逐项定位：p.2–5、p.9、p.15、p.18、p.18、p.20。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.2–5。** 先区分同一表面的磁道和磁道上的扇区，然后对应“移动磁头”和“等盘片转动”。课件 p.9 的 LBA 是设备接口的编号，读写者无需提交磁头或扇区的机械位置。

**读课件 p.15、p.18。** 先找两张表中“199”那一格。SCAN 到达后反向服务，C-SCAN 表下一格是“0”，回绕后再从小号向大号服务。先圈出端点移动，再数服务的请求个数。

</details>


## 第12章 I/O 系统 { #ch12-io-systems }

[返回本章](ch12-io-systems.md) · 课件：<code>第12章.pdf</code>（共 127 页）

- <span id="ch12-io-systems-r1">[1]</span> 12.1 控制器、驱动与通用接口 · 📄 课件 ch12 p.2–20
- <span id="ch12-io-systems-r2">[2]</span> 12.1 控制器、驱动与通用接口 · 📄 课件 ch12 p.44–56
- <span id="ch12-io-systems-r3">[3]</span> 12.2 轮询、中断和 DMA · 📄 课件 ch12 p.21–43
- <span id="ch12-io-systems-r4">[4]</span> 12.3 缓冲、缓存、Spooling 与设备队列 · 📄 课件 ch12 p.58–89
- <span id="ch12-io-systems-r5">[5]</span> 12.4 一次文件读取跟到设备 · 📄 课件 ch12 p.90–111

原正文逐项定位：p.39、p.41、p.65、p.91–92、p.106、p.91、p.106。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.39、p.41。** 先在寄存器列表里找起始地址和计数，再去工作过程图辨认“CPU 启动传输”和“传输后通知 CPU”。这两端有 CPU 工作，中间的数据搬运交给 DMA。

**读课件 p.65。** 按“第一个缓冲区填满”那句往后读。找出设备移到第二个缓冲区的时刻，再找 CPU 使用第一个缓冲区的时刻，两段可同时进行。课件还区分从缓冲区复制到用户区和后续处理，本题只设了一个消费阶段，明确规定消费完成后才能复用缓冲区。

**读课件 p.91–92、p.106。** 先在 p.91 的流程里找“文件名转换为设备表示”和“通知进程”两处交接。本例的 `read` 已有 FD，所以名字查找发生在更早的 `open`。再看 p.106 的 Linux 补充：中断到来时先做必要操作，耗时较长的工作登记后再处理。这两个阶段常叫上半部和下半部。

</details>


## 第13章 文件系统接口 { #ch13-file-interface }

[返回本章](ch13-file-interface.md) · 课件：<code>第13章.pdf</code>（共 50 页）

- <span id="ch13-file-interface-r1">[1]</span> 13.1 文件是什么，打开后拿到了什么 · 📄 课件 ch13 p.2–12
- <span id="ch13-file-interface-r2">[2]</span> 13.2 从第几个字节开始读 · 📄 课件 ch13 p.14–15
- <span id="ch13-file-interface-r3">[3]</span> 13.3 沿目录查路径，给同一个文件多个名字 · 📄 课件 ch13 p.17–29
- <span id="ch13-file-interface-r4">[4]</span> 13.4 谁能访问文件 · 📄 课件 ch13 p.31–36
- <span id="ch13-file-interface-r5">[5]</span> 13.5 内存映射把文件接进地址空间 · 📄 课件 ch13 p.38–39

原正文逐项定位：p.7–8、p.7、p.8、p.22–24、p.22、p.24、p.31–32、p.32、p.38–39、p.39。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.7–8。** p.7 先看“打开文件”一栏，再读 p.8 的“文件指针”。这根指针是当前读写位置，可以理解为从头数过了多少字节。先建打开记录，重复读写就可以根据 FD 找到记录。

**读课件 p.22–24。** 先在 p.22 的树上找根和任意一条分支，然后按 p.24 对 `..` 和 `.` 的两条定义逐段走。遇到符号链接时，路径解析还要考虑链接解析后的实际位置。

**读课件 p.31–32。** 对照 p.32 的 `761`，先按身份把 9 位分成 `111 / 110 / 001`，再译成 `rwx / rw- / --x`。目录的权限含义另算，尤其要看路径能否经过该目录。

**读课件 p.38–39。** 在 p.39 底部找到文件块 3，沿实线走到中央的物理页 3，再沿虚线看两边的进程虚拟页如何指向这份数据。这里画的是共享已准备好的数据页。

</details>


## 第14章 文件系统实现 { #ch14-file-implementation }

[返回本章](ch14-file-implementation.md) · 课件：<code>第14章.pdf</code>（共 59 页）

- <span id="ch14-file-implementation-r1">[1]</span> 14.1 从打开记录到设备 · 📄 课件 ch14 p.2–12
- <span id="ch14-file-implementation-r2">[2]</span> 14.2 目录怎样查找名字 · 📄 课件 ch14 p.14–15
- <span id="ch14-file-implementation-r3">[3]</span> 14.2 目录怎样查找名字 · 📄 课件 ch14 p.33–36
- <span id="ch14-file-implementation-r4">[4]</span> 14.3 字节怎样落到某个块上 · 📄 课件 ch14 p.17–36
- <span id="ch14-file-implementation-r5">[5]</span> 14.4 怎样知道哪里还有空位 · 📄 课件 ch14 p.38–43
- <span id="ch14-file-implementation-r6">[6]</span> 14.5 缓存、掉电与日志 · 📄 课件 ch14 p.45–50

原正文逐项定位：p.10–12、p.10、p.12、p.35、p.31–32、p.32、p.49。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.10–12。** 先看 p.10 打开与读取的两幅图，再跟 p.12 的 `close(1)` 和 `open` 两行。程序照常对 1 号做 `write`，结果会沿 FD 表走到日志文件。

**读课件 p.35。** 顺着 `2 → 83 → 45 → 92` 找图中每个名字和编号。每个箭头都来自当前目录的一次按名查找。查找可能命中内存缓存，经过三级路径本身无法决定磁盘读了几次。

</details>


## 第15章 文件系统内部 { #ch15-file-internals }

[返回本章](ch15-file-internals.md) · 课件：<code>第15章.pdf</code>（共 8 页）

- <span id="ch15-file-internals-r1">[1]</span> 15.1 磁盘容量怎样变成目录里的文件 · 📄 课件 ch15 p.1–2
- <span id="ch15-file-internals-r2">[2]</span> 15.2 挂载时路径接到哪里 · 📄 课件 ch15 p.3–4
- <span id="ch15-file-internals-r3">[3]</span> 15.3 VFS 为什么能让不同文件系统共用一种调用方式 · 📄 课件 ch15 p.5–8
- <span id="ch15-file-internals-r4">[4]</span> 15.4 日志提交为什么要等两次 · 📘 教材 ch42 §42.3 · 印刷 p.6–11，OSTEP

日志写入、提交、重放和检查点的教学模型见 [OSTEP 第 42 章 §42.3](https://pages.cs.wisc.edu/~remzi/OSTEP/file-journaling.pdf#page=6)。易失写缓存、刷新及持久写的设备接口见 [Linux 块层文档](https://docs.kernel.org/block/writeback_cache_control.html)，实际提交块格式与恢复条件见 [Linux ext4 日志说明](https://docs.kernel.org/filesystems/ext4/journal.html#layout)。

原正文逐项定位：p.2、p.4、p.7、p.8。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.2。** 先看“分区与卷一一对应”，把它当作最简单的设备布局。再看下一行提到的 RAID，对照表里卷那一行，想想多个设备为什么仍能对上层呈现为一个逻辑块空间。

**读课件 p.4。** 先看左图 (a) 的 /users，再看中图 (b) 的根。右图 /users 下变成 sue 和 jane，说明走到接合点后要在第二棵树里继续查名字。

</details>


## 实现与标准参考

- [Linux DMA 映射指南](https://docs.kernel.org/core-api/dma-api-howto.html)
- [Linux pread 手册](https://man7.org/linux/man-pages/man2/pread.2.html)
- [Linux 路径解析手册](https://man7.org/linux/man-pages/man7/path_resolution.7.html)
- [Linux mmap 手册](https://man7.org/linux/man-pages/man2/mmap.2.html)
- [Linux VFS 文档](https://docs.kernel.org/filesystems/vfs.html)
- [Linux ext4 inode 文档](https://docs.kernel.org/filesystems/ext4/ifork.html)
- [Linux 内核 journaling 说明](https://docs.kernel.org/filesystems/ext4/journal.html)
- [Linux fsync(2) 手册](https://man7.org/linux/man-pages/man2/fsync.2.html)
- [Linux 挂载信息](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html)
- [Linux 卸载手册](https://man7.org/linux/man-pages/man2/umount.2.html)
- [Linux 挂载命名空间](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html)
