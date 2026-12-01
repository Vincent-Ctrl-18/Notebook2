# 操作系统

<p class="study-intro">从「打开一个程序」学起，想清楚 CPU、内存和文件怎样被许多程序共享。每章先讲发生了什么，再做一遍流程或手算。</p>

## 怎么开始

1. 先读第 1–4 章，弄清用户态、系统调用、进程和线程。只要知道 CPU 能执行指令、内存和磁盘速度不同，就可以开始。
2. 再走下面两条线。想知道多段代码如何配合，读第 5–8 章。想知道程序的地址为什么能独立、数据如何跨重启保存，读第 9–15 章。
3. 读完小节先按表走一遍，再合上答案做自测。觉得中文术语绕，可以查[中英术语表](glossary.md)。[机制速查](cheatsheet.md)适合复盘，[动手练习](practice.md)可以验证在自己电脑上实际观察到的现象。

## 章节

### 起点 · 先看系统怎样运行程序

| 章节 | 建议学时 | 学完能解释 |
| --- | ---: | --- |
| [1 导论](ch01-introduction.md) | 2 h | 用户态、内核态、中断与分时 |
| [2 操作系统结构](ch02-os-structure.md) | 2.5 h | 从 API 到系统调用，内核怎么拆分 |
| [3 进程](ch03-processes.md) | 4 h | 状态、上下文切换、fork / exec / wait 与管道 |
| [4 线程](ch04-threads.md) | 3 h | 共享什么、分别保存什么、如何等待线程完成 |

### 并发 · 多项工作怎样推进

| 章节 | 建议学时 | 学完能解释 |
| --- | ---: | --- |
| [5 CPU 调度](ch05-cpu-scheduling.md) | 4 h | 时间线、等待与响应，比较调度策略 |
| [6 同步工具](ch06-sync-tools.md) | 4 h | 从丢更新走到 Mutex、Semaphore、Condition Variable |
| [7 同步实例](ch07-sync-examples.md) | 3 h | 有限缓冲区、读者写者、哲学家就餐 |
| [8 死锁](ch08-deadlocks.md) | 3 h | 资源图、安全性检查和银行家算法 |

### 内存和持久化 · 地址怎么转，数据怎么保存

| 章节 | 建议学时 | 学完能解释 |
| --- | ---: | --- |
| [9 主存管理](ch09-main-memory.md) | 4 h | 地址转换、地址保护、分页与 TLB |
| [10 虚拟内存](ch10-virtual-memory.md) | 4 h | 缺页、页面置换、分配与工作集 |
| [11 大容量存储](ch11-mass-storage.md) | 2.5 h | HDD、SSD、磁盘调度和 RAID |
| [12 I/O 系统](ch12-io-systems.md) | 3 h | 驱动、轮询、中断、DMA、缓冲 |
| [13 文件系统接口](ch13-file-interface.md) | 2.5 h | 文件偏移、描述符、目录、访问保护 |
| [14 文件系统实现](ch14-file-implementation.md) | 3 h | 块映射、空闲空间和 Journal |
| [15 文件系统内部](ch15-file-internals.md) | 2 h | 卷、挂载点、VFS 与路径怎么跨设备 |

## 资料版本

- **本地课件**　`D:\大学\大三上\OperateSystem\PPT` 的 15 份 PDF。笔记写的 p. 是 PDF 从封面开始数的页码。章内「读课件」会告诉你认哪条箭头、哪一栏或哪一行。
- **Operating System Concepts**　Silberschatz、Galvin、Gagne，第 10 版。和这套幻灯片的章节顺序一致，适合按本页章号复习。 [Wiley 目录及配套资料](https://bcs.wiley.com/he-bcs/Books?action=contents&bcsId=11228&itemId=1119320917)
- **Operating Systems: Three Easy Pieces（OSTEP）**　Remzi H. 和 Andrea C. Arpaci-Dusseau。作者也把它称作 *the black book*。想读英文例子，可以从 Processes、Concurrency and Threads、I/O Devices 这几处开始。 [作者公开章节](https://pages.cs.wisc.edu/~remzi/OSTEP/)
- **xv6 教材**　想对照第 2 章课件里的 RISC-V 系统调用示例，读第 4 章的小节 *Code: Calling system calls*，从 `ecall` 跟到内核分派。 [MIT xv6 RISC-V 教材](https://pdos.csail.mit.edu/6.S081/2025/xv6/book-riscv-rev5.pdf)

这是课外自学路线。全程建议 **46.5 小时**，可分段阅读。正文里的机制说明、数据和图表能独立使用。以上教材供继续追问或查实现时参考。
