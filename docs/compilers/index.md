# 编译原理

给编译器一行 `position := initial + rate * 60`，它得先认出 `:=` 是一个符号，再决定乘法和加法谁先做。要是 `rate` 没有声明，应该在哪一步拦下来？如果一切合法，最后又用哪几条机器指令算出 `position`？沿着这行程序往下走，就能串起词法、语法、语义分析和代码生成。

<div class="chapter-meta">12 章 13 页｜建议学习 45 h｜124 道例题｜157 道自测</div>

- [术语表](glossary.md) · 查中英术语、输入界符和分析表记法
- [考前速查](cheatsheet.md) · 默写构表和回填步骤
- [闭卷考点分析（推断）](exam-analysis.md) · 了解综合练习的重点
- [100 分闭卷模拟卷](mock-exam.md) · 做完再展开详解和逐项评分
- [课件原图与龙书图号对照](sources.md#original-figures) · 每章开头的图解目录也能跳到相应讲解，点开原图可放大细看

## 第一次读，先让程序算错一次

同一句 `position := initial + rate * 60`，换一个编译器，结果竟从 `25` 变成 `615`。两边把名字、数字、符号都认对了。哪一步最早出现了分歧？

先试 [动手编译一行程序](first-compiler.md)。纸上跟着算只需要会加法和乘法。想亲手改编译器，可以下载一个 Python 文件，改完用五条输入检查。遇到“为什么需要语法树”“乘积去了哪里”，就沿着出错的那一步回到相应章节。

## 对照课件，跟住这条赋值

先看这三个位置。第一张图里，`rate` 已经变成符号表里的一行。第二张图的乘号下面多了一个运算。最后一张图只剩几条处理器指令。读完后，试着从最后一条指令倒着说出原来的语句。

| 问题 | 去哪里找证据 |
| --- | --- |
| 两个字符 `:=` 为何只占一个位置，`rate` 又去了哪里？ | 在[扫描器下方的七个单词](ch01-introduction.md#token-index)中找 `<id,3>`，沿编号找回名字 |
| 写的是整数 `60`，最后怎么会有实数 `60.0`？ | 比较[语义分析前后的两棵树](ch01-introduction.md#cmp01-coercion)，再看[优化时能提前算哪一步](ch11-code-optimization.md) |
| 乘积要留给加法，为什么指令里找不到临时名字？ | 盯住[目标指令里的 R2](ch12-code-generation.md#temporary-in-r2)，找出第一次写入乘积和最后一次读取的位置 |

接下来可以从第 1 章顺序读。前四章解决“一个个单词怎么认”，第 5–7 章会反复分析很相似的表达式。到这时，先认准表的行列名，再动笔。看到 `i`，可以把它想成刚才的 `rate` 这类标识符。换成另一个名字，只要类别没变，用到的表达式文法就能沿用。

## 学习路线

```mermaid
flowchart TB
    A["1–2 引论和文法"] --> B["3–4 自动机与词法"]
    A --> C["5–7 自上而下、优先法和 LR"]
    B --> C
    C --> D["8 语法制导翻译"]
    D --> E["9–10 运行存储与符号表"]
    D --> F["11–12 代码优化与目标代码"]
    E --> F
```

| 章 | 学时 | 重要度（推断） | 学完应能独立完成 |
|---|---:|---|---|
| [1 引论](ch01-introduction.md) | 2 h | ★★★☆☆ | 区分编译、汇编和解释，按 T 图看运行平台 |
| [2 形式语言概论](ch02-formal-languages.md) | 4 h | ★★★★☆ | 判定文法类型，写规范推导、语法树和化简过程 |
| [3 有穷自动机](ch03-finite-automata.md) | 5 h | ★★★★★ | 填 ε 闭包和造表过程，进行最小化及 RG/RE/FA 转换 |
| [4 词法分析](ch04-lexical-analysis.md) | 2.5 h | ★★★☆☆ | 用属性字表示 token，按 LEX 的规则选最长匹配 |
| [5 自上而下语法分析](ch05-top-down-parsing.md) | 5 h | ★★★★★ | 消左递归，求 FIRST、FOLLOW、SELECT，手填分析表与栈 |
| [6 自下而上语法分析](ch06-bottom-up-parsing.md) | 2.5 h | ★★★☆☆ | 找句柄，填优先关系表并走移进归约 |
| [7 LR 分析（上）](ch07-lr-parsing.md) | 3.5 h | ★★★★★ | 构造 LR(0)/SLR(1) 项目集和分析表 |
| [7 LR 分析（下）](ch07b-lr1-lalr.md) | 3.5 h | ★★★★★ | 按展望符计算 LR(1)，正确合并 LALR(1) 同心集 |
| [8 语法制导翻译法](ch08-syntax-directed-translation.md) | 6 h | ★★★★★ | 算语义属性，写中间代码，填布尔和控制语句的转移 |
| [9 运行阶段存储](ch09-runtime-storage.md) | 3 h | ★★★★☆ | 算数组地址和参数值，跟踪静态链和显示表 |
| [10 符号表](ch10-symbol-tables.md) | 2 h | ★★★☆☆ | 对嵌套作用域查填表项 |
| [11 代码优化](ch11-code-optimization.md) | 3 h | ★★★★☆ | 划基本块、画流图和 DAG，判断优化条件 |
| [12 目标代码生成](ch12-code-generation.md) | 3 h | ★★★☆☆ | 根据四元式生成 ACC 指令 |
| 合计 | 45 h | | |

## 卡在同一个地方时，换一张图看

| 想弄清的问题 | 按这个顺序练 |
| --- | --- |
| 会认一个单词，为什么扫描相邻单词还会错？ | 先拆出[文法里允许出现的字符](ch02-formal-languages.md#cmp02-name)，再看[自动机的分支](ch03-finite-automata.md#nondeterministic-branch)和[扫描器多看的一位](ch04-lexical-analysis.md#lookahead-end) |
| 为什么同一个 `+` 可以让分析栈连续变化，输入却没动？ | 先试[按预测表展开](ch05-top-down-parsing.md#ll1-walkthrough)，再找[栈顶能缩成一棵子树的那一段](ch06-bottom-up-parsing.md#next-handle)，最后在 [LR 查表练习](ch07-lr-parsing.md#lr-walkthrough)里逐步观察归约 |
| 同一个 `else` 为何难处理？ | 比较[两种配对的树](ch02-formal-languages.md#which-else)、[预测表冲突](ch05-top-down-parsing.md#cmp05-else)、[LR 的移进和归约](ch07b-lr1-lalr.md#else-shift)，再看[生成跳转时怎样越过另一个分支](ch08-syntax-directed-translation.md#skip-else) |
| 知道数组名以后，还缺什么才能取值？ | 追踪[符号表到数组信息向量的指针](ch10-symbol-tables.md#array-entry)，比较[两种布局的实际地址](ch09-runtime-storage.md#row-addresses)，再看[间接寻址到底访问几次主存](ch12-code-generation.md#follow-address) |
| 程序能执行，结果也对，能说明改写正确吗？ | 先检查[写数组以后旧值还能不能用](ch11-code-optimization.md#dag-memory-kill)。再做 [ACC 指令纠错](ch12-code-generation.md#acc-repair)，选“漏掉 ST T3”，看完结果把 D 从 1 换成 2 |

## 怎样练

1. 初读每章先画输入、输出和前置关系。看见字母记号先确认它是终结符、非终结符、项目状态还是临时变量。
2. 遇到造表、分析栈、回填例题，写下当前整行后再展开解答，比较第一处不同。文法写作 `G[S]`，输入结束写 `#`。
3. 复习按实际闭卷作答，每步保留中间状态。模拟题型和重要度依据课程小结、示例及实习推断，实际考试安排以课程通知为准。

[本课程参考资料与页码索引](sources.md)
