# 操作系统中英术语表

把每组含义放在一起查。例题保留常见英文写法，便于对照教材、文档和工具输出。

## 程序如何运行

| 术语 | 一句话解释 |
| --- | --- |
| 操作系统（Operating System，OS） | 提供公共服务并管理共享资源的软件。 |
| 内核（Kernel） | 实现核心资源管理和特权操作的部分。 |
| 用户态 / 内核态（User Mode / Kernel Mode） | CPU 施行不同权限限制的执行模式。 |
| 中断（Interrupt） | 通常由外部设备或计时器触发的异步事件。 |
| 同步异常（Exception） | 当前执行的指令触发的事件，例如缺页。 |
| 系统调用（System Call） | 用户程序进入受控的内核服务入口。 |
| API / ABI | API 是面向代码的接口。ABI（Application Binary Interface）规定已编译代码怎样传参、返回、链接和配合。 |
| Shell | 解析命令、参数和管道等内容的程序，也称命令解释器。 |
| POSIX | 一组标准化的操作系统接口规范，许多 Unix 风格的系统和工具使用它。 |
| 驱动（Device Driver） | 实现系统接口与特定设备之间的操作。 |
| 进程（Process） | 运行中的程序以及系统为它记录的身份、资源和状态。 |
| 进程控制块（Process Control Block，PCB） | 内核管理进程状态及其资源时查阅的数据结构。 |
| 寄存器（Register） | CPU 内用于保存少量执行状态或数据的位置。 |
| 程序计数器（Program Counter，PC） | 保存与下一步执行有关的指令地址的寄存器。 |
| 线程（Thread） | 有独立执行现场、能单独推进的一条执行线。 |
| 线程控制块（Thread Control Block，TCB） | 内核记录线程状态的数据结构，也可记录用于恢复执行的内核栈指针。 |
| 线程局部存储（Thread-Local Storage，TLS） | 同一变量名可对每条线程有独立值的存储机制。 |
| 上下文切换（Context Switch） | 保存旧任务执行现场、恢复新任务执行现场。 |
| 陷阱帧（Trap Frame） | 陷阱入口记录的被打断现场，供内核在异常或中断处理结束后恢复。 |
| 就绪 / 运行 / 阻塞（Ready / Running / Waiting） | 分别表示等 CPU、正在使用 CPU、等所需事件。等待要看缺的是哪种条件。 |
| IPC（Interprocess Communication） | 进程间通信，如共享内存、消息和管道。 |
| 写时复制（Copy-on-Write，COW） | 先共享底层数据，写入时才为写者做必要的复制。 |

## CPU 与同步

| 术语 | 一句话解释 |
| --- | --- |
| 并发 / 并行（Concurrency / Parallelism） | 并发描述同一时间段内多项工作有进展。并行描述同一时刻多项工作都在执行。 |
| 分派（Dispatch） | 把 CPU 交给调度器选中的执行对象。 |
| 抢占（Preemption） | 任务尚能继续运行，调度器已收回它对 CPU 的使用。 |
| CPU 执行段（CPU burst） | 一段直到主动等待或结束之前所需的 CPU 工作量。抢占可以把它拆成多次执行。 |
| 时间片（Time Quantum） | 某些调度机制下任务一轮连续使用 CPU 的配额。 |
| FCFS / SJF / SRTF | 分别按先到、最短下一段 CPU 工作、最短剩余 CPU 工作来选任务。SRTF 允许抢占。 |
| RR（Round Robin） | 时间片用完后仍可运行的任务回到就绪队列尾部。 |
| MLFQ（Multi-Level Feedback Queue） | 按任务行为调整优先级和队列的调度方法。 |
| 周转、等待、响应（Turnaround, Waiting, Response Time） | 分别关注到达到完成、在就绪队列等待的累计时间、到达到第一次获得 CPU。 |
| 竞态（Race Condition） | 结果依赖事件执行时序，某些顺序会让程序违反预期。 |
| 临界区（Critical Section） | 访问共享资源的那段代码，需要遵守排他或同步约束。 |
| 原子性（Atomicity） | 在讨论的接口和观察范围里，一项操作作为不可分割的一步生效。 |
| CAS / TAS（Compare-and-Swap / Test-and-Set） | 原子读改写操作。CAS 在值与预期相同时更新，TAS 读取旧标志并置位。 |
| 互斥锁（Mutex） | 对共享资源建立至多一个持有者的访问规则。 |
| 自旋锁（Spinlock） | 等锁时继续在 CPU 上反复检查。 |
| 信号量（Semaphore） | 通过等待和增加许可，表示资源个数或事件配额。 |
| 条件变量（Condition Variable） | 让线程睡眠等待共享谓词有机会变真，醒来后持锁再检查。 |
| 管程（Monitor） | 将共享状态、访问它的操作和同步规则组织在一起。 |
| 死锁（Deadlock） | 一组参与者互相等资源或事件，不能靠组内当前操作继续。 |
| 饥饿（Starvation） | 其他参与者在推进，但某个参与者持续得不到机会。 |
| 安全状态（Safe State） | 在给定最大需求与资源模型下，存在一条让所有进程完成的顺序。 |
| 资源分配图 / 银行家算法 | 图用请求边、分配边呈现谁在等和谁在持有。Banker’s Algorithm（银行家算法）先模拟分配，安全性检查通过后才批准。 |

## 内存

