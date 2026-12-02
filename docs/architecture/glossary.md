# 计算机组成原理中英术语表

| 术语 | 一句话 |
| --- | --- |
| 指令集架构（Instruction Set Architecture，ISA） | 软件与处理器之间的约定，规定指令、寄存器和可观察行为。 |
| 微架构（Microarchitecture） | 实现同一 ISA 的内部组织，如流水线、缓存和执行单元。 |
| RV64I | 64 位整数基础指令集。M 扩展提供乘除法等指令。 |
| 寄存器（Register） | CPU 中直接保存少量操作数或状态的位置。 |
| 主存（Main Memory） | 容纳运行中程序使用的指令和数据，处理器按地址读写，通常由 DRAM 实现。 |
| 字节编址（Byte Addressing） | 每个地址对应一个字节。占用 8 字节的连续数组元素，其起始地址相差 8。 |
| 程序计数器（Program Counter，PC） | 指明取指位置的架构状态。 |
| 体系结构状态（Architectural State） | 指令集规定、程序能够观察的状态，包括 PC、寄存器以及可访问的内存。 |
| 立即数（Immediate） | 指令编码中直接携带的数。用途决定如何扩展和使用。 |
| 指令译码器（Instruction Decoder） | 读取机器字的字段，认出指令要做的操作及其操作数来源。 |
| 接口 ABI（Application Binary Interface） | 规定已编译程序怎样传参、返回、使用堆栈和与其他程序协作。 |
| 调用者保存 / 被调用者保存（Caller-saved / Callee-saved） | 前者由需要保留旧值的调用者保存。后者由要改它的被调函数恢复。 |
| 延迟绑定（Lazy Binding） | 动态链接时将符号的最终地址留到第一次调用再解析。 |
| 二进制补码（Two's Complement） | 用固定字长表示有符号整数，使加减可共用二进制加法器。 |
| 符号扩展（Sign Extension） | 给补码整数增加位数时，用原符号位填高位。 |
| IEEE 754 | 定义浮点格式、舍入、特殊值与运算行为的一组标准。 |
| 阶码 / 有效数（Exponent / Significand） | 浮点数中分别控制量级和有效数字。 |
| ULP（Unit in the Last Place） | 所讨论范围内，相邻浮点表示的间距。 |
| 时钟周期（Clock Period） | 一拍所用时间。频率是周期的倒数。 |
| CPI（Cycles Per Instruction） | 每条完成指令平均需要的周期数。 |
| 功耗墙（Power Wall） | 电压和散热的限制，使继续提高频率的代价过高。 |
| 动态指令（Dynamic Instruction） | 一条指令在某次运行中的一次实际执行。循环指令每执行一次就计一次。 |
| IPC（Instructions Per Cycle） | 每拍平均完成多少条指令。 |
| 延迟 / 吞吐量（Latency / Throughput） | 单项任务完成需多久 / 单位时间内共完成多少项。 |
| 瓶颈（Bottleneck） | 供给能力限制整体速度的环节。改善它之后，瓶颈可能转到另一环节。 |
| 数据通路（Datapath） | 负责传递、计算及存储指令数据的硬件。 |
| 控制信号（Control Signal） | 选择数据路径、ALU 操作及能否写入状态的信号。 |
| ALU（Arithmetic Logic Unit） | 执行算术和逻辑运算的部件。 |
| 多路选择器（Multiplexer，Mux） | 根据选择信号将其中一个输入送往输出。 |
| 流水线（Pipeline） | 多条指令分处不同阶段，彼此重叠执行。 |
| 前递 / 停顿 / 清空（Forwarding / Stall / Flush） | 提前传出已产生的值 / 暂时保持当前指令 / 取消错误方向的指令。 |
| RAW（Read After Write） | 后一条指令确实需要前一条写入的新值。 |
| 分支预测（Branch Prediction） | 提前猜测控制流，让取指继续。结果稍后需要核对。 |
| Cache（高速缓存） | 保存近期内存内容的副本，常按整行装入。 |
| Cache Line / Block | 缓存与下层交换数据的基本单位。 |
| Tag / Index / Offset | 标记区分内存块，索引找到组，偏移选择块内位置。 |
| 组相联（Set Associative） | 一块只能放入一组，但该组允许多个候选位置。 |
| LRU（Least Recently Used） | 无空位时选择最久没被使用的块。命中也刷新次序。 |
| 写回 / 写直达（Write Back / Write Through） | 更新缓存后延迟写下层 / 同时把写操作向下层传播。 |
| AMAT（Average Memory Access Time） | 经各级命中和缺失计权后得到的每次访存平均时间。 |
| TLB（Translation Lookaside Buffer） | 缓存地址翻译和权限信息。 |
| 缓存一致性（Cache Coherence） | 约束多份副本对同一位置读写的可见性。 |
| SIMD / SIMT | 一条指令操作多个数据通道 / 用多个逻辑线程表达、硬件成组调度的模型。 |
| 归约（Reduction） | 把多个局部值以加法、最大值等运算合成一个结果。 |
| Roofline（屋顶线模型） | 用带宽与峰值算力共同估算性能上限。 |

