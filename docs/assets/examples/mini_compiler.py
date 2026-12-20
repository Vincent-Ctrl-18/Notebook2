"""编译一条赋值语句。仅用 Python 3 标准库，不执行传入的 Python 代码。

python mini_compiler.py                     运行参考编译器
python mini_compiler.py --mine              运行你正在修改的版本
python mini_compiler.py --mine --test       用小例子检查改动
python mini_compiler.py "position := (initial + rate) * 60"

源语言只有已声明的实数变量、十进制非负整数、加法、乘法、圆括号和 := 。
每个整数字面量进入运算或赋值前转实数。请用小数值和短表达式练习。
"""
import argparse
import math
import re
import sys


def my_expression(p):
    """动手处。初稿故意把 + 和 * 当作同一级，试着只改这个函数。"""
    left = p.factor()
    while p.peek() in ("+", "*"):
        op = p.take()
        right = p.factor()
        left = (op, left, right)
    return left


SOURCE = "position := initial + rate * 60"
NAMES = {"position", "initial", "rate"}  # 已声明的名字。此时还没有运行时的值。


def scan(source):
    """按字符位置向前走，不能悄悄跳过不认识的字符。"""
    pattern = re.compile(r"\s+|:=|[a-z][a-z0-9]*|[0-9]+|[+*()]")
    words = []
    i = 0
    while i < len(source):
        match = pattern.match(source, i)
        if match is None:
            raise ValueError(f"词法错误：第 {i+1} 个字符 {source[i]!r} 无法组成单词")
        if not match.group().isspace():
            words.append(match.group())
        i = match.end()
    return words + ["#"]  # 结束标记由扫描器补上


class Parser:
    def __init__(self, words, expression):
        self.words = words
        self.i = 0
        self.expression = expression

    def peek(self):
        return self.words[self.i]       # 只看，不前进

    def take(self, expected=None):
        word = self.peek()
        if expected is not None and word != expected:
            raise ValueError(f"语法错误：期待 {expected}，却读到 {word}")
        self.i += 1
        return word

    def assignment(self):
        if not self.peek()[0].isalpha():
            raise ValueError("语法错误：赋值左边需要一个名字")
        name = self.take()
        self.take(":=")
        tree = self.expression(self)
        self.take("#")                  # 否则可能漏掉多余的右括号等
        return name, tree

    def factor(self):
        if self.peek() == "(":
            self.take("(")
            inside = self.expression(self)
            self.take(")")
            return inside
        if self.peek()[0].isalnum():
            return self.take()
        raise ValueError(f"语法错误：需要名字、整数或左括号，却读到 {self.peek()}")


def expression(p):
    """参考实现。树的叶子是单词，分支为 (运算符, 左子树, 右子树)。"""
    def term():
        left = p.factor()
        while p.peek() == "*":
            p.take("*")
            left = ("*", left, p.factor())
        return left

    left = term()
    while p.peek() == "+":
        p.take("+")
        left = ("+", left, term())
    return left


def show(tree):
    if isinstance(tree, str):
        return tree
    op, left, right = tree
    return f"({show(left)} {op} {show(right)})"


def translate(name, tree):
    """先检查名字。递归返回结果的位置，写完孩子再写父结点。"""
    rows = []

    def lookup(word):
        if word not in NAMES:
            raise ValueError(f"语义错误：{word} 未声明")
        return word

    def emit(op, a, b):
        result = f"T{len(rows)+1}"      # 大写 T 不会和源程序里的小写名字冲突
        rows.append((op, a, b, result))
        return result

    def visit(node):
        if isinstance(node, str):
            if node.isdigit():
                return emit("inttoreal", node, "_")
            return lookup(node)
        op, left, right = node
        a = visit(left)
        b = visit(right)
        return emit(op, a, b)

    lookup(name)
    value = visit(tree)
    rows.append((":=", value, "_", name))
    return rows