| 术语 | 一句话解释 |
| --- | --- |
| 虚拟地址 / 物理地址（Virtual / Physical Address） | CPU 为进程操作的地址与硬件实际访问的主存地址，由映射联系起来。 |
| MMU（Memory Management Unit） | 按映射与权限规则处理地址转译的硬件。 |
| 页 / 页框（Page / Frame） | 虚拟空间和物理内存中同一粒度的块。页号是虚拟的，页框号是物理的。 |
| 页内偏移（Page Offset） | 一页内从开头量到目标字节的距离，分页转译时直接保留。 |
| 页表与页表项（Page Table / Page Table Entry，PTE） | 保存虚拟页到物理页框的映射与权限信息。 |
| 快表（Translation Lookaside Buffer，TLB） | 缓存近期地址转译。TLB miss 后还可从页表取得仍有效的映射。 |
| 地址空间标识（Address Space Identifier，ASID） | 在快表查询时区分不同地址空间的同号虚拟页。 |
| 按需分页（Demand Paging） | 等实际访问有需要时再让对应页进入可用状态。 |
| PTE（Page Table Entry） | 一条页表记录，可存放页框号、权限、有效与访问状态。 |
| PFF（Page Fault Frequency） | 按时间窗口观测缺页频率，用于决定是否调整帧数。 |
| 缺页异常（Page Fault） | 当前地址访问无法按页表直接完成时进入内核的异常。处理可能需要建立映射、读入页面或拒绝访问。 |
| 访问位 / 脏位（Reference Bit / Dirty Bit） | 分别记录页面在这轮是否被访问、内容是否改动。 |
| 时钟置换（Clock） | 按环形顺序检查页框，用访问位给最近用过的页一次机会。 |
| 脏页（Dirty Page） | 内容已改动；针对有后备存储的页，回收前可能需要写回。 |
| 工作集（Working Set） | 在近期窗口中实际访问的一组页。 |
| 抖动（Thrashing） | 页面频繁换入换出，程序大部分时间耗在处理缺页。 |

## I/O 和文件

| 术语 | 一句话解释 |
| --- | --- |
| 轮询（Polling） | CPU 或软件主动检查设备状态。 |
| 中断合并（Interrupt Coalescing） | 将多个设备完成事件合批通知，减少中断次数。 |
| 直接内存访问（Direct Memory Access，DMA） | 设备控制器在配置后按规则传输数据，减少 CPU 逐字节搬运工作。 |
| FTL（Flash Translation Layer） | SSD 内将逻辑地址映射到闪存物理位置的机制。 |
| RAID（Redundant Array of Independent Disks） | 将多个盘组合，通过条带、镜像或校验等技术获得性能或容错。 |
| 阻塞 / 同步（Blocking / Synchronous） | 阻塞关注调用者是否等待。同步关注操作完成怎样与调用者的流程协调。看具体 API 的语义。 |
| 缓冲 / 缓存（Buffer / Cache） | 缓冲为速率或粒度不匹配的交接暂存数据，缓存留住数据以减少未来重复工作。同一块内存可兼任。 |
| Spooling（假脱机） | 把交给慢设备的作业排入队列，例如先保存打印作业，等待打印机处理。 |
| 文件描述符（File Descriptor，FD） | 进程操作已打开对象时用的小整数索引，在 Windows API 中可见不同的 handle 机制。 |
| 打开文件描述（Open File Description） | POSIX 中代表某次打开的内核对象，管理偏移及状态标志，可以由多个 FD 引用。 |
| inode | Unix 风格文件系统中描述文件元数据和块映射的结构。 |
| 目录项（Directory Entry / Dentry） | 把目录里的名字与相应文件对象联系起来。Linux VFS 的 dentry 还承担名字查找缓存的职责。 |
| 硬链接 / 符号链接（Hard Link / Symbolic Link） | 硬链接是同一文件对象的另一个目录名字。符号链接保存要解析的路径。 |
| ACL（Access Control List） | 记录哪些主体享有哪些访问权限。 |
| mmap / MAP_SHARED / MAP_PRIVATE | 建立地址映射的接口，后两者用于区分共享模式和私有修改的模式。 |
| Extent（区段） | 用一个起点及长度表示一段连续文件块映射。 |
| FAT / 位图（Bitmap） | FAT 用表项串起数据簇。位图用位表示单位的空闲或占用状态。 |
| Page Cache（页缓存） | 在主存里保存文件数据，避免每次访问都直接碰设备。 |
| Journal / Commit（日志 / 提交） | 文件系统把计划落盘的修改记录到日志，提交规定崩溃后哪些事务可重放。 |
| Write Barrier / Flush（写屏障 / 缓存刷新） | 写屏障规定数据必须持久化的先后关系。刷新可使此前写入设备易失缓存的数据持久化。 |
| Checkpoint（检查点） | 对日志文件系统，指把已提交的更新写回正式位置。正式位置全部落稳后可回收对应日志空间。 |
| Torn Write（写入撕裂） | 一次写入只持久化了其中一部分，留下新旧内容混合的存储单元。 |
| 分区 / 卷 / 挂载点（Partition / Volume / Mount Point） | 依次用于描述设备地址范围、可作为存储对象使用的逻辑单位、命名空间里的接合位置。 |
| 稀疏文件（Sparse File） | 一些逻辑区间没有实际分配数据块，读取这些空洞通常得到零。 |
| 挂载命名空间（Mount Namespace） | 定义一组进程所见的挂载拓扑。 |
| RAID 写洞（Write Hole） | 数据与校验更新因中断落盘而不同步，破坏冗余一致性。 |
| VFS（Virtual File System） | 用统一机制衔接路径操作和不同文件系统实现。 |
| 超级块（Superblock） | 文件系统级别的关键描述，例如布局、特性和根对象信息。 |

[回到课程](index.md) · [看机制速查](cheatsheet.md)