## 位级运算与程序布局

| 术语 | 一句话 |
| --- | --- |
| 部分积（Partial Product） | 竖式乘法中，一个乘数位贡献的、按该位权重对齐的一行。 |
| 子字并行（Subword Parallelism） | 把一个宽操作数分成较窄的通道，让每个通道独立计算。 |
| 饱和运算（Saturating Arithmetic） | 结果超出范围时取相应边界值，例如无符号 8 位亮度超过 255 时取 255。 |
| 规格化（Normalization） | 把浮点有效数字移回规定范围，同时反向调整指数来保持数值。 |
| 对阶（Exponent Alignment） | 浮点加减前，将两个有效数字写到相同的指数下。 |
| U 格式（U-type） | RISC-V 的一种指令编码格式，指令中携带构造高位值所需的 20 位字段。 |
| 移位量（Shift Amount，shamt） | 指示指令把位模式移动多少位。字段宽度取决于指令和操作位宽。 |
| 字运算（Word Operations） | RV64 中部分操作只计算低 32 位，再把 32 位结果按规定符号扩展为 64 位。 |
| 指令地址对齐（IALIGN） | 指令起始地址的对齐要求。只支持标准 32 位长度编码时是 32 位，支持 16 位压缩指令时可以是 16 位。 |
| 伪指令（Pseudoinstruction） | 汇编器接受的便捷写法，展开成真实指令。具体是否展开多条取决于内容和工具。 |
| 调用约定（Calling Convention） | 规定调用时参数进哪里、谁保存各寄存器、结果从哪里返回。 |
| 栈帧（Stack Frame） | 一次函数调用在栈里占用的空间，可能存放返回地址、被保存的寄存器与局部数据。 |
| 字段偏移 / 填充（Field Offset / Padding） | 字段距对象起点的字节数 / 为满足对齐规则而留出的字节。 |
| 重定位（Relocation） | 目标位置确定后，按规则回填指令中的地址、位移等字段。 |
| 可加载段（Loadable Segment） | 可执行文件为装载器描述的一段映射，包含位置、大小和权限。 |
| 加载保留与条件存储（LR/SC） | 先建立保留，再尝试有条件写入。条件存储可能失败，程序按规则检查和重试。 |
| 产生与传播（Generate / Propagate） | 加法器中的位是否自产进位、是否把低位来的进位送上去。 |
| 恢复余数法（Restoring Division） | 每步试减，若结果不能保留就恢复余数，并把本位商写为 0。 |
| 次正规数（Subnormal） | 浮点阶码字段为 0、尾数字段非 0 的有限值，允许比最小规格化数更接近零。 |
| 保护位 / 舍入位 / 粘滞位（Guard / Round / Sticky） | 保留位以下的前两位及后续位是否出现过 1，供舍入判断。 |
| 相消（Cancellation） | 两个接近的量相减时，高位互相抵消，原数据舍入误差可能显得很大。 |
| 融合乘加（Fused Multiply-add，FMA） | 计算乘积与加数的和，按约定在最终结果处一次舍入。 |