def optimize(rows):
    """把常数转换移到编译时。仅在单棵树的根紧跟赋值时合并这两行。"""
    constants = {}
    new = []
    for op, a, b, result in rows:
        if op == "inttoreal":
            number = float(a)
            if not math.isfinite(number):
                raise ValueError("常量过大，请换一个小整数")
            constants[result] = number
        elif op == ":=" and new and new[-1][3] == a:
            # 根临时量只被这一次赋值使用。保留其运算，改写目的地。
            new[-1] = (*new[-1][:3], result)
        else:
            new.append((op, constants.get(a, a), constants.get(b, b), result))
    return new


def generate(rows):
    """常数也放在内存里。每行都从 LD 开始，以 ST 结束，便于逐行对照。"""
    code, pool = [], {}

    def address(value):
        if isinstance(value, float):
            key = f"K{len(pool)+1}"
            pool[key] = value
            return key
        return value

    for op, a, b, result in rows:
        code.append(("LD", address(a)))
        if op != ":=":
            instruction = {"+": "ADD", "*": "MULT"}[op]
            code.append((instruction, address(b)))
        code.append(("ST", result))
    return code, pool


def run(code, pool, rate, trace=False):
    """模拟目标机执行。实数变量在这里才取得本次运行的值。"""
    memory = dict(pool, initial=10.0, rate=rate, position=0.0)
    acc = None
    for op, m in code:
        if op == "LD":
            acc = memory[m]
        elif op == "MULT":
            acc *= memory[m]
        elif op == "ADD":
            acc += memory[m]
        elif op == "ST":
            memory[m] = acc
        else:
            raise ValueError(f"未知指令 {op}")
        if not math.isfinite(acc):
            raise ValueError("数值过大，请用较小的数练习")
        if trace:
            print(f"  {op:4} {m:9} ACC = {acc}")
    return memory


def compile_line(source, parse=expression, trace=False):
    words = scan(source)
    if trace:
        print("单词", " ".join(words))
    name, tree = Parser(words, parse).assignment()
    if trace:
        print("分组", name, ":=", show(tree))
    rows = translate(name, tree)
    reduced = optimize(rows)
    if trace:
        for label, group in [("四元式", rows), ("优化后", reduced)]:
            print(label)
            for row in group:
                print(" ", "(" + ", ".join(map(str, row)) + ")")
    code, pool = generate(reduced)
    if trace:
        print("常数区", pool)
    return name, code, pool


def test(parse):
    cases = [
        ("rate * 60", 15.0),
        ("(initial + rate) * 60", 615.0),
        ("initial + rate * 60", 25.0),
        ("2 * 3 + 4 * 5", 26.0),
        ("2 + 3 * (4 + 5)", 29.0),
    ]
    failed = 0
    for rhs, expected in cases:
        try:
            name, code, pool = compile_line("position := " + rhs, parse)
            actual = run(code, pool, 0.25)[name]
        except (ValueError, IndexError, RecursionError) as error:
            actual = str(error)
        if actual != expected:
            failed += 1
            print(f"未通过 {rhs}，期望 {expected}，得到 {actual}")
    print(f"通过 {len(cases) - failed}/{len(cases)}")
    return int(failed != 0)


def main():
    cli = argparse.ArgumentParser(description="从一条赋值语句生成并执行累加器指令")
    cli.add_argument("source", nargs="?", default=SOURCE)
    cli.add_argument("--rate", type=float, default=0.25, help="运行时 rate 的值")
    cli.add_argument("--mine", action="store_true", help="改用文件开头的练习函数")
    cli.add_argument("--test", action="store_true", help="用五条表达式检查运算顺序")
    args = cli.parse_args()
    parse = my_expression if args.mine else expression
    if args.test:
        return test(parse)
    try:
        if not math.isfinite(args.rate):
            raise ValueError("rate 需要是有限实数")
        name, code, pool = compile_line(args.source, parse, trace=True)
        result = run(code, pool, args.rate, trace=True)
        print(name, "=", result[name])
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    except RecursionError:
        print("表达式太深，请减少括号或运算符", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
