---
search:
  exclude: true
---

# 编译原理参考资料

正文和题目可以独立阅读。课件的 p. 指 PDF 从封面开始数的物理页，第 10–12 章按同一合册连续编号。龙书另外标出书页上印的页码，便于拿不同版本核对。

## 动手编译一行程序 { #mini-compiler }

[动手练习](first-compiler.md)借鉴 [MIT 6.035 Computer Language Engineering，2010 春季项目安排](https://ocw.mit.edu/courses/6-035-computer-language-engineering-spring-2010/pages/projects/) 中分阶段交付和用测试输入核对结果的做法。这里的练习代码独立编写，语言缩小到一条赋值语句，采用本课第 1 章的表达式、第 5 章的递归子程序和第 12 章的累加器指令。MIT 使用的 Decaf 语言、工具链和工程要求均不列入本课考查范围。

## 课件原图与读图练习 { #original-figures }

每个链接都回到所在章节，括号内为课件页码。第 7 章和第 12 章可以逐步检查查表与执行过程。第 2、9、12 章的三幅重绘图用同一份输入并排比较不同解释或方案。

| 章 | 课件里的图 |
| --- | --- |
| 1 | [单词和表项](ch01-introduction.md#cmp01-scanner)（19）· [补入类型转换](ch01-introduction.md#cmp01-coercion)（26）· [单遍扫描](ch01-introduction.md#cmp01-single-pass)（39）· [编译器移植](ch01-introduction.md#cmp01-retarget)（53） |
| 2 | [标识符的语法图](ch02-formal-languages.md#cmp02-name)（18）· [一元与二元减号](ch02-formal-languages.md#cmp02-prefix)（54，重绘）· [两种 if 配对](ch02-formal-languages.md#cmp02-dangling)（61） |
| 3 | [非确定的转移](ch03-finite-automata.md#cmp03-branch)（15）· [空移有环](ch03-finite-automata.md#cmp03-epsilon)（40）· [比较状态](ch03-finite-automata.md#cmp03-split)（47）· [从路径写规则](ch03-finite-automata.md#cmp03-to-grammar)（56）· [消去状态](ch03-finite-automata.md#cmp03-eliminate)（69） |
| 4 | [指向符号表的属性字](ch04-lexical-analysis.md#cmp04-pointer)（12）· [扫描器的多条分支](ch04-lexical-analysis.md#cmp04-multi)（20） |
| 5 | [消去左递归](ch05-top-down-parsing.md#cmp05-rewrite)（15）· [else 所在的冲突格](ch05-top-down-parsing.md#cmp05-else)（32） |
| 6 | [从栈顶找句柄](ch06-bottom-up-parsing.md#cmp06-split)（6）· [简单优先表](ch06-bottom-up-parsing.md#cmp06-simple)（14）· [算符优先表](ch06-bottom-up-parsing.md#cmp06-operators)（19） |
| 7 上 | [句柄与活前缀](ch07-lr-parsing.md#cmp07-prefix)（22）· [两个 d 的去处](ch07-lr-parsing.md#cmp07-branches)（32）· [空产生式](ch07-lr-parsing.md#cmp07-empty)（39）· [乘号列冲突](ch07-lr-parsing.md#cmp07-dual)（45）· [LR 查表练习](ch07-lr-parsing.md#lr-walkthrough) |
| 7 下 | [展望符与同心集](ch07b-lr1-lalr.md#cmp07-context)（73）· [合并后的状态编号](ch07b-lr1-lalr.md#cmp07-renumber)（77）· [报错时机](ch07b-lr1-lalr.md#cmp07-delay)（91）· [移进 else](ch07b-lr1-lalr.md#cmp07-if)（106） |
| 8 | [综合属性](ch08-syntax-directed-translation.md#cmp08-synth)（20）· [继承属性](ch08-syntax-directed-translation.md#cmp08-inherit)（23）· [后缀式](ch08-syntax-directed-translation.md#cmp08-postfix)（32）· [循环中的两条回边](ch08-syntax-directed-translation.md#cmp08-loop)（63） |
| 9 | [数据区](ch09-runtime-storage.md#cmp09-areas)（7）· [声明嵌套](ch09-runtime-storage.md#cmp09-scope)（13）· [活动记录](ch09-runtime-storage.md#cmp09-record)（20）· [数组单块与多块](ch09-runtime-storage.md#cmp09-rows)（24，重绘） |
| 10 | [变长名字](ch10-symbol-tables.md#cmp10-lexemes)（7）· [按种属看表项](ch10-symbol-tables.md#cmp10-fields)（9）· [查找树](ch10-symbol-tables.md#cmp10-index)（12）· [数组信息向量](ch10-symbol-tables.md#cmp10-array)（15）· [子表入口](ch10-symbol-tables.md#cmp10-display)（20） |
| 11 | [求余循环](ch11-code-optimization.md#cmp11-remainder)（34）· [不可达指令](ch11-code-optimization.md#cmp11-gap)（35）· [优化前后的回边](ch11-code-optimization.md#cmp11-loop)（46） |
| 12 | [四元式与寄存器](ch12-code-generation.md#cmp12-lowering)（51）· [ACC 结果栏](ch12-code-generation.md#cmp12-acc)（64）及[指令纠错](ch12-code-generation.md#acc-repair) · [取数路径](ch12-code-generation.md#cmp12-addresses)（66，重绘）· [编译全过程](ch12-code-generation.md#cmp12-phases)（70） |

## 龙书图号和页码 { #textbook-figures }

采用 Alfred V. Aho、Monica S. Lam、Ravi Sethi 与 Jeffrey D. Ullman 的 *Compilers: Principles, Techniques, and Tools* 英文第 2 版，共 1,038 个 PDF 页面。表中第 1 章比较两种记号，其余各行可直接打开对应的教材插图。课内推导和填表仍采用老师的记法。

| 课程与读图问题 | 教材图号 | 印刷页 | PDF 页 |
| --- | --- | ---: | ---: |
| [第 1 章 · 常量直接写值和查表两种记法](ch01-introduction.md#cmp01-coercion) | 1.7 | 7 | 30 |
| [第 2 章 · 9−5+2 为什么有两个结果](ch02-formal-languages.md#cmp02-two-trees) | 2.6 | 48 | 71 |
| [第 3 章 · 只接受以 abb 结尾的串](ch03-finite-automata.md#cmp03-ending) | 3.24 | 148 | 171 |
| [第 4 章 · 比较符号究竟占几个字符](ch04-lexical-analysis.md#cmp04-relop) | 3.13 | 131 | 154 |
| [第 4 章 · 三个识别器合并后怎样选动作](ch04-lexical-analysis.md#cmp04-lex) | 3.52 | 169 | 192 |
| [第 5 章 · 在递归调用前还是返回后输出减号](ch05-top-down-parsing.md#cmp05-emit) | 2.24 | 71 | 94 |
| [第 5 章 · 从一棵子树找首符号与后继](ch05-top-down-parsing.md#cmp05-sides) | 4.15 | 221 | 244 |
| [第 6 章 · 移进和归约怎样拼出树](ch06-bottom-up-parsing.md#cmp06-grow) | 4.25 | 234 | 257 |
| [第 8 章 · 属性求值要等齐哪些输入](ch08-syntax-directed-translation.md#cmp08-order) | 5.9 | 316 | 339 |
| [第 8 章 · 四元式的空栏和结果栏](ch08-syntax-directed-translation.md#cmp08-quads) | 6.10 | 367 | 390 |
| [第 9 章 · 二维数组按行或按列展开](ch09-runtime-storage.md#cmp09-order) | 6.21 | 382 | 405 |
| [第 9 章 · 变长数组和下一次调用各放在哪](ch09-runtime-storage.md#cmp09-arrays) | 7.8 | 439 | 462 |
| [第 11 章 · 快速排序中能否复用偏移量](ch11-code-optimization.md#cmp11-quick) | 9.3 | 587 | 610 |
| [第 11 章 · 两个名字共用一个减法结点](ch11-code-optimization.md#cmp11-labels) | 8.12 | 534 | 557 |
| [第 11 章 · 数组写入使旧读取失效](ch11-code-optimization.md#cmp11-kill) | 8.14 | 538 | 561 |
| [第 12 章 · 在寄存器和内存之间跟踪当前值](ch12-code-generation.md#cmp12-descriptors) | 8.16 | 546 | 569 |

## 第1章 引论 { #ch01-introduction }

[返回本章](ch01-introduction.md) · 课件：第1章 引论.pdf（共 57 页）

- <span id="ch01-introduction-r1">[1]</span> 1.1 程序的翻译 · 📄 课件 ch1 p.5–14
- <span id="ch01-introduction-r2">[2]</span> 1.2 编译程序的工作过程 · 📄 课件 ch1 p.16–33
- <span id="ch01-introduction-r3">[3]</span> 1.3 编译程序的结构 · 📄 课件 ch1 p.34–36
- <span id="ch01-introduction-r4">[4]</span> 1.4 编译程序的组织形式 · 📄 课件 ch1 p.37–44
- <span id="ch01-introduction-r5">[5]</span> 1.5 编译程序的构造 · 📄 课件 ch1 p.45–56

原正文逐项定位：p.55–56、p.14、p.19、p.18、p.21–22、p.23、p.24、p.26、p.27、p.31、p.32、p.33、p.56、p.35、p.16、p.36、p.39、p.44、p.47、p.48、p.50、p.53、p.54、p.22。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.19。** 看 Scanner 下方的第七个属性字 `<number,4>`，沿第二个字段 `4` 回查右侧符号表，才得到原来的 `60`。第二个属性字对应源串中相邻的冒号和等号，它们已被合成一个 `:=` 单词。语法分析器收到的是这七个单词，随后才把乘法放进加法的右分支。

**读课件 p.53。** 先看第二组图左边上下相接处。上方源码的下格 `L` 接着下方工具的左上格 `L`，说明工具能读这份源码。再看下方工具右上格 `B`，它给出产物的机器指令，因此右边产物的下格填 `B`。产物的左上 `L` 和右上 `B` 仍由上方源码所实现的功能决定。

</details>


## 第2章 形式语言概论 { #ch02-formal-languages }

[返回本章](ch02-formal-languages.md) · 课件：<code>第2章 形式语言概论.pdf</code>（共 84 页）

- <span id="ch02-formal-languages-r1">[1]</span> 2.1 字母表与符号串 · 📄 课件 ch2 p.4–16
- <span id="ch02-formal-languages-r2">[2]</span> 2.2 文法及其分类 · 📄 课件 ch2 p.17–31
- <span id="ch02-formal-languages-r3">[3]</span> 2.3 语言和语法树 · 📄 课件 ch2 p.32–58
- <span id="ch02-formal-languages-r4">[4]</span> 2.4 文法的实用限制 · 📄 课件 ch2 p.59–77
- <span id="ch02-formal-languages-r5">[5]</span> 2.5 分析方法简介 · 📄 课件 ch2 p.78–82

原正文逐项定位：p.3、p.83、p.18、p.24、p.25–31、p.29、p.26、p.30、p.31、p.27–30、p.27、p.28、p.34、p.36、p.38、p.40、p.41、p.43、p.45、82、p.45、p.49、p.50、p.51、p.53、p.54、p.57、p.55、p.58、p.60–62、p.62、p.63、p.68、p.70、p.72、p.74、p.74–75、p.76–77、p.78、p.80、p.81、p.82。


## 第3章 有穷自动机 { #ch03-finite-automata }

[返回本章](ch03-finite-automata.md) · 课件：<code>第3章 有穷自动机.pdf</code>（共 80 页）

- <span id="ch03-finite-automata-r1">[1]</span> 3.1 有穷自动机的形式定义 · 📄 课件 ch3 p.4–17
- <span id="ch03-finite-automata-r2">[2]</span> 3.2 NDFA 到 DFA 的转换 · 📄 课件 ch3 p.18–49
- <span id="ch03-finite-automata-r3">[3]</span> 3.3 正规文法与 FA · 📄 课件 ch3 p.50–56
- <span id="ch03-finite-automata-r4">[4]</span> 3.4 正规表达式与 FA · 📄 课件 ch3 p.57–69
- <span id="ch03-finite-automata-r5">[5]</span> 3.5 正规文法与正规表达式的互转 · 📄 课件 ch3 p.70–79

原正文逐项定位：p.3、p.79、p.6、p.8、p.9、p.9、11、p.13、p.16、p.15、17、p.23、p.26、p.27、p.31–32、p.34、p.40、p.39–40、p.39、p.46、p.47、p.48–49、p.53、p.54、p.55、p.56、p.59、p.60、p.61、p.65、p.66、67、p.66、p.67、p.69、p.72、p.74、p.76、p.77–79。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.39–40。** p.40 状态图中，填 p.39 造表步骤所说的 \(I_b\) 时，先找 \(I_0\) 内标 `b` 的边。\(B\to Z\) 与 \(C\to C\) 各贡献一个目标，得到直接集合 \(\{C,Z\}\)。接着只沿空弧，从 \(C\) 补 \(A\)，再从 \(A\) 补 \(B\)，而 \(A\to C\) 回到已经在集合里的点。填入第一行 `b` 列的是 \(\{A,B,C,Z\}\)。课件把含原终态的子集标成终态，下图的双圈 \(I_2\) 就来自其中的 \(Z\)。

**读课件 p.47。** 在未化简的图上跟踪 `0`，\(F\) 走到非终态 \(G\)，\(G\) 走到终态 \(I\)。两者走一步就有不同的接受结果，所以第一轮的第一项分别记 \(N,T\)。同理，从 \(G,H\) 读 `0` 分别到 \(I,G\)，两者也要拆开。检查 \(I,J\) 则看分组结果，两点读 `0` 都到 \(I\)，读 `1` 都到 \(J\)，于是各给出 \((T,T)\)，可用一个 \(K\) 代表。

**勘误 · p.66–67。** 两页题头沿用 p.65 的 `xy*|yx*y|xyx`，状态图却使用了其他例子。p.66 按弧识别含 `aa` 或 `bb` 的串，p.67 的空移连接只接受空串。

</details>


## 第4章 词法分析 { #ch04-lexical-analysis }

[返回本章](ch04-lexical-analysis.md) · 课件：<code>第4章 词法分析.pdf</code>（共 29 页）

- <span id="ch04-lexical-analysis-r1">[1]</span> 4.1 词法分析器与单词符号 · 📄 课件 ch4 p.2–13
- <span id="ch04-lexical-analysis-r2">[2]</span> 4.2 词法分析程序的设计 · 📄 课件 ch4 p.14–22
- <span id="ch04-lexical-analysis-r3">[3]</span> 4.3 词法分析程序自动生成 · 📄 课件 ch4 p.23–29

原正文逐项定位：p.4、p.28、p.29、p.5、p.12、p.13、p.5、p.11–12、p.7–10、p.16、p.17、p.18、p.19、p.20、p.25、p.21、p.22、p.16–20、p.24、p.27、p.26–27。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.16。** 看“超前搜索”下的 `<>`、`<=`、`<` 三项。以 `x<y` 为例，返回 `x` 时留下第 2 位 `<`，第二轮读到它就可暂记接受位置为第 2 位。探到第 3 位 `y` 后无法扩成双字符运算符，第二轮输出 `<`，第三轮仍从第 3 位 `y` 开始。换成 `x<=y` 时，第 3 位 `=` 扩展成功，暂记位置推进一位，所以第三轮改从第 4 位 `y` 开始。

</details>


## 第5章 自上而下语法分析 { #ch05-top-down-parsing }

[返回本章](ch05-top-down-parsing.md) · 课件：第5章 自上而下语法分析.pdf（共 53 页）

- <span id="ch05-top-down-parsing-r1">[1]</span> 5.0 语法分析的功能及基本思想 · 📄 课件 ch5 p.2–12
- <span id="ch05-top-down-parsing-r2">[2]</span> 5.1 消除左递归的方法 · 📄 课件 ch5 p.13–18
- <span id="ch05-top-down-parsing-r3">[3]</span> 5.2 LL(1) 文法 · 📄 课件 ch5 p.19–28
- <span id="ch05-top-down-parsing-r4">[4]</span> 5.3 确定的 LL(1) 分析器 · 📄 课件 ch5 p.29–38
- <span id="ch05-top-down-parsing-r5">[5]</span> 5.4 递归子程序法 · 📄 课件 ch5 p.39–48
- <span id="ch05-top-down-parsing-r6">[6]</span> 5.5 自上而下分析法归纳 · 📄 课件 ch5 p.49–52

原正文逐项定位：p.6、p.52、p.3–5、p.9、p.11、p.15、p.18、p.21–23、p.24、p.25–27、p.25、p.27、p.30、p.31、p.32、p.35、p.36、p.34、38、p.37、p.38、p.47、p.42、p.43、p.48、p.51。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.27。** 顺着右边找下一个输入。对照虚线框的规则 (2)、(3)，在下方 `E→TE′` 中把目标 `T` 圈起来，右侧余下的 `β` 就是 `E′`。`E′` 取 `+TE′` 时，`T` 后面接 `+`，用规则 (2)。`E′` 取 `ε` 时，`T` 到了 `E` 的末尾，用规则 (3)，沿着 `FOLLOW(E) → FOLLOW(T)` 传下去。单独读 `E` 到结尾会遇到 `#`，而 `F→(E)` 里的 `E` 读完会遇到 `)`，所以这两个符号都传给 `T`。

**读课件 p.32。** `S′` 行的 `else` 格优先填 `S′→else S`，用于演示如何把 `else` 配给最近的尚未配对的 `if`。按原文法的 SELECT 填表时，该格仍有冲突。

</details>


## 第6章 自下而上语法分析 { #ch06-bottom-up-parsing }

[返回本章](ch06-bottom-up-parsing.md) · 课件：<code>第6章 自下而上语法分析.pdf</code>（共 23 页）

- <span id="ch06-bottom-up-parsing-r1">[1]</span> 6.1 自下而上语法分析 · 📄 课件 ch6 p.2–8
- <span id="ch06-bottom-up-parsing-r2">[2]</span> 6.2 短语和句柄 · 📄 课件 ch6 p.9–12
- <span id="ch06-bottom-up-parsing-r3">[3]</span> 6.4 课件所列 6.4–6.9 自学内容 · 📄 课件 ch6 p.13–20

原正文逐项定位：p.13、p.22、p.8、p.10、12、p.10、p.14、p.15、p.16、p.18、p.17、p.19、p.20、p.21。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.8。** 两个问题可以用相邻的两次栈变化区分。第 2 步可操作的是栈尾的第一个 `b`，按 `A→b` 换成 `A`，余串还是 `bcde#`。第 3 步才把第二个 `b` 从余串移到栈，栈变成 `#aAb`。现在逆看 `aAcde⇒aAbcde` 这一步，确定要把位置紧邻的 `Ab` 整段换成 `A`，余串仍是 `cde#`。移进只移动栈与输入的分界，归约才改变“当前句型”一列。

</details>


## 第7章 自下而上 LR(k) 分析方法（上） { #ch07-lr-parsing }

[返回本章](ch07-lr-parsing.md) · 课件：<code>第7章 自下而上LR(k)分析方法.pdf</code>（共 108 页）

- <span id="ch07-lr-parsing-r1">[1]</span> 7.1 LR 分析法和 LR 分析程序 · 📄 课件 ch7 p.2–16
- <span id="ch07-lr-parsing-r2">[2]</span> 7.2 LR(0) 分析表的构造 · 📄 课件 ch7 p.17–41
- <span id="ch07-lr-parsing-r3">[3]</span> 7.3 SLR(1) 分析表的构造 · 📄 课件 ch7 p.42–51

原正文逐项定位：p.3、p.14、p.11、p.16、p.22、p.41、p.26、p.31、p.34、p.37、p.38、p.39–40、p.45、p.51。

**课件 p.3 的先修回顾。** 点名 Bell 有向图法和 Floyd 逐次加一法，其中 Floyd 法用于从优先关系构造优先函数。

## 第7章 自下而上 LR(k) 分析方法（下） { #ch07b-lr1-lalr }

[返回本章](ch07b-lr1-lalr.md) · 课件：<code>第7章 自下而上LR(k)分析方法.pdf</code>（共 108 页）

- <span id="ch07b-lr1-lalr-r1">[1]</span> 7.4 LR(1) 分析表的构造 · 📄 课件 ch7 p.52–71
- <span id="ch07b-lr1-lalr-r2">[2]</span> 7.5 LALR(1) 分析表的构造 · 📄 课件 ch7 p.72–81
- <span id="ch07b-lr1-lalr-r3">[3]</span> 7.6 几个结论 · 📄 课件 ch7 p.82–99
- <span id="ch07b-lr1-lalr-r4">[4]</span> 7.7 二义文法的 LR 分析 · 📄 课件 ch7 p.100–107

**合并后的编号。** 课件第 77 页把第 5、12 行合成 512，把第 4、11 行合成 411。图中个别移进动作仍写旧目标。查表时按[合并后的转移](ch07b-lr1-lalr.md#redirect-edges)统一改为 `S512`、`S411`，避免进入已无单独行号的状态。

原正文逐项定位：p.54、p.59、p.61–67、p.62、p.67、p.71、p.78–79、p.73、p.75、p.77、p.75、p.79、p.81、p.83、p.85–90、p.91–93、p.99、p.104、p.105、p.106。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.62。** 沿图读两个项目。从左侧的大框 `I₀` 沿 `L` 边走到上方 `I₂`，把 `[S→.L=R,#]` 和 `[R→.L,#]` 的点都跨过 `L`。读第一项 `[S→L.=R,#]` 时，点前的 `L` 已识别，点后的 `=` 是下一步要移进的符号，所以沿 `=` 边到 `I₆`。读第二项 `[R→L.,#]` 时，点已到末尾，逗号后的 `#` 是允许把 `L` 归约为 `R` 的输入。用 p.67 的状态 2 行自查，`=` 列填 `S6`，`#` 列填 `r3`，两个动作各占一格。

</details>


## 第8章 语法制导翻译法 { #ch08-syntax-directed-translation }

[返回本章](ch08-syntax-directed-translation.md) · 课件：<code>第8章 语法制导翻译法.pdf</code>（共 68 页）

- <span id="ch08-syntax-directed-translation-r1">[1]</span> 8.0 语义分析引入 · 📄 课件 ch8 p.3–10
- <span id="ch08-syntax-directed-translation-r2">[2]</span> 8.1 语法制导翻译 · 📄 课件 ch8 p.12–24
- <span id="ch08-syntax-directed-translation-r3">[3]</span> 8.2 目标代码结构 · 📄 课件 ch8 p.25–28
- <span id="ch08-syntax-directed-translation-r4">[4]</span> 8.3 中间代码 · 📄 课件 ch8 p.29–42
- <span id="ch08-syntax-directed-translation-r5">[5]</span> 8.4 语句的翻译 · 📄 课件 ch8 p.43–66

原正文逐项定位：p.11、p.67、p.57–66、p.4–5、p.4、p.5、p.14、p.15、p.17、p.17–21、p.20–21、p.22–23、p.20、p.24、p.26–28、p.29–42、p.30、32、p.33、p.34、p.35、p.37、p.36–37、p.38、40、p.39、41、p.44、p.45、p.46、p.49–50、p.54–56、p.57、p.63、p.56、p.62、p.60、p.63–66。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**记法 · p.15。** 后缀式 `12ab*+` 在课件中连续书写，展开成单词序列是 `12 a b * +`。

**读课件 p.20。** 在带属性的分析树里，从最右边的 `digit.lexval=4` 向上到 `F.val=4`，再看它如何与左侧的 `T.val=3` 一起送到含乘号的父结点。父结点用 `T→T1*F`，下标 `1` 区分右部的旧 `T` 与左部的结果 `T`。得到 `12` 后，根部表达式的加法规则才同时拿到 `5` 和 `12`。

**读课件 p.63。** 对照最后一列的两个 `100`，`(107)` 是内层 if 为假时的回边，`(110)` 是做完循环体后的回边。用 \(a=2,b=1,c=0,d=1,e=4,f=3\) 试走，`100` 比较失败，顺序到 `101`，跳 `102`。`102` 比较成功，跳 `104`，但 \(4&lt;3\) 为假，顺序到 `105` 再跳 `111`。同一次执行里出现了两个条件失败，要先看它们各自落到的下一行，再看那一行填了哪个目标。

</details>


## 第9章 运行阶段存储组织与分配 { #ch09-runtime-storage }

[返回本章](ch09-runtime-storage.md) · 课件：<code>第9章 运行阶段存储组织与分配.pdf</code>（共 42 页）

- <span id="ch09-runtime-storage-r1">[1]</span> 9.1 概述 · 📄 课件 ch9 p.3–14
- <span id="ch09-runtime-storage-r2">[2]</span> 9.2 基本知识 · 📄 课件 ch9 p.15–20
- <span id="ch09-runtime-storage-r3">[3]</span> 9.3 需解决的问题 · 📄 课件 ch9 p.21–32
- <span id="ch09-runtime-storage-r4">[4]</span> 9.4 栈式存储分配 · 📄 课件 ch9 p.33–39
- <span id="ch09-runtime-storage-r5">[5]</span> 9.5 堆式存储分配 · 📄 课件 ch9 p.40–41

**勘误，课件 ch9 p.17。** 数组地址的 Varpart 展开式第二维写成了 $l_2$。按行优先位移公式，变量项应使用 $i_2$，下界 $l_2$ 只计入 Conspart。

**表格记法 · p.17。** 信息向量最后两行的右侧分别为 `Conspart` 和 `Baseloc`，课件以跨两列的单元格呈现。

原正文逐项定位：p.3、p.41、p.11、p.13、p.17、p.20、p.22、p.23、p.24、p.26、29、p.27–29、p.30、p.31、p.32、p.33、p.34、p.37、p.36、p.35、38、p.38、p.38–39、p.40。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.24。** 多块存储方式所说的“指示器表”记录每行的开始位置。先用行下标 `2` 取得 900，再把列 `1` 换成距列下界 `-1` 的两个元素。单块方式从 600 开始，要先整行跳过四个元素，再在第二行跨两个。两种办法最后才乘元素大小 4，把元素个数换成字节位移。

</details>


## 第10章 符号表 { #ch10-symbol-tables }

[返回本章](ch10-symbol-tables.md) · 课件：第10.11.12章 符号表 优化 目标代码生成.pdf（共 70 页，本章 p.1–23）

- <span id="ch10-symbol-tables-r1">[1]</span> 10.1 符号表的作用 · 📄 课件 ch10 p.2–5
- <span id="ch10-symbol-tables-r2">[2]</span> 10.2 符号表的内容 · 📄 课件 ch10 p.6–9
- <span id="ch10-symbol-tables-r3">[3]</span> 10.3 符号表的结构与组织 · 📄 课件 ch10 p.10–17
- <span id="ch10-symbol-tables-r4">[4]</span> 10.4 栈式符号表 · 📄 课件 ch10 p.18–23

原正文逐项定位：p.4、p.9、p.10、p.11、p.12、p.15、p.20、p.21、p.10–13、p.17。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.15。** 在合订本左侧找到 `Name2` 行，沿 `ADD` 的箭头到右侧蓝表。数组带两个下标时先核对 `n` 是否为 2，再按第一、第二行检查各下标是否落在 \(l_i\) 到 \(u_i\) 之间。\(d_i=u_i-l_i+1\) 包含两个端点，可用来核对维长，末行的 `type` 和 `Baseloc` 则提供元素类型和数组基位置。图中的两个地址分别用于定位描述和定位数据。

</details>


## 第11章 代码优化 { #ch11-code-optimization }

[返回本章](ch11-code-optimization.md) · 课件：第10.11.12章 符号表 优化 目标代码生成.pdf（共 70 页，本章 p.24–48）

- <span id="ch11-code-optimization-r1">[1]</span> 11.1 概述 · 📄 课件 ch11 p.25–30
- <span id="ch11-code-optimization-r2">[2]</span> 11.2 优化的种类 · 📄 课件 ch11 p.31
- <span id="ch11-code-optimization-r3">[3]</span> 11.3 基本块优化 · 📄 课件 ch11 p.32–40
- <span id="ch11-code-optimization-r4">[4]</span> 11.4 循环优化 · 📄 课件 ch11 p.41–48

原正文逐项定位：p.28、p.47、p.26、p.34、p.35、p.37、p.40、p.42–46。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.35。** 合订本的基本块图把 `(5)` 的 `T` 边连向 `(6)`，`F` 边连向 `(9)`。按 `jumpf` 的定义，条件假才走写在指令里的目标 `(9)`，真则落到下一号。再检查 `(6)–(7)` 的末项 `jump (4)`，它只有回 `(4)` 的一条出边，所以图里没有从 `(7)` 到 `(8)` 的边。

</details>


## 第12章 目标代码生成 { #ch12-code-generation }

[返回本章](ch12-code-generation.md) · 课件：第10.11.12章 符号表 优化 目标代码生成.pdf（共 70 页，本章 p.49–70）

- <span id="ch12-code-generation-r1">[1]</span> 12.1 目标代码生成过程 · 📄 课件 ch12 p.50–53
- <span id="ch12-code-generation-r2">[2]</span> 12.2 目标代码的形式 · 📄 课件 ch12 p.54–57
- <span id="ch12-code-generation-r3">[3]</span> 12.3 目标代码的生成 · 📄 课件 ch12 p.58–64
- <span id="ch12-code-generation-r4">[4]</span> 12.4 寄存器分配 · 📄 课件 ch12 p.65–66
- <span id="ch12-code-generation-r5">[5]</span> 12.5 目标代码的优化 · 📄 课件 ch12 p.67–70

原正文逐项定位：p.52、p.53、p.59–64、p.60、p.65、p.61、p.64、p.59–63、p.59、p.66、p.67–69、p.70。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.64。** 合订本中 `(−,T2,T3,T4)` 对应代码栏连续三行。开始时只有累加器持有刚算出的 `T3=4`，第一行 `ST T3` 把它送到内存。第二行 `LD T2` 把早已保存的 10 装回累加器。第三行 `SUB T3` 再从内存取 4，原地算 \(10-4=6\)，于是右端的 `ACC 内容` 才标为 `T4`。

</details>

## 速查与术语的资料定位

- cheatsheet：p.44–54。
- cheatsheet：p.29。
- cheatsheet：p.25–77。
- cheatsheet：p.25–75。
- cheatsheet：p.12、23–29。
- cheatsheet：p.11–52。
- cheatsheet：p.6–20。
- cheatsheet：p.12–66。
- cheatsheet：p.10–40。
- cheatsheet：p.2–23。
- cheatsheet：p.30–48。
- cheatsheet：p.50–70。
