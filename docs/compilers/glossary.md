# 编译原理术语表

可按章节目录查中文，也可用网页查找英文名或缩写。

| 易混术语 | 按语境辨认 |
| --- | --- |
| CFG | 第2章的上下文无关文法，第11章的程序流图 |
| 属性字 | 第4章的 token 类别与自身值，第9章记录运行时数据属性的单元 |
| 分析树、AST | 分析树保留产生式结构，AST 保留语义相关的节点 |
| Display、DISPLAY | 第9章找运行时外层活动记录，第10章找编译时各层符号表 |
| 传结果、值–结果 | 本节的传结果先复制初值，退出时再写回 |

## 1 引论

[第1章 引论](ch01-introduction.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 机器语言 | Machine language | 目标机能直接执行的指令编码。 |
| 汇编语言 | Assembly language | 用符号助记符表示机器指令，可由汇编程序处理。 |
| 高级语言 | High-level language | 用较接近问题的结构描述算法，通常交给翻译工具处理。 |
| 源语言／目标语言 | Source language / Target language | 翻译器输入与输出所遵循的语言，分别对应源程序和目标程序。 |
| 源程序／目标程序 | Source program / Target program | 作为翻译输入的代码与翻译所得的等价代码。 |
| 翻译程序 | Translator | 把一种语言的程序转换为另一种语言的对应程序。 |
| 编译程序 | Compiler | 把源程序翻译成目标程序。 |
| 汇编程序 | Assembler | 把汇编语言程序翻译成机器语言。 |
| 解释程序 | Interpreter | 按程序动态执行顺序分析并执行操作。 |
| 混合实现系统 | Hybrid implementation system | 先翻译成中间表示，再解释或执行该表示。 |
| 词法分析／语法分析／语义分析 | Lexical / Syntax / Semantic analysis | 依次处理单词边界、文法结构与含义约束。 |
| 词法分析器／扫描器 | Lexical analyzer / Scanner | 把字符流切分成单词符号。 |
| 语法分析器 | Syntax analyzer / Parser | 按文法从单词序列识别结构。 |
| 语义分析器 | Semantic analyzer | 依语义规则核查作用域、类型与使用方式，并准备中间代码。 |
| 静态语义／动态语义 | Static semantics / Dynamic semantics | 前者可在编译时按上下文规则检查，后者描述执行中的行为。 |
| 中间代码／中间表示 | Intermediate code / Intermediate representation（IR） | 承接语义、优化和代码生成，可用 AST、后缀式或指令表等形式。 |
| 中间代码优化／目标代码生成 | Intermediate code optimization / Target code generation | 前者改写中间表示，后者生成供机器执行或进一步汇编装配的代码。 |
| 代码优化 | Code optimization | 在保持程序意义的前提下降低代价。 |
| 目标代码生成器 | Target code generator | 将中间代码和相关属性落实为目标指令与数据布局。 |
| 表格管理／出错处理 | Table management / Error handling | 协助各阶段读写信息表、报告与处理错误。 |
| 阶段／一遍、一趟 | Phase / Pass | 阶段按编译职责划分。一遍是对源或中间表示的一次整体扫描。 |
| 多遍扫描 | Multi-pass compilation | 分多次全量扫描完成分析或翻译。 |
| 前端／后端 | Front end / Back end | 前端主要处理源语言，后端主要面向目标机实现代码。 |
| T 型图 | T-diagram | 用源语言、目标语言、实现语言三处标记描述翻译器。 |
| 宿主语言／宿主机／目标机 | Host language / Host machine / Target machine | 实现所用语言、运行翻译工具的平台、运行翻译结果的平台。 |
| 自编译性 | Self-hosting | 可以用本语言编写其编译程序。 |
| 自展技术 | Bootstrapping | 先用已有工具建立可用核心，再逐步构造更完整的编译器。 |
| 移植／交叉编译器 | Porting / Cross-compiler | 移植到另一机器可先用交叉工具在宿主机生成目标机代码。 |
| 编译程序生成器 | Compiler generator | 依语言及目标机描述生成编译程序。 |

## 2 形式语言概论

[第2章 形式语言概论](ch02-formal-languages.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 形式语言／程序设计语言 | Formal language / Programming language（PL） | 形式语言是符号串的集合。程序设计语言还规定程序的语法和语义。 |
| 字母表／符号串 | Alphabet / String | 有穷非空符号集，以及从集合中取出的有穷有序符号序列。 |
| 串长／空串 | Length / Empty string（ε） | 按符号个数计长度。空串长度为零，集合 {ε} 有一个元素。 |
| 子串／前缀／后缀 | Substring / Prefix / Suffix | 连续片段、从串首开始的片段、在串尾结束的片段。 |
| 连接／逆序 | Concatenation / Reversal | 前后拼接，以及倒转符号出现顺序。 |
| 并集／集合幂 | Union / Power of a language | 并集汇总串。集合幂用若干块串连接，零次幂是 {ε}。 |
| 正闭包／克林闭包 | Positive closure / Kleene closure, Kleene star | 分别允许一块或多块、零块或多块连接。 |
| 语法图 | Syntax diagram / Syntax graph | 用可走路径表示一种语法结构可读到哪些符号。 |
| 巴科斯范式／扩展巴科斯范式 | Backus–Naur form（BNF）/ Extended BNF（EBNF） | BNF 写候选式，EBNF还能简写可选与重复。 |
| 文法／产生式／候选式 | Grammar / Production / Alternative | 文法给开始符号、符号集和规则。共同左部可以列若干可选右部。 |
| 开始符号 | Start symbol | 生成句型的起点，在 `G[S]` 中用 `S` 指出。 |
| 终结符／非终结符 | Terminal / Nonterminal | 句子的最终符号，以及推导中可展开的语法类别。 |
| 短语结构文法 | Phrase-structure grammar（PSG） | 课程 0 型，产生式左部至少含一个非终结符。 |
| 上下文有关文法 | Context-sensitive grammar（CSG） | 课程 1 型对产生式再加长度不缩短条件。 |
| 上下文无关文法 | Context-free grammar（CFG） | 课程 2 型每条规则的左部为单个非终结符。 |
| 正规文法 | Regular grammar（RG） | 对应正规语言。课程狭义形式右部为一个终结符或一个终结符后跟一个非终结符。 |
| 左线性／右线性文法 | Left-linear / Right-linear grammar | 至多一个非终结符，分别固定在产生式右部的左端或右端。 |
| 直接推导／直接归约 | Direct derivation / Direct reduction | 按一条产生式替换一次，以及将这次替换倒过来。 |
| 句型／句子 | Sentential form / Sentence | 开始符号可推出的串是句型。其中全为终结符的句型是句子。 |
| 生成语言／文法等价 | Generated language / Grammar equivalence | 文法生成的全部句子。两个文法生成同一语言便等价。 |
| 最左／最右推导 | Leftmost / Rightmost derivation | 每步分别挑当前句型最左或最右的非终结符展开。 |
| 规范推导／规范句型／规范归约 | Canonical derivation / Right-sentential form / Canonical reduction | 课程依次指最右推导、其可达句型、其逆过程。 |
| 直接递归／间接递归 | Direct / Indirect recursion | 一步出现自身，或通过多个规则回到自身。 |
| 左递归／右递归 | Left / Right recursion | 再次出现的同一非终结符位于新串的左端或右端。 |
| 分析树／语法分析树 | Parse tree, syntax tree | 内部结点对应产生式。从左至右读叶得到当前句型。 |
| 二义性／二义文法 | Ambiguity / Ambiguous grammar | 若有一句子能用两棵不同的分析树得到，其文法有二义性。 |
| 先天二义语言／不可判定 | Inherently ambiguous language / Undecidable | 某上下文无关语言的每个上下文无关文法都有二义性。一般 CFG 二义性没有通用判定算法。 |
| 悬挂 else／已匹配与未匹配语句 | Dangling else / Matched and unmatched statements | 一个 else 可能有多种归属。课程改写将匹配完整与含未匹配 if 的语句分开。 |
| 文法压缩／生成性／可达性 | Grammar reduction / Productivity / Reachability | 清理无法产生终结串、从开始符号无法到达及自循环的规则。 |
| 单规则／空产生式 | Unit production / Empty production | 规则 A→B 的 B 为非终结符。空产生式右部为 ε。 |
| 提取左公因子 | Left factoring | 把候选式共有的开头只写一次，再选择剩余部分。 |
| 图灵机／线性有界自动机／下推自动机 | Turing machine（TM）/ Linear bounded automaton（LBA）/ Pushdown automaton（PDA） | 依课程分别与 0、1、2 型生成能力对应。3 型对应有穷自动机。 |

## 3 有穷自动机

[第3章 有穷自动机](ch03-finite-automata.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 有穷自动机 | Finite automaton（FA）/ Finite-state automaton（FSA） | 用有限状态和状态转换识别正规语言。 |
| 确定的有穷自动机 | Deterministic finite automaton（DFA） | 状态和输入符号确定唯一后继。 |
| 非确定的有穷自动机 | Nondeterministic finite automaton（NDFA、NFA） | 可选多个后继。课程常写 NDFA，并用含空移的图作转换。 |
| 幂集 | Power set | 把集合的每个子集都当成一个成员，包含空集。四个状态共有 16 种子集，未必都能走到。 |
| 初态／终态、接受态 | Initial state / Final state, accepting state | 起始位置，以及读完符号串后决定接受的状态。 |
| 状态转换图／状态转换表 | State transition diagram / Transition table | 分别用带标号弧和行列交叉格表示转移。 |
| 空移／空移闭包 | Epsilon transition / Epsilon closure | 空移不读字符。闭包含本集合及只沿空弧可到达的状态。 |
| 确定化／子集构造 | Determinization / Subset construction | 将一组可能的 NDFA 状态作为一个 DFA 状态。 |
| 造表法 | Reachable subset construction | 从初态闭包出发，对每个字母求后继再取空闭包，只列可发现的集合。 |
| 最小化／状态等价 | Minimization / State equivalence | 合并对所有后缀接受结果一致的状态，以更少状态实现同一语言。 |
| 可区分状态／不可达状态 | Distinguishable states / Unreachable state | 有个后缀使两态结果不同便可区分。从初态永远到不了的状态可删除。 |
| 汇点 | Sink state | 若所有字母都转回自身，就形成汇点。确定化中可用空集作拒绝汇点。 |
| 正规式／正规集 | Regular expression（RE）/ Regular set | 表示正规语言的式子，以及对应的串集合。 |
| 等价自动机／等价正规式 | Equivalent automata / Equivalent regular expressions | 接受或表示同一个串集合。 |
| 状态消去 | State elimination | 将经过被删点的路径并入其前驱和后继之间的弧。 |
| Thompson 构造 | Thompson's construction | 为正规式的各子式造入口和出口，再用空移连接、分支或重复这些片段。 |
| 阿登引理 | Arden’s lemma | 解形如 X=AX+B 的正规语言方程。ε 不在 A 时可得到唯一解 A*B。 |

## 4 词法分析

[第4章 词法分析](ch04-lexical-analysis.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 单词符号／词素 | Token / Lexeme | token 带类别和属性，词素是被识别的实际字符片段。 |
| 关系运算符 | Relational operator（relop） | 比较两个量，常用 LT、LE、EQ、NE、GT、GE 区分小于、小于等于、等于、不等于、大于、大于等于。 |
| 关键字／保留字 | Keyword / Reserved word | 关键字有特殊语法意义。保留字被语言规定不可用作一般标识符。 |
| 标识符 | Identifier | 用于命名变量、过程或其他声明对象。 |
| 常量／无符号整数 | Constant / Unsigned integer | 写明的固定量，以及由一位或多位数字组成且不带符号的整数词素。 |
| 运算符／界限符 | Operator / Delimiter | 分别表示操作及程序结构边界。 |
| 属性字／属性对 | Token representation / Attribute pair | 用类别号和自身值表示 token，自身值可为表地址。 |
| 常数表 | Constant table | 保存常数及其内码等数据，可用地址作为 token 的属性。 |
| 词法错误 | Lexical error | 字符或符号串无法按词法规则形成合法 token。 |
| 定义性／使用性标识符 | Defining / Applied occurrence | 名字出现在声明位置或引用位置。 |
| 输入缓冲区／扫描缓冲区 | Input buffer / Scanner buffer | 暂存源字符，以及供当前扫描读取的字符区。 |
| 预处理 | Preprocessing | 按语言约定过滤注解、空白等或进行其他输入整理。 |
| 超前搜索／探测游标 | Lookahead / Lookahead cursor | 观察尚未纳入当前 token 的字符，用于确认边界或选择模式。 |
| 最长匹配／最先匹配 | Longest match / First match | 先取最长可接受前缀，同长时按模式的先后顺序。 |
| 词法分析程序生成器 | Scanner generator（LEX） | 根据模式和动作描述生成扫描程序。 |
| 独立成趟／扫描子程序 | Separate pass / Scanner subroutine | 扫描可以先产出单词文件，也可按语法分析器的请求逐个返回 token。 |

## 5 自上而下语法分析

[第5章 自上而下语法分析](ch05-top-down-parsing.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 自上而下分析 | Top-down parsing | 从开始符号向下展开，寻找与输入一致的最左推导。 |
| 回溯 | Backtracking | 选的候选式失败后，恢复位置和状态，再试其他选择。 |
| 间接左递归 | Indirect left recursion | 经过若干非终结符替换后，原符号再出现在左端。 |
| 可空 | Nullable | 符号或整个符号串可以推出 ε。 |
| 首符号集 | FIRST set | 从串能推出的终结符开头，可空时还含 ε。 |
| 后继符号集 | FOLLOW set | 可在某非终结符后出现的终结符，开始符号还可后接 #。 |
| 可选集 | SELECT set | 适用某条候选式的展望符。右部可空时并入左部 FOLLOW。 |
| 预测分析 | Predictive parsing | 从展望符及文法规则选择候选，不必在已选候选间回溯。 |
| LL(1) 文法 | LL(1) grammar | 从左读入，作最左推导，用一个展望符决策。同左部候选可选集两两不交。 |
| M 分析表 | Predictive parsing table | 行放非终结符，列放展望终结符或 #，格内放对应产生式。 |
| 递归子程序／递归下降分析 | Recursive subroutine / Recursive descent parsing | 每个非终结符用一段子程序，按候选式匹配终结符并调用其他子程序。 |
| 显式／隐式符号栈 | Explicit / Implicit stack | 表驱动分析显式保存待处理符号，递归子程序可借调用结构保存进度。 |

## 6 自下而上语法分析

[第6章 自下而上语法分析](ch06-bottom-up-parsing.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 自下而上分析 | Bottom-up parsing | 从输入串出发，按产生式的逆方向归约直到开始符号。 |
| 移进–归约分析 | Shift–reduce parsing | 以符号栈保存输入与归约结果。栈遵循后进先出（Last in, first out，LIFO）。 |
| 移进／归约 | Shift / Reduce | 移进读取并压栈。归约在栈顶用左部替换规则右部，保持读入位置。 |
| 接受／报错 | Accept / Error | 满足完成配置就接受。配置不合法时报告错误或按规则恢复。 |
| 短语 | Phrase | 能由同一非终结符推出的一个子树叶序，判断时需指明具体位置。 |
| 直接短语／简单短语 | Direct phrase / Simple phrase | 由一步产生式产生，所对应子树只有父子两代。 |
| 句柄 | Handle | 最左的直接短语，标明位置和对应的归约规则。 |
| 简单优先分析 | Simple precedence parsing | 为文法符号规定优先关系，据左右边界确定待归约片段。 |
| 算符文法／算符优先文法 | Operator grammar（OG）/ Operator precedence grammar（OPG） | OG 右部无相邻非终结符。OPG 另需终结符间的算符优先关系无冲突。 |
| 素短语／最左素短语 | Prime phrase / Leftmost prime phrase | 含终结符且无更小素短语的短语，算符优先分析寻找最左出现的一个。 |

## 7 LR 分析

[第7章上篇](ch07-lr-parsing.md) · [第7章下篇](ch07b-lr1-lalr.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| LR 分析器 | LR parser | 从左向右读入，作最右推导的逆过程。 |
| 总控程序 | Driver | 读取 ACTION 与 GOTO，并按表驱动状态栈、符号栈和输入。 |
| 活前缀 | Viable prefix | 规范句型不越过句柄右端的前缀。恰好到句柄末尾的一个称为[可归前缀](ch07-lr-parsing.md#viable-prefix)。 |
| 项目 | Item | 在产生式右部插入圆点，记录某个推导候选的识别位置。 |
| 拓广文法 | Augmented grammar | 增设唯一新开始规则，以完整识别原开始符号作为接受条件。 |
| 项目闭包／转移 | Item closure / GOTO | 闭包补出点后非终结符的起始项目。转移沿同一符号移动圆点，再取闭包。 |
| 基本项目／非基本项目 | Kernel / Nonkernel item | 拓广起始项和经移点直接得到的项目是基本项目。其余由闭包补得。 |
| 展望符 | Lookahead | LR(1) 项目附带的可见后续终结符或 #，限定完整项目的归约列。 |
| 移进—归约冲突 | Shift/reduce conflict | 同一 ACTION 格同时要求继续读符号和按某产生式归约。 |
| 归约—归约冲突 | Reduce/reduce conflict | 同一 ACTION 格要求两个不同归约。 |
| LR(0) | LR with zero lookahead | 项目不附展望，普通完成项向全部输入列填归约。 |
| SLR(1) | Simple LR（SLR） | 普通完成项只在左部非终结符的 FOLLOW 列归约。 |
| 规范 LR(1) | Canonical LR(1) | 项目自带一个展望符，用具体上下文确定归约。 |
| 左值／右值 | Lvalue / Rvalue | 左值表达式指代对象。用在需要数值的位置时，通常读取它所指对象的值。 |
| 同心项目集 | Sets with identical cores | 去掉展望后，LR(0) 项目相同的 LR(1) 项目集。 |
| LALR(1) | Look-ahead LR（LALR） | 将同心项目集逐项目合并展望，再从合并后的转移和完成项写表。 |
| 动作表／状态转移表 | ACTION / GOTO | 前者按状态和输入终结符决策，后者给归约后左部非终结符的转移目的状态。 |

## 8 语法制导翻译

[第8章 语法制导翻译](ch08-syntax-directed-translation.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 属性文法 | Attribute grammar | 给文法符号附属性，并给产生式加求值或处理规则。 |
| 属性／语义规则 | Attribute / Semantic rule | 类型、地址和值等是属性，说明怎样由相关符号求得或检查这些属性的是规则。 |
| 语义动作 | Semantic action | 翻译时执行的查表、检查、记录或生成代码等操作。 |
| 语法制导定义 | Syntax-directed definition（SDD） | 把属性及其语义规则附在产生式上。 |
| 语法制导翻译方案 | Syntax-directed translation scheme（SDTS） | 在产生式右部用动作位置指定执行次序。 |
| 附注语法分析树 | Annotated parse tree | 在分析树结点上写上求出的属性值。 |
| 属性依赖图 | Dependency graph | 箭头从提供属性的一方指向需要它的一方，按入边可检查求值次序。 |
| 综合属性／继承属性 | Synthesized / Inherited attribute | 综合属性从子结点向上计算，继承属性可从父结点或兄弟结点取得。 |
| 说明语句／可执行语句 | Declaration / Executable statement | 前者登记属性和布局，后者产生运行时动作。 |
| 目标代码结构 | Target code structure | 赋值的计算与存储、条件的分支、循环的回边等执行结构。 |
| 抽象语法树 | Abstract syntax tree（AST）, tree representation | 用运算与操作数等关键结构表示程序，去掉不影响语义的语法结点。 |
| 逆波兰式／后缀表示 | Reverse Polish notation（RPN）/ Postfix notation | 先写各操作数，再写运算符。表达式可通过 AST 后序遍历得到。 |
| 中缀式 | Infix notation | 二元运算符放在左右操作数之间。 |
| 三地址代码 | Three-address code | 常见形式是 `x := y op z`，把嵌套运算拆成若干条简单指令，临时名串起中间结果。 |
| 三元式／四元式 | Triple / Quadruple | 三元式普通计算以行号供引用，四元式显式写结果栏。 |
| 临时变量 | Temporary variable | 引用求出的中间值或保存后续需要使用的结果。 |
| 条件跳转／无条件跳转 | Conditional / Unconditional jump | 前者按条件值决定是否改变下一指令位置，后者总执行转移。 |
| 布尔表达式 | Boolean expression | 可计算逻辑值，也可组织成控制真假分支的跳转代码。 |
| 逐步求值／短路求值 | Full evaluation / Short-circuit evaluation | 逐步求各个操作数，或在结果已确定时略过无须检查的部分。 |
| 地址回填 | Backpatching | 目的地确定后，为待定转移指令写入目的地址。 |
| 真链／假链 | True list / False list | 真假出口中目的地尚待补全的跳转编号集合。 |
| 后继链 | Next list | 某句结束时还需跳转到后继的指令编号集合。 |
| 标记非终结符 | Marker nonterminal | 用空产生式捕获后续片段的入口位置，课程记 M，也用 N 生成越过 else 的待定跳转。 |

## 9 运行阶段存储组织与分配

[第9章 运行阶段存储组织与分配](ch09-runtime-storage.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 运行时环境／服务子程序 | Runtime environment / Runtime support routines | 目标程序依赖的寄存器、存储结构及协助调用、分配等动作的代码。 |
| 静态区／动态区 | Static area / Dynamic area | 静态区放代码和固定数据，动态区包括运行栈及堆。 |
| 静态数据／动态数据 | Static data / Dynamic data | 这里按大小能否在编译阶段确定来划分。 |
| 静态存储分配 | Static allocation | 为固定布局对象预先安排单元。 |
| 栈式存储分配 | Stack allocation | 过程活动按调用和返回次序入栈、弹栈。 |
| 堆式存储分配 | Heap allocation | 对象在运行时向堆申请空间并于合适时刻归还。 |
| 数据区／首地址／位移 | Data area / Base address / Offset | 一段连续空间。区内位置便于写成其首址加相对位移。 |
| 数组属性字／数组信息向量 | Attribute word / Array descriptor, information vector | 数组等对象可借描述项获得运行时首地址、范围、维长与地址公式的字段。 |
| 行优先存放 | Row-major order | 多维数组连续排列时，最后一维下标变化最快。 |
| 列优先存放 | Column-major order | 按列排列时第一维下标变化最快。用来[对照课件的行优先公式](ch09-runtime-storage.md#cmp09-order)。 |
| 过程活动／活动记录 | Procedure activation / Activation record | 过程的一次执行，以及为这次执行分配的记录，也称栈帧（stack frame）。 |
| 生存期／生存区间 | Lifetime / Live interval | 分别用于过程活动的执行时段及临时值从定值到最后使用的区间。 |
| 连接数据 | Linkage data | 活动记录中用来维护外层访问、返回位置及调用者记录的信息。 |
| 动态链／静态链 | Dynamic link / Static link | 动态链指向调用者的老 SP，静态链指向直接词法外层的活动记录。 |
| 返回地址 | Return address | 被调用者结束后恢复执行的指令位置。 |
| 嵌套层次显示表 | Display | 运行时从当前活动到直接外层，逐层记录相应活动记录首址的指针数组。 |
| 作用域／全局量、局部量、非局部量 | Scope / Global, local and nonlocal variable | 名字在哪里可见，以及它声明于主程序、当前过程或当前过程的外层。 |
| 字边界对齐 | Word alignment | 将对象首地址放到满足目标机器约定的边界。 |
| 指示器／记录／结构类型 | Pointer / Record / Structured type | 指示器存地址，记录和其他结构类型组织多个分量。 |
| 单块／多块存储 | Contiguous array storage / Row-by-row allocation | 数组可整块连续存放，也可让每行各占一块并用指示器表查其首址。 |
| 形式参数／实际参数 | Formal parameter / Actual argument | 过程声明中的名字，以及调用点给出的值、变量或表达式。 |
| 传地址／传值 | Call by reference / Call by value | 分别使用实参地址和本地副本。 |
| 传结果 | Call by result（课程）/ Call by value-result | 课程用它表示调用时复制实参值、返回时写回，也称 copy-in/copy-out。 |
| 传名、换名／形实替换程序 | Call by name / Thunk | 每次使用按调用环境重新求实参值或地址，这里用 thunk 指地址计算程序。 |
| 临时工作单元 | Temporary storage | 存放计算过程的中间值，可依据其生存区间共享。 |
| 运行栈／入栈／出栈 | Runtime stack / Push / Pop | 按后进先出管理活动记录及其临时空间。 |
| 程序状态字 | Program status word（PSW） | 保存体系结构相关的处理器状态。这里用恢复返回地址描述调用返回后的续执行。 |
| 程序计数器 | Program counter（PC） | 保存下一条指令的位置。题目单列 PC 时，将返回地址装入 PC。 |

## 10 符号表

[第10章 符号表](ch10-symbol-tables.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 符号表 | Symbol table | 登记名字和属性，供作用域、类型检查及代码生成访问。 |
| 种属／类型 | Kind, category / Type | 种属区分常量、变量、过程等。类型确定可用值、运算和表示。 |
| 名字栏／信息栏 | Name field / Information field | 一个符号表条目通常按名字查找，信息栏中存属性或其位置。 |
| 声明／引用行号 | Declaration / Reference line number | 可用于诊断和定位名字所在位置。 |
| 线性顺序表／有序表 | Linear table / Ordered table | 线性表可顺序追加。有序表允许依排序查找。 |
| 二叉树查找 | Binary tree search | 按结点的比较结果进入相应子树。 |
| 散列表／散列桶 | Hash table / Bucket | 由哈希值定位候选入口。不同名字可能落在一起，仍需核查实际名字。 |
| 最近嵌套作用域／遮蔽 | Most closely nested scope / Shadowing | 先选择最近的可见声明，同名内层声明在其作用域内覆盖外层。 |
| 分程序结构 | Block structure | 声明和语句按块嵌套，各块可建立自己的作用域。 |
| 栈式符号表 | Stack of symbol tables | 进入声明层建子表，查询从当前向外，退出层时移除子表。 |

## 11 代码优化

[第11章 代码优化](ch11-code-optimization.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 等价／有效／合算 | Equivalence / Effectiveness / Cost-effectiveness | 保留语义，实际降低代价，编译开销和收益合理。 |
| 机器无关／机器有关优化 | Machine-independent / Machine-dependent optimization | 主要分别在中间表示与目标机约束下考察代码。 |
| 全局优化／循环优化 | Global / Loop optimization | 前者跨基本块，后者利用循环结构改写重复执行的代码。 |
| 寄存器优化／并行分支优化 | Register / Parallel branch optimization | 利用目标机寄存器或并行能力的优化类别。 |
| 基本块 | Basic block | 只有入口可从外部进入、离开时经过块尾的直顺指令段。 |
| 程序流图 | Control flow graph（CFG） | 以基本块为节点，按可能的转移或顺序执行连边。 |
| 不可达代码 | Unreachable code | 从程序入口没有可行控制流到达的代码。 |
| 快速排序 | Quicksort | 选一个基准值划分待排序的区间，再对各段排序。第11章借其中的交换片段解释如何复用数组偏移量。 |
| 消除公共子表达式 | Common subexpression elimination（CSE） | 若运算和当前操作数值一致，可使用已有计算结果。 |
| 删除无用代码 | Dead code elimination（DCE） | 移除结果无后续用途、执行也无可观察影响的代码。 |
| 复写传播 | Copy propagation | 被复制的原值仍有效时，在使用处以它替代副本。 |
| 常量合并 | Constant folding | 在编译时计算只依赖常量的运算。 |
| 有向无环图 | Directed acyclic graph（DAG） | 用结点区分当前值，以依赖边、运算结点和变量标签表示块内计算。 |
| 可能别名／注销 | May alias / Kill | 两次访问无法排除指向同一单元时，可能影响该单元的存储要使旧读取退出可复用集合。 |
| 循环不变表达式外提／前置结点 | Loop-invariant code motion / Preheader | 将满足语义条件的不变运算移至循环进入前的块。 |
| 运算强度削弱 | Strength reduction | 以增量维护等价的值，替代循环中的较昂贵运算。 |
| 基本归纳变量／删除归纳变量 | Basic induction variable / Induction variable elimination | 每轮按固定方式变化的变量。若可改写测试与使用点并保持出口值，可删其冗余更新。 |

## 12 目标代码生成

[第12章 目标代码生成](ch12-code-generation.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 绝对指令代码／可重定位指令代码／汇编指令代码 | Absolute machine code / Relocatable object module / Assembly code | 分别可直接执行、需定位装配、需先经汇编处理。 |
| 宏机制 | Macro mechanism | 在汇编时以一组预定义或参数化的指令展开宏调用。 |
| 目标指令 | Target instruction | 落实中间表示动作的目标机指令。 |
| 立即数 | Immediate | 直接写在指令中的数值，比如 `mulf #60.0,R2` 中的 `60.0`。 |
| 寄存器／累加器 | Register / Accumulator（ACC） | 存放操作数和中间值的硬件单元。课程假想机的运算结果写回 ACC。 |
| 载入／存储 | Load（LD）/ Store（ST） | LD 将某存储单元的值读入 ACC，ST 把 ACC 值保存到存储单元。 |
| 换号／取绝对值 | Change sign（CHS）/ Absolute value（ABS） | 分别对 ACC 中的数作取负和取绝对值操作。 |
| 寄存器分配 | Register allocation | 安排哪些活跃值留在寄存器并安排何时保存、释放。 |
| 出口活跃 | Live-out | 存在一条后继路径在重新定义该值之前读取当前值。 |
| 寄存器描述符／地址描述符 | Register descriptor / Address descriptor | 前者记寄存器里存了谁的当前值，后者记某变量当前值的所有有效位置。 |
| 直接／间接寻址 | Direct / Indirect addressing | 直接定位操作数，或经一个地址值间接查到实际操作数。 |
| 执行代价 | Instruction execution cost | 第12章的指令模型取主存访问次数加 1。 |
| 条件码 | Condition code | 由指令设置，供后续条件判断使用的处理器状态。 |
| 窥孔优化 | Peephole optimization | 在很短的指令窗口内改写冗余存取、转移或算术。 |

## 本节符号和常见缩写

| 符号 | 读法与用途 |
| --- | --- |
| G[S]、Vₙ、Vₜ、P | 给定开始符号 S 的文法、非终结符集、终结符集、产生式集 |
| ε、∅、# | 空串、空集合、输入或栈的界标 |
| M、ACTION、GOTO | LL(1) 选候选的 M 表，LR 动作列与非终结符转移列。语义翻译中的标记非终结符也写 M |
| Sj、ri、acc | LR 移进到状态 j、以第 i 条产生式归约、接受 |
| E.place、newtemp、GEN | 表达式结果所在位置、生成新临时变量、产生指令或四元式 |
| lookup、entry、addtype、enter | 查名字、符号表项或入口、登记类型、写入说明语句的表项 |
| offset、T.width、nextquad、M.quad | 当前布局位移、类型宽度、下一条四元式编号、标记时记录的入口号 |
| makelist、merge、backpatch | 建单元素跳转链、合并链、写入未定转移的目的地址 |
| truelist、falselist、nextlist | 真出口链、假出口链、语句后继链 |
| jf、j、jumpf、jump | 课程后缀词中的假跳和无条件跳、指令表中的假跳和无条件跳。表达式中的标识符 j 按词类辨认 |
| lᵢ/uᵢ/dᵢ、Baseloc | 第 i 维下界、上界、长度和由数组信息向量取得的首址 |
| Conspart、Varpart | 元素地址公式内与下界、首地址相关的固定项，以及输入下标相关的变量项 |
| TOP、SP、Display | 课程栈图的上端和活动记录首址，以及按当前向外排列的外层活动记录地址表 |
| LEV、DX、KIND、CAT、ADR、ADD、SIZE | 符号表登记用的层次、数据位移、种属、地址与大小字段。具体列按题给表看 |
| INACC、OPER1、OPER2、RESULT | 准备累加器操作数的过程，以及四元式的两操作数和结果栏 |
