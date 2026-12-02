# 计算机组成原理中英术语表

| 术语 | 一句话 |
| --- | --- |
| 指令集架构（Instruction Set Architecture，ISA） | 软件与处理器之间的约定，规定指令、寄存器和可观察行为。 |
| 微架构（Microarchitecture） | 实现同一 ISA 的内部组织，如流水线、缓存和执行单元。 |
| RV64I | 64 位整数基础指令集。M 扩展提供乘除法等指令。 |
| 寄存器（Register） | CPU 中直接保存少量操作数或状态的位置。 |
| 程序计数器（Program Counter，PC） | 指明取指位置的架构状态。 |
| 立即数（Immediate） | 指令编码中直接携带的数。用途决定如何扩展和使用。 |
| 接口 ABI（Application Binary Interface） | 规定已编译程序怎样传参、返回、使用堆栈和与其他程序协作。 |
| 调用者保存 / 被调用者保存（Caller-saved / Callee-saved） | 前者由需要保留旧值的调用者保存。后者由要改它的被调函数恢复。 |
| 二进制补码（Two's Complement） | 用固定字长表示有符号整数，使加减可共用二进制加法器。 |
| 符号扩展（Sign Extension） | 给补码整数增加位数时，用原符号位填高位。 |
| IEEE 754 | 定义浮点格式、舍入、特殊值与运算行为的一组标准。 |
| 阶码 / 有效数（Exponent / Significand） | 浮点数中分别控制量级和有效数字。 |
| ULP（Unit in the Last Place） | 所讨论范围内，相邻浮点表示的间距。 |
| 时钟周期（Clock Period） | 一拍所用时间。频率是周期的倒数。 |
| CPI（Cycles Per Instruction） | 每条完成指令平均需要的周期数。 |
| IPC（Instructions Per Cycle） | 每拍平均完成多少条指令。 |
| 延迟 / 吞吐量（Latency / Throughput） | 单项任务完成需多久 / 单位时间内共完成多少项。 |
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
