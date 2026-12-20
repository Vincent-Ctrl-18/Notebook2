# 动手编译一行程序

小车从离起点 10 米的地方出发，每秒走 0.25 米，60 秒后在什么位置？先心算一次。它又走了 15 米，答案应当是 25 米。

把这件事写给计算机。`initial` 是出发位置，`rate` 是速度，星号表示乘法。`:=` 读作“把右边算出的值写入左边的变量”。名字里不带单位，代入的数都用米和秒。

~~~text
position := initial + rate * 60
~~~

现在有两份编译器。一份生成的指令算出 25 米，另一份算出 615 米。**先找到两份编译结果中第一处不同，再考虑改哪行代码。** 不用先学完整本书，也可以直接从下面两列在纸上做。

!!! info "拓展（非课件）"

    这份练习用 [第 1 章的赋值](ch01-introduction.md#token-index) 做输入。代码只用 Python 3 标准库，目标机器由程序模拟。闭卷练习沿用各章给定的文法、表格和指令，不要求记 Python 语法。[取材及范围](sources.md#mini-compiler)

## 先找到第一处分歧 { #compare }

[下载单文件 mini_compiler.py](../assets/examples/mini_compiler.py){ download="mini_compiler.py" }。如果浏览器直接显示了源码，用 Ctrl+S 保留文件名。离线版也可以从 `assets/examples` 复制这一个文件。打开保存目录，在地址栏输入 `powershell` 后回车，依次运行下面两行。安装了 Python 但命令名为 `py` 或 `python3` 时，替换开头的 `python` 即可。

~~~text
python mini_compiler.py
python mini_compiler.py --mine
~~~

第一行用参考实现。第二行的 `--mine` 选择文件开头留给你修改的函数，初稿故意把运算排错了。两次输出都很长，第一次只看开头的两行和最末一行。参考版开头应当是这样。

~~~text
单词 position := initial + rate * 60 #
分组 position := (initial + (rate * 60))
~~~

第一行的 `#` 是扫描器加在末尾的结束标记，输入时不用写。第二行程序把每一次运算都括了起来，最外层括号框住整个右边。请找一找，换成 `--mine` 后，里面那一对括号移动到了哪里？

| 看哪一步 | 参考实现 | 练习初稿 |
| --- | --- | --- |
| 认出的单词 | `position := initial + rate * 60` | `position := initial + rate * 60` |
| 给右边补上表示次序的括号 | `initial + (rate * 60)` | `(initial + rate) * 60` |
| 先算 | `0.25 × 60 = 15` | `10 + 0.25 = 10.25` |
| 再算 | `10 + 15 = 25` | `10.25 × 60 = 615` |
| 写回 `position` | `25.0` | `615.0` |

分歧在第二行已经出现。这时编译器连小车的速度都还没有读到，它只处理写下来的名字、常数和运算符。错误的分组让后面的指令忠实地执行了一道不同的算术题。

可以用括号做一次对照。先猜两份编译器会不会继续意见不合，再运行。

~~~text
python mini_compiler.py "position := (initial + rate) * 60"
python mini_compiler.py --mine "position := (initial + rate) * 60"
~~~

这一次两边都得到 615。源码明确要求先做加法，练习初稿碰巧也这样做。**只拿这一条做测试会放过错误。** 引号让终端把整行作为一个参数传递，源程序中没有这对引号。

## 让机器先按你写的步骤算一次 { #hand-code }

暂时把自己当成编译器。假设机器只有一个能做加法和乘法的小格子，叫累加器（Accumulator，ACC）。另有许多带名字的内存格子。`K1` 里预先放了 `60.0`。机器没有“算出一个表达式”的指令，一条指令只做一件事。

先在纸上写四行。怎样开头才能先算出距离，又能在最后把新位置留在内存？

| 步 | 你需要机器做的事 | 指令 | 做完后 ACC |
| --- | --- | --- | ---: |
| 1 | 从内存读速度 | `LD rate` | 0.25 |
| 2 | 乘上秒数 | `MULT K1` | 15 |
| 3 | 加上原来的位置 | `ADD initial` | 25 |
| 4 | 把格子里的数写回内存 | `ST position` | 25 |

这四行就是一份能执行的目标程序。可以在同一目录输入 `python` 进入 Python，再逐行输入以下内容，最后用 `exit()` 退出。`run` 接收指令、常数区和这一次的速度，返回运行结束时的内存。

~~~python
from mini_compiler import run
code = [("LD", "rate"), ("MULT", "K1"), ("ADD", "initial"), ("ST", "position")]
print(run(code, {"K1": 60.0}, 0.25)["position"])
print(run(code, {"K1": 60.0}, 0.50)["position"])
~~~

两次依次得到 `25.0` 和 `40.0`。同一份指令可以交给不同的运行数据。接着在同一个 `>>>` 提示符下输入下面这行。`code[:-1]` 表示只取最后一条指令之前的部分，`trace=True` 让程序打印每一步。

~~~python
print(run(code[:-1], {"K1": 60.0}, 0.25, trace=True)["position"])
~~~

最后一次加法做完，ACC 已经是 25，打印出来的 `position` 却仍是初值 `0.0`。这就是“计算”和“赋值”各需要一步的原因。输入 `exit()` 回到终端。如果用的是 Windows PowerShell，现在行首应该能看见 `PS`，接下来的 `python` 命令在这里运行。

## 自己写一个只认识一次运算的编译器 { #one-operator }

手写四条指令已经能指挥机器完成一项计算。能否让程序代我们写？把目标缩小到 `position := initial + rate` 这样的形状，等号右边只准有两个变量和一个运算符。此处只借它练习数字运算，暂时不考虑计量单位。

在 `mini_compiler.py` 旁边新建 `pair.py`，不要把后缀存成 `.py.txt`。先看下表，试着把纸上的三条指令填到代码的 `return` 位置。左边的变量等最后再写，以免提前覆盖仍要读取的值。

| 看到的部分 | 翻译时要记住什么 | 本例中生成什么 |
| --- | --- | --- |
| `position :=` | 记下目的地，先不写回 | 暂无 |
| `initial` | 把第一个数装进 ACC | `LD initial` |
| `+ rate` | 用第二个数做加法 | `ADD rate` |
| `#` | 右边完整结束，写回左边 | `ST position` |

下面是一份可以直接运行的写法。`scan` 只负责把字符切成单词，`compile_pair` 负责写出三条指令，`run` 才真正去算数。第一行从刚才的文件中借用已有的扫描器、名字集合和机器。

~~~python
from mini_compiler import NAMES, run, scan

def compile_pair(source):
    words = scan(source)
    if len(words) != 6:
        raise ValueError("只接受一条形如 x := a + b 的赋值")
    target, assign, a, op, b, end = words
    if assign != ":=" or op not in ("+", "*") or end != "#":
        raise ValueError("符号或次序不对")
    if target not in NAMES or a not in NAMES or b not in NAMES:
        raise ValueError("三个位置都要填已声明的变量名")
    instruction = "ADD" if op == "+" else "MULT"
    return [("LD", a), (instruction, b), ("ST", target)]

code = compile_pair("position := initial + rate")
print(code)
print(run(code, {}, 0.25)["position"])
~~~

保存后运行 `python pair.py`。第一行是刚生成的三条指令，第二行才是 `10.25`。把倒数第三行的 `+` 换成 `*`，再次保存和运行，只有中间那条指令变成 `MULT rate`，结果变成 `2.5`。这里 `{}` 表示指令没有用到另存的常数。

现在换回完整的 `position := initial + rate * 60`。这一次会在 `len(words)` 处报错。原来连结束标记共六个单词，现在有八个。只放宽数量限制仍然不够，后面那行只给六个位置起了名字，而且一条算术指令装不下两个运算。要支持任意多次加法、乘法和括号，程序得先找出哪些部分可以组成一个整体。

## 自己修一个函数 { #repair }

接下来回到 `mini_compiler.py`。先保留一份原文件，再运行 `python mini_compiler.py --mine --test`。初稿会报告“通过 2/5”，另外三条会列出期望值和实际值。稍后再跑同一条命令就能看出改动是否有效。

用文本编辑器打开 `mini_compiler.py`，找到开头的 `def my_expression(p):`。从这一行到第一个单独的 `return left` 为止是练习范围。请保留下方的 `SOURCE` 和其余函数。`def` 定义一段以后可以按名字调用的代码，`return` 把结果交还给调用者。Python 用每行前面的空格表示哪几行属于同一段，保持原有缩进。

| 可以用的操作 | 做什么 | 读完 `initial` 后，眼前是 `+ rate * 60` |
| --- | --- | --- |
| `p.peek()` | 看一眼接下来是什么 | 返回 `"+"`，输入位置没动 |
| `p.take("+")` | 核对并取走一个加号 | 下一眼会看到 `rate` |
| `p.factor()` | 取走一个名字、一个整数或一整对括号包围的表达式 | 先取走加号后调用，得到 `"rate"`，留下 `* 60` |
| `("*", a, b)` | 把三项打成一组，表示以后要把 `a` 和 `b` 相乘 | 不读取输入，也不立即算数 |

初稿的 `while` 会在条件为真时反复执行缩进的几行。读到 `initial + rate` 就把它们合成一组，等 `*` 出现已经晚了。要是遇到 `+` 时能把右边的一整段乘法都读完，问题就解决了。

**先试着自己改。** 写一个小函数 `term()`，先取一个因子，只要下一个是乘号，就取走它并再读一个因子。外面则用相同办法连接若干个项，只处理加号。加号左边也可能是乘法，所以开头同样要读完整的一项。

在终端里检查。请保留 `--mine`，否则测到的是参考实现。

~~~text
python mini_compiler.py --mine --test
~~~

| 输入的右部 | 正确的计算次序 | 初稿结果 | 可以查出什么 |
| --- | --- | ---: | --- |
| `rate * 60` | `0.25 × 60 = 15` | 15 | 单独的乘法能工作 |
| `(initial + rate) * 60` | `10.25 × 60 = 615` | 615 | 圆括号能把里面的运算变成整体 |
| `initial + rate * 60` | `10 + 15 = 25` | 615 | 加号右边的乘法有没有读完 |
| `2 * 3 + 4 * 5` | `6 + 20 = 26` | 50 | 加号左右是否都能接收乘积 |
| `2 + 3 * (4 + 5)` | `2 + 3 × 9 = 29` | 45 | 括号中的加法能否交回给外面的乘法 |

??? success "展开对照写法和一次完整跟踪"

    把原来的 `my_expression` 整段替换为下面的代码。保存后重新运行测试，应从“通过 2/5”变为“通过 5/5”。

    ~~~python
    def my_expression(p):
        def term():
            part = p.factor()
            while p.peek() == "*":
                p.take("*")
                part = ("*", part, p.factor())
            return part

        result = term()
        while p.peek() == "+":
            p.take("+")
            result = ("+", result, term())
        return result
    ~~~

    看第三条输入。`#` 是程序加在末尾的结束标记。每次返回只交还分好组的结构，暂时没有任何数值运算。

    | 步 | 谁在工作 | 还未取走的单词 | 此刻发生的事 |
    | --- | --- | --- | --- |
    | 1 | 第一次 `term` | `+ rate * 60 #` | 取走 `initial` |
    | 2 | 第一次 `term` | `+ rate * 60 #` | 加号不属于本项，返回 `initial` |
    | 3 | 外层 | `rate * 60 #` | 取走加号，调用第二次 `term` |
    | 4 | 第二次 `term` | `* 60 #` | 取走 `rate`，发现乘法还未完成 |
    | 5 | 第二次 `term` | `60 #` | 取走乘号 |
    | 6 | 第二次 `term` | `#` | 取走 `60`，组合并返回 `("*", "rate", "60")` |
    | 7 | 外层 | `#` | 把返回的整组接到加号右侧，交回赋值程序 |
    | 8 | 赋值程序 | 已读完 | 核对并取走 `#`，确认没有落下单词 |

    试着把乘法循环里的 `while` 换成 `if`。这五条仍能通过，却没遇到一项里有两个乘号的情况。用 `python mini_compiler.py --mine "position := 2 * 3 * 4"` 再试。只读一次乘号会留下 `* 4`，最后核对 `#` 时失败。恢复循环就能先得 6，再得 24。

课本把“按规则给单词分组”叫作语法分析（Syntax Analysis）。`factor`、`term`、`my_expression` 分别对应因子、项和表达式。现在去读 [第 5 章](ch05-top-down-parsing.md#parser-loops)，就能把纸面上的 `F`、`T`、`E` 对应到刚改过的代码。第 6、7 章则教你用另一种方法得到同样的分组。

## 四行中间结果，为什么能变成两行 { #lower }

用参考版本再跑一次，找到“分组”下面的四行。每行叫作四元式（Quadruple），依次写运算、两个输入、输出。`_` 表示这个位置没用。`T1` 等是编译器给中途结果起的名字。

| 原来的行 | 它从哪里取得输入 | 编译时可以做的决定 |
| --- | --- | --- |
| `(inttoreal, 60, _, T1)` | 源程序里的整数字面量 | 转成实数必为 `60.0`，可直接代入下一行 |
| `(*, rate, T1, T2)` | 本次速度和转换结果 | 保留乘法，写成 `(*, rate, 60.0, T2)` |
| `(+, initial, T2, T3)` | 初始位置和乘积 | 下一行只把它交给 `position`，加法可以直接写入该变量 |
| `(:=, T3, _, position)` | 最后一个临时结果 | 上一行已写成 `(+, initial, T2, position)`，不再复制 |

文件里的 `translate` 生成左列，`optimize` 完成右列。小语言把每个整数字面量先转为实数，三个变量都预先声明为实数。`rate` 的值要等执行时才有，不能把整条乘法也折成 `15.0`。可以用 `python mini_compiler.py --rate 0.5` 验证。

接着 `generate` 把每个保留下来的运算独立翻译成取数、运算、存数三条指令。数字 `60.0` 放在常数区的 `K1` 中。对照默认值和 `--rate 0.5` 两次输出的指令，看看哪两行在手写版中消失了。

| 指令 | 默认的 ACC | 改速度后的 ACC | 刚做的事 |
| --- | ---: | ---: | --- |
| `LD rate` | 0.25 | 0.50 | 读速度 |
| `MULT K1` | 15 | 30 | 算出乘积 |
| `ST T2` | 15 | 30 | 暂存乘积，防止下次取数覆盖它 |
| `LD initial` | 10 | 10 | 取初始位置，ACC 已失去乘积 |
| `ADD T2` | 25 | 40 | 从内存取回乘积来做加法 |
| `ST position` | 25 | 40 | 写回结果 |

手写版利用加法可以交换两个输入的性质，直接在乘积上加 `initial`。若要求的是 `initial − 乘积`，沿用这个改法就会算出 `15 − 10 = 5`，把本应得到的 `10 − 15 = −5` 算反。这个减法只在纸面上讨论。小程序目前只接受加法和乘法。

## 改坏一个地方，定位在哪一步 { #diagnose }

把下面每行分别放进 `python mini_compiler.py "这里换成源程序"` 的引号内。先用纸盖住右栏。程序只在某一阶段成功后打印这一阶段的产物，报错时可以从最后一条成功的输出往下找。

| 输入 | 最早能确定问题的地方 | 为什么更早一步还看不出来 |
| --- | --- | --- |
| `position : = rate` | 词法。单独的冒号没有对应的单词 | 这个小语言只接受紧挨着的 `:=` |
| `position := initial + * 60` | 语法。加号右边缺少因子 | 加号和乘号各自都是合法单词 |
| `position := speed * 60` | 语义。找不到 `speed` 的声明 | `speed` 是合法的名字，乘法的结构也成立 |
| `position := initial + rate * 60 )` | 语法。期待 `#` 时读到了 `)` | 前面已经能组成完整表达式，必须确认输入也恰好耗尽 |

最后换个方向想。`position := rate * 60` 能编译，跑出来也是 15，但题目要的是最终位置。这段程序漏加了出发位置。只看语法规则和已有声明，编译器无法知道你本来要解决什么问题。要发现这一类错误，需要一组知道正确结果的输入。

回到 [第 1 章的编译阶段](ch01-introduction.md#first-trace)，或按疑问继续读 [单词边界](ch04-lexical-analysis.md#lookahead-end)、[四元式](ch08-syntax-directed-translation.md#result-place)、[目标指令](ch12-code-generation.md#acc-operand)。
