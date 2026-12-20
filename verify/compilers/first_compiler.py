"""Run the student download, the printed repair and the worked traces independently."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import re
import subprocess
import sys
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "docs/assets/examples/mini_compiler.py"
LESSON = (ROOT / "docs/compilers/first-compiler.md").read_text(encoding="utf-8")
sys.path.insert(0, str(SCRIPT.parent))
sys.dont_write_bytecode = True  # Don't put an import cache inside the published assets.
import mini_compiler as c  # noqa: E402


def command(*args, status=0):
    run = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *args],
                         encoding="utf-8", capture_output=True)
    assert run.returncode == status, (run.stdout, run.stderr)
    return run.stdout, run.stderr


def outcome(rhs, parse=c.expression, rate=0.25):
    name, code, pool = c.compile_line("position := " + rhs, parse)
    return c.run(code, pool, rate)[name]


def failure(source, message):
    try:
        c.compile_line(source)
    except ValueError as error:
        assert message in str(error), str(error)
    else:
        raise AssertionError(source)


# Extract the actual code blocks shown to readers, including indentation in a details block.
hand, missing_store, pair, repair = [dedent(b) for b in re.findall(r"~~~python\n(.*?)\n *~~~", LESSON, re.S)]
space = {}
log = StringIO()
with redirect_stdout(log):
    exec(hand, space)
assert log.getvalue().splitlines() == ["25.0", "40.0"]
assert c.run(space["code"][:-1], {"K1": 60.0}, 0.25)["position"] == 0.0
with redirect_stdout(log):
    exec(missing_store, space)
assert log.getvalue().splitlines()[-1] == "0.0" and "ACC = 25.0" in log.getvalue()
for symbol, instruction, result in [("+", "ADD", 10.25), ("*", "MULT", 2.5)]:
    pair_space = {}
    with redirect_stdout(StringIO()):
        exec(pair.replace("initial + rate", f"initial {symbol} rate"), pair_space)
    assert pair_space["code"] == [("LD", "initial"), (instruction, "rate"), ("ST", "position")]
    assert c.run(pair_space["code"], {}, 0.25)["position"] == result
    try:
        pair_space["compile_pair"](c.SOURCE)
    except ValueError as error:
        assert "只接受一条" in str(error) and len(c.scan(c.SOURCE)) == 8
    else:
        raise AssertionError("The one-operator compiler accepted two operators")
exec(repair, space)
fixed = space["my_expression"]
exec(repair.replace("while", "if", 1), space)
once = space["my_expression"]
with redirect_stdout(StringIO()):
    assert c.test(fixed) == c.test(once) == 0
try:
    outcome("2 * 3 * 4", once)
except ValueError as error:
    assert "期待 #，却读到 *" in str(error)
else:
    raise AssertionError("A single multiplier must leave the second * unconsumed")
assert outcome("2 * 3 * 4", fixed) == 24

text, _ = command()
assert "分组 position := (initial + (rate * 60))" in text
assert [float(v) for v in re.findall(r"ACC = ([\d.]+)", text)] == [0.25, 15, 15, 10, 25, 25]
assert "position = 615.0" in command("--mine")[0]
other = command("--rate", "0.5")[0]
assert "position = 40.0" in other
assert [float(v) for v in re.findall(r"ACC = ([\d.]+)", other)] == [0.50, 30, 30, 10, 40, 40]
assert "5/5" in command("--test")[0]
assert "2/5" in command("--mine", "--test", status=1)[0]
assert [outcome(expr, c.my_expression) for expr in
        ("rate*60", "(initial+rate)*60", "initial+rate*60", "2*3+4*5", "2+3*(4+5)")] == [15, 615, 615, 50, 45]
assert c.scan(c.SOURCE) == ["position", ":=", "initial", "+", "rate", "*", "60", "#"]
assert c.scan("position:=initial+rate*60") == c.scan(c.SOURCE)
name, tree = c.Parser(c.scan(c.SOURCE), c.expression).assignment()
rows = c.translate(name, tree)
assert rows == [("inttoreal", "60", "_", "T1"), ("*", "rate", "T1", "T2"),
                ("+", "initial", "T2", "T3"), (":=", "T3", "_", "position")]
assert c.optimize(rows) == [("*", "rate", 60.0, "T2"), ("+", "initial", "T2", "position")]
name, code, pool = c.compile_line(c.SOURCE)
assert pool == {"K1": 60.0}
assert code == [("LD", "rate"), ("MULT", "K1"), ("ST", "T2"),
                ("LD", "initial"), ("ADD", "T2"), ("ST", "position")]
assert 10 - 15 == -5 and 15 - 10 == 5
assert outcome("rate * 60") == 15
assert outcome("(initial+rate)*60") == 615
assert outcome("initial") == 10 and outcome("17") == 17
for source, stage in [
    ("position : = rate", "词法"), ("position := initial + * 60", "语法"),
    ("position := speed * 60", "语义"), ("position := initial + rate * 60 )", "语法"),
    ("speed:=rate", "语义"), ("position:=rate#", "词法"), ("", "语法"),
    ("position:=()", "语法"), ("position:=2 3", "语法"), ("position:=rate@", "词法"),
]:
    failure(source, stage)
    assert stage in command(source, status=1)[1]

# The same compiled instructions must work for new inputs, including negative rates.
for rate in (-1.0, 0, 0.25, 0.5, 3):
    assert c.run(code, pool, rate)["position"] == 10 + rate * 60
for a, b, d in product(range(4), repeat=3):
    for rhs, answer in [(f"{a}+{b}*{d}", a + b*d), (f"({a}+{b})*{d}", (a+b)*d),
                        (f"{a}*({b}+{d})", a*(b+d)), (f"{a}*{b}+{d}*rate", a*b+d*0.25)]:
        assert outcome(rhs, fixed) == outcome(rhs) == answer
print("动手编译：参考实现、练习初稿、页面修复代码、边界输入与目标指令均已复算。")
