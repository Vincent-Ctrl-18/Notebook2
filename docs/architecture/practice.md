# Cache 动手实验

同样一串请求，只改相联度就可能改变命中次数。先猜 0x00 和 0x08 会不会互相挤掉，再按「下一次访问」核对。地址用十进制或 <code>0x</code> 十六进制，可用逗号、顿号或空格分开。

<link rel="stylesheet" href="../assets/css/system-figures.css">

<form id="cache-controls" class="cache-lab study-jump-target" data-cache-lab>
  <div class="cache-lab-inputs">
    <label>数据容量（B）
      <select name="capacity"><option value="8">8</option><option value="16">16</option><option value="32">32</option><option value="64">64</option></select>
    </label>
    <label>块长（B）
      <select name="block"><option value="2">2</option><option value="4" selected>4</option><option value="8">8</option><option value="16">16</option></select>
    </label>
    <label>每组路数
      <select name="ways"><option value="1">1（直接映射）</option><option value="2">2</option><option value="4">4</option></select>
    </label>
  </div>
  <label for="cache-lab-addresses">访问地址</label>
  <input id="cache-lab-addresses" name="addresses" value="0x00, 0x08, 0x00, 0x08, 0x04" spellcheck="false" maxlength="400" required>
  <div class="cache-lab-actions">
    <button class="md-button" type="button" data-cache-loop>载入四次求和访存</button>
    <button class="md-button md-button--primary" type="submit">开始新一轮</button>
    <button class="md-button" type="button" data-cache-prev disabled>上一次访问</button>
    <button class="md-button" type="button" data-cache-next disabled>下一次访问</button>
  </div>
  <p role="status" data-cache-status>模型按组内最近最久未用（LRU）替换，只模拟读取。</p>
  <div class="cache-address-field" data-cache-address></div>
  <div class="cache-lab-trace" data-cache-trace></div>
</form>

<script src="../assets/js/cache-lab.js" defer></script>

## 两轮对比

1. 先用默认的 8 B、4 B 块和一路开始。前四次访问的两个块一直争同一个组，第五次使用另一个组。五次都缺失。
2. 保持地址和容量，改成两路再开始。两个块可以同时留在组内，第三、第四次命中。最后请求新块，组内最久没用的块 0 被换出。
3. 「组内块」按从旧到新显示。尝试把第五个地址改为 0x02，看看它是否需要新块，以及块内偏移是否会改变命中。

想复算每个字段，回到[存储层次](ch05-memory-hierarchy.md)。

## 串讲练习｜同一个求和循环，为什么可能需要 46 拍

做到这道题，可以把[汇编](ch02b-assembly-programs.md)、[流水线](ch04b-pipeline.md)和[缓存](ch05-memory-hierarchy.md)里的表合到一起。这个题给出完整的代码、数据和机器模型。

在起点，`a0=0x1000` 指向 4 个连续的有符号 64 位整数，依次是 7、−3、12、4，`a1=4`，`a2=0`。每条指令都是 4 B，只统计循环本身。

~~~asm
loop:
    ld   t0, 0(a0)
    add  a2, a2, t0
    addi a0, a0, 8
    addi a1, a1, -1
    bne  a1, zero, loop
~~~

处理器为五级单发射流水，有前递，紧跟 `ld` 的算术要停 1 拍。分支在 EX 结束时判断，采用永远预测不跳，猜错额外 2 拍。指令缓存假设全部命中。数据缓存每行 16 B，初始为空，可容纳 2 行，缺失额外 6 拍。模型规定三类额外损失彼此不重叠。时钟频率为 500 MHz。

??? success "解答"

    **第一遍只走程序。** 先把累加值、指针、剩余元素写成表。分支判断用的是这一轮**减完**的 `a1`。

    | 轮次 | 向哪里取 | 取出的 t0 | 新的 a2 | 新的 a1 | bne |
    | ---: | --- | ---: | ---: | ---: | --- |
    | 1 | 0x1000 | 7 | 7 | 3 | 跳 |
    | 2 | 0x1008 | −3 | 4 | 2 | 跳 |
    | 3 | 0x1010 | 12 | 16 | 1 | 跳 |
    | 4 | 0x1018 | 4 | 20 | 0 | 不跳 |

    **第二遍只数缓存。** 把地址向下对齐到 16 B 的倍数。头两次都在行 0x1000，后两次都在行 0x1010。冷缓存下是「缺、命中、缺、命中」，共额外 $2\times6=12$ 拍。

    **最后只数执行时间。** 五条指令跑四轮，动态 20 条。理想流水完成要 $20+5-1=24$ 拍。每轮的 `ld→add` 共加 4 拍。前三次跳被猜错，共加 6 拍。最后加缓存缺失 12 拍，结果 $24+4+6+12=46$。每拍 2 ns，所以时间是 **92 ns**。

    **推导批注。** 表里的 20 既碰巧是累加值，也是退休指令数，两者完全独立。要算退休指令，只数实际执行的程序路径。被取到但后来丢弃的错误路径已体现在惩罚里，别再把它们加进指令数。

改一处再手算。保持数据连续，把缓存行从 16 B 改成 8 B。访问次数、退休指令数和分支错误数都没变，但数据读变成四个不同行的首次访问，所以比原模型多两次缺失，增加 12 拍。回到[地址输入区](#cache-controls)，点「载入四次求和访存」就会得到 32 B、一路、16 B 块的冷缓存。点四次「下一次访问」，观察第二个地址只改了块内偏移。再把块长改为 8 B，点「开始新一轮」重走四次，看看原来属于偏移的那一位现在起什么作用。也可以直接粘贴这四个地址：

```text
0x1000、0x1008、0x1010、0x1018
```