## 数据通路与流水线

| 术语 | 一句话 |
| --- | --- |
| 写使能（Write Enable） | 到采样边沿时，决定寄存器是否记录新值。 |
| 关键路径（Critical Path） | 在处理器时序中指决定最短时钟周期的最长有效信号路径。任务图里则指最长依赖链。 |
| 有效位（Valid Bit） | 指明某个缓存行或流水寄存器当前是否携带可用数据。具体作用看所在部件。 |
| 泡泡（Bubble） | 保持时序向前走但不让该周期里的空操作更新机器状态。 |
| 精确异常（Precise Exception） | 处理器把异常呈现得像停在某个顺序指令边界，较晚指令的状态更新没有提交。 |
| 重排序缓冲（Reorder Buffer，ROB） | 在典型乱序机中跟踪在途指令，帮助按序提交与维护正确的异常边界。 |
| 分支目标缓冲（Branch Target Buffer，BTB） | 缓存分支或跳转的目的地址，帮助取指阶段尽早得到候选 PC。 |
| 时钟到输出（Clock-to-Q） | 有效时钟沿到触发器的新输出稳定的时间。 |
| 建立时间与保持时间（Setup Time / Hold Time） | 接收触发器要求输入在采样沿之前和之后各稳定多长时间。 |
| 立即数生成器（Immediate Generator，ImmGen） | 按指令格式取出、重排并扩展立即数字段。 |
| 有限状态机（Finite-State Machine，FSM） | 用有限个状态记住当前阶段，再据输入和状态产生控制信号。 |
| 指令寄存器（Instruction Register，IR） | 保存本次从指令存储器取到的机器字，供后续周期使用。 |
| 存储器数据寄存器（Memory Data Register，MDR） | 在多周期模型中暂存从存储器读出的数据。 |
| 级间寄存器（Pipeline Register） | 保存这一拍交给下一流水级的数据、控制信号和有效位。 |
| 分支历史表（Branch History Table，BHT） | 保存分支方向的历史或计数器状态，供后续取指预测。 |
| 饱和计数器（Saturating Counter） | 加减碰到最大或最小值时停在边界，用于在连续观察后改变分支预测。 |
| 读后写与写后写（Write After Read / Write After Write，WAR / WAW） | 两条指令复用同一个寄存器名字时可能产生的次序约束，可用重命名解除。 |
| 寄存器映射表（Register Alias Table，RAT） | 在重命名阶段记录架构寄存器当前指向的物理寄存器。 |
| 发射包（Issue Packet） | 在静态多发射设计中，可以在同一拍发射的一组指令。各槽位有操作和依赖限制。 |

## 内存与并行

| 术语 | 一句话 |
| --- | --- |
| MSI（Modified / Shared / Invalid） | 用三种状态描述写失效一致性中的本地副本及权限。 |
| 内存一致性模型（Memory Consistency Model） | 规定不同线程可以以什么顺序观察内存读写。 |
| 写回缓冲（Write-back Buffer） | 暂存要写回下一层的旧行，让某些缓存操作可继续。 |
| 缺失状态记录（MSHR） | 记住未完成的缓存行请求、要唤醒的访问及相关状态。 |
| 影子缓存（Shadow Cache） | 分析时同时模拟的参考缓存。比较实际和它的命中，可区分不同来源的缺失。 |
| PTE（Page Table Entry） | 页表中的一条记录，可指向下一层页表或映射到物理页框。 |
| Sv39 | RISC-V 的一种虚拟内存模式，普通页采用三级页表，每级 9 位索引。 |
| 行缓冲（Row Buffer） | DRAM 活动行读出后所在的位置，后续可直接在该行选列。 |
| SECDED | 单错纠正、双错检测。扩展汉明码常用全字校验位区分单错与双错。 |
| 预充电（Precharge） | DRAM 关闭当前活动行并准备好再次激活的操作。 |
| 同时多线程（Simultaneous Multithreading，SMT） | 一个物理核心从多条逻辑线程选择指令，共享执行资源。 |
| SISD（Single Instruction, Single Data） | 单一指令流逐项处理数据的模型。 |
| 流式多处理器（Streaming Multiprocessor，SM） | GPU 上调度线程束、共享本地执行和存储资源的一组硬件。 |
| 线程束（Warp） | GPU 将一批逻辑线程一起调度的单位。 |
| 双精度矩阵乘法（DGEMM） | 双精度通用矩阵乘法。常见库接口对乘积和已有输出矩阵分别缩放后相加。 |
| 分支分歧（Branch Divergence） | 一组线程遇到分支走向不同路径，需要分别处理各路径的活跃通道。 |
| 合并访存（Coalesced Access） | 将多个线程落在相同传输段的请求合并，减少下层事务。 |
| 二分带宽（Bisection Bandwidth） | 把互连划为节点数相同的两半，所有这类切割里最小的跨边带宽。 |
| All-reduce | 多个参与者先归约各自的值，每个参与者都收到归约结果。 |

## 随教材补读时常见的词

| 术语 | 一句话 |
| --- | --- |
| 帧缓冲区（Frame Buffer） | 保存一幅可供显示系统读取的像素数据。 |
| 片上系统（System on a Chip，SoC） | 把处理器和其它系统部件集成在一颗芯片上。 |
| ASCII / UTF-8 | ASCII 给常见英文字符编号；UTF-8 把 Unicode 码点编码成一个或多个字节，并保留 ASCII 的单字节形式。 |
| 原子比较交换（Compare and Swap，CAS） | 值仍等于预期值时才替换，并使比较与替换作为不可分割的操作。 |
| 获取／释放（Acquire / Release） | 交接共享数据时两侧的内存顺序约束，分别约束获取之后与释放之前的访问。 |
| 即时编译（Just-in-Time Compilation，JIT） | 在程序运行期间把常用代码编成机器代码。 |
| 进位保存（Carry Save） | 多个部分积先压成和与进位两组，最后才做需要跨位传播的加法。 |
| 不恢复除法（Nonrestoring Division） | 允许暂时保留负的部分余数，并在下一轮用加或减补偿。 |
| 保留站（Reservation Station） | 记录还在等操作数或执行资源的指令。 |
| 指令级并行（Instruction-Level Parallelism，ILP） | 同一指令流内，独立指令可以重叠推进的程度。 |
| 微指令（Microinstruction） | 描述控制器一步需要送出的内部信号及后续控制路线。 |
| 虚拟索引、物理标记（Virtually Indexed, Physically Tagged，VIPT） | 地址翻译与组索引可并行，命中最终用物理标记确认。 |
| 地址空间标识（Address Space Identifier，ASID） | 给不同地址空间里的翻译条目分配标识，避免把相同虚拟页号混用。 |
| MTTF / MTTR | 平均故障前时间 / 平均恢复时间。简单交替模型可据此估算可用性。 |
| 影子页表（Shadow Page Table） | 由虚拟机管理程序维护，合并客户机地址翻译和宿主机实际映射。 |
| RAID | 多块磁盘组成一套存储，按所用级别提供分条、冗余或两者。 |
| 伪共享（False Sharing） | 两个核心修改同一缓存行中的不同变量，也可能引起缓存行反复转移。 |
| 非均匀内存访问（Non-Uniform Memory Access，NUMA） | 多颗处理器可共享地址空间，但本地和远端内存的代价不同。 |
| 流式内核（Kernel） | 主机启动的一段设备计算函数，通常由一组线程执行。 |
| 压缩稀疏行（Compressed Sparse Row，CSR） | 用行偏移、列号和值保存矩阵中的非零元素。 |
| 强扩展／弱扩展（Strong Scaling / Weak Scaling） | 分别固定总工作量、固定每个处理器的工作量来衡量加机器后的性能。 |
