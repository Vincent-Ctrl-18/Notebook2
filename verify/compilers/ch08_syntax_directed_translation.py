"""Recalculate syntax-directed attributes, target code and backpatching traces."""

from fractions import Fraction
from itertools import product
from operator import add, mul, sub
from pathlib import Path
import re


ARITHMETIC = {"+": add, "*": mul, "-": sub}


def postfix(tree):
    if not isinstance(tree, tuple):
        return [tree]
    op, left, right = tree
    return postfix(left) + postfix(right) + [op]


def eval_postfix(tokens):
    stack = []
    histories = []
    for token in tokens:
        if token in ARITHMETIC:
            right, left = stack.pop(), stack.pop()
            stack.append(ARITHMETIC[token](left, right))
        else:
            stack.append(token)
        histories.append(tuple(stack))
    return histories


def addresses(declarations):
    layout = []
    offset = 0
    widths = {"integer": 4, "real": 8}
    for spelling, kind in declarations:
        layout.append((spelling, offset, widths[kind]))
        offset += widths[kind]
    return layout, offset


def value(symbol, env):
    return env[symbol] if symbol in env else symbol


def run(instructions, env, start, stop=None):
    pc = start
    seen = []
    while pc in instructions and pc != stop:
        assert len(seen) < 40, "expected a bounded trace"
        seen.append(pc)
        op, a, b, target = instructions[pc]
        lhs, rhs = value(a, env), value(b, env)
        if op == "j":
            pc = target
        elif op in {"j<", "j>", "jnz"}:
            condition = {"j<": lambda: lhs < rhs, "j>": lambda: lhs > rhs, "jnz": lambda: bool(lhs)}[op]()
            pc = target if condition else pc + 1
        else:
            if op == ":=":
                env[target] = lhs
            elif op == "inttoreal":
                env[target] = float(lhs)
            elif op == "-" and b == "_":
                env[target] = -lhs
            elif op == ">":
                env[target] = lhs > rhs
            elif op == "∨":
                env[target] = bool(lhs) or bool(rhs)
            else:
                env[target] = ARITHMETIC[op](lhs, rhs)
            pc += 1
    return seen, env


class Quads:
    def __init__(self, start=1):
        self.nextquad = start
        self.rows = {}

    def gen(self, op, first="_", second="_", target=0):
        position = self.nextquad
        self.rows[position] = (op, first, second, target)
        self.nextquad += 1
        return position

    def patch(self, chain, target):
        for position in chain:
            op, first, second, unresolved = self.rows[position]
            assert unresolved == 0
            self.rows[position] = (op, first, second, target)

    def condition(self, tree):
        op, left, *children = tree
        if op == "not":
            yes, no = self.condition(left)
            return no, yes
        if op in {"and", "or"}:
            yes, no = self.condition(left)
            start_right = self.nextquad
            other_yes, other_no = self.condition(children[0])
            if op == "or":
                self.patch(no, start_right)
                return yes + other_yes, other_no
            self.patch(yes, start_right)
            return other_yes, no + other_no
        other = children[0] if children else "_"
        return [self.gen(op, left, other)], [self.gen("j")]


def compile_lecture_while():
    code = Quads(100)
    test = code.nextquad
    truth, false = code.condition(("or", ("j<", "a", "b"),
                                   ("and", ("j<", "c", "d"), ("j<", "e", "f"))))
    code.patch(truth, code.nextquad)
    then, inner_next = code.condition(("j<", "c", "d"))
    code.patch(then, code.nextquad)
    code.gen("+", "y", "z", "T1")
    code.gen(":=", "T1", target="x")
    code.patch(inner_next, test)
    code.gen("j", target=test)
    code.patch(false, code.nextquad)
    code.gen(":=", 1, target="x")
    return code


def main():
    rows = {1: ("+", "b", "c", "T1"), 2: ("*", "a", "T1", "T2"), 3: (":=", "T2", "_", "x")}
    for c, total in [(4, 14), (5, 16)]:
        values = run(rows, dict(a=2, b=3, c=c), 1)[1]
        assert (values["T1"], values["T2"], values["x"]) == (3 + c, total, total)
        assert run({**rows, 2: ("*", "a", 7, "T2")}, dict(a=2, b=3, c=c), 1)[1]["x"] == 14

    a, b, c = [("jnz", name) for name in "ABC"]
    old, new = Quads(100), Quads(100)
    for block, tree, exits in [
        (old, ("or", a, ("and", b, c)), ([100, 104], [103, 105])),
        (new, ("and", ("or", a, b), c), ([104], [103, 105])),
    ]:
        yes, no = block.condition(tree)
        assert (yes, no) == exits
        block.patch(yes, 106)
        block.patch(no, 111)
    assert [i for i in new.rows if new.rows[i] != old.rows[i]] == [100]
    assert [new.rows[i][-1] for i in range(100, 106)] == [104, 102, 104, 111, 106, 111]
    inputs = dict(A=True, B=False, C=False)
    assert run(old.rows, inputs, 100)[0] == [100] and old.rows[100][-1] == 106
    assert run(new.rows, inputs, 100)[0] == [100, 104, 105] and new.rows[105][-1] == 111
    # Dragon fig. 5.9. The numbered write actions need both entry and type.
    dependencies = {5: (4,), 6: (5, 3), 7: (5,), 8: (7, 2), 9: (7,), 10: (9, 1)}
    for order in [(5, 6, 7, 8, 9, 10), (5, 7, 9, 10, 8, 6)]:
        ready = {1: "id1", 2: "id2", 3: "id3", 4: "real"}
        symbols = {}
        for node in order:
            kind, *entry = (ready[x] for x in dependencies[node])
            ready[node] = kind
            if entry:
                symbols[entry[0]] = kind
        assert symbols == {"id1": "real", "id2": "real", "id3": "real"}

    subexpressions = []
    joined = []
    for c in "abc*de-/+":
        if c.isalpha():
            subexpressions.append(c)
        else:
            right, left = subexpressions.pop(), subexpressions.pop()
            subexpressions.append(f"({left}{c}{right})")
        joined.append(",".join(subexpressions))
    assert joined == [
        "a", "a,b", "a,b,c", "a,(b*c)", "a,(b*c),d", "a,(b*c),d,e", "a,(b*c),(d-e)",
        "a,((b*c)/(d-e))", "(a+((b*c)/(d-e)))",
    ]
    repeated = {
        0: ("-", "c", "_", "t1"), 1: ("*", "b", "t1", "t2"), 2: ("-", "c", "_", "t3"),
        3: ("*", "b", "t3", "t4"), 4: ("+", "t2", "t4", "t5"), 5: (":=", "t5", "_", "a"),
    }
    _, result = run(repeated, {"b": 3, "c": 2}, 0)
    assert [result[key] for key in "t1 t2 t3 t4 t5 a".split()] == [-2, -6, -2, -6, -12, -12]
    assert result["t2"] * 2 == result["a"]

    if_else = {1: ("j>", "x", 2, 4), 2: (":=", 1, "_", "y"), 3: ("j", "_", "_", 5), 4: (":=", 2, "_", "y")}
    for x, way, expected in [(2, [1, 2, 3], 1), (4, [1, 4], 2)]:
        path, out = run(if_else, {"x": x}, 1)
        assert path == way and out["y"] == expected
    assert run(if_else | {3: ("j", "_", "_", 4)}, {"x": 2}, 1)[1]["y"] == 2
    # Ex 8.1–8.4, Q2–Q4: source ordering and attributes.
    exp_conversion = {
        1: ("inttoreal", 60, "_", "t1"), 2: ("*", "id3", "t1", "t2"),
        3: ("+", "id2", "t2", "t3"), 4: (":=", "t3", "_", "id1"),
    }
    chapter = (Path(__file__).resolve().parents[2] / "docs/compilers/ch08-syntax-directed-translation.md").read_text(encoding="utf-8")
    figure = chapter.split('id="typed-expression-tree"', 1)[1].split("</figure>", 1)[0]
    shown = re.findall(r"<strong>第 (\d) 条</strong> <code>\(([^)]+)\)</code>", figure)
    assert [(int(step), terms.split(", ")) for step, terms in shown] == [
        (step, list(map(str, quad))) for step, quad in exp_conversion.items()
    ]
    computed = run(exp_conversion, {"id2": 1.5, "id3": 2.5}, 1)[1]
    assert [computed[value] for value in ("t1", "t2", "t3", "id1")] == [60.0, 150.0, 151.5, 151.5]
    assert postfix(("+", 12, ("*", "a", "b"))) == [12, "a", "b", "*", "+"]
    assert postfix(("+", ("*", "a", "b"), "c")) == ["a", "b", "*", "c", "+"]
    assert eval_postfix(postfix(("+", 5, ("*", 3, 4))))[-2:] == [(5, 12), (17,)]
    assert eval_postfix(postfix(("+", 2, ("*", 6, 5))))[-2:] == [(2, 30), (32,)]
    assert addresses([("a", "integer"), ("b", "real"), ("c", "integer")]) == (
        [("a", 0, 4), ("b", 4, 8), ("c", 12, 4)], 16,
    )
    assert addresses([("u", "real"), ("v", "integer"), ("w", "real")]) == (
        [("u", 0, 8), ("v", 8, 4), ("w", 12, 8)], 20,
    )

    # Ex 8.5, Q5–Q6: loop evaluation and stack operands.
    increase = {1: ("j<", "x", 3, 3), 2: ("j", "_", "_", 5),
                3: ("+", "x", 1, "x"), 4: ("j", "_", "_", 1)}
    trace, env = run(increase, {"x": 1}, 1)
    assert trace.count(1) == 3 and trace.count(3) == 2 and env["x"] == 3
    decrease = {1: ("j>", "x", 0, 3), 2: ("j", "_", "_", 5),
                3: ("-", "x", 1, "x"), 4: ("j", "_", "_", 1)}
    trace, env = run(decrease, {"x": 3}, 1)
    assert trace.count(1) == 4 and trace.count(3) == 3 and env["x"] == 0
    assert eval_postfix([8, 2, 3, "*", "-"]) == [(8,), (8, 2), (8, 2, 3), (8, 6), (2,)]

    # Ex 8.10–8.11, Q7: execute arithmetic and both Boolean translations.
    assignment = {1: ("-", "B", "_", "T1"), 2: ("+", "C", "D", "T2"),
                  3: ("*", "T1", "T2", "T3"), 4: (":=", "T3", "_", "A")}
    _, env = run(assignment, {"B": 2, "C": 3, "D": 4}, 1)
    assert [env[name] for name in ("T1", "T2", "T3", "A")] == [-2, 7, -14, -14]
    assert postfix(("+", "a", ("*", "b", "c"))) == ["a", "b", "c", "*", "+"]
    assert eval_postfix(postfix(("*", 2, ("+", 3, 4))))[-1] == (14,)
    full = {1: (">", "A", "B", "T1"), 2: ("∨", "T1", "C", "T2"), 3: (":=", "T2", "_", "x")}
    short = {1: ("j>", "A", "B", 5), 2: ("jnz", "C", "_", 5), 3: (":=", False, "_", "x"),
             4: ("j", "_", "_", 6), 5: (":=", True, "_", "x")}
    for a, b, c in product((4, 6), (4, 6), (False, True)):
        inputs = {"A": a, "B": b, "C": c}
        assert run(full, inputs.copy(), 1)[1]["x"] == run(short, inputs.copy(), 1)[1]["x"] == (a > b or c)
    assert run(short, {"A": 6, "B": 4, "C": False}, 1)[0] == [1, 5]

    # Ex 8.12/Q9/Q10: entries are produced by symbolic chain construction.
    p57 = Quads(100)
    assert p57.condition(("or", ("j<", "a", "b"), ("and", ("j<", "c", "d"), ("j<", "e", "f")))) == (
        [100, 104], [103, 105]
    )
    assert [row[3] for row in p57.rows.values()] == [0, 102, 104, 0, 0, 0]
    assert p57.nextquad == 106
    q9 = Quads()
    assert q9.condition(("and", ("j<", "a", "b"), ("j<", "c", "d"))) == ([3], [2, 4])
    assert [row[3] for row in q9.rows.values()] == [3, 0, 0, 0]
    q10 = Quads(12)
    assert q10.condition(("not", ("jnz", "flag"))) == ([13], [12])
    assert q10.nextquad == 14

    # Ex 8.13: construct and run the two mutually exclusive branches.
    example_if = Quads()
    yes, no = example_if.condition(("or", ("j>", "A", "B"), ("jnz", "C")))
    assert (yes, no, example_if.nextquad) == ([1, 3], [4], 5)
    example_if.patch(yes, example_if.nextquad)
    example_if.gen("+", "B", 1, "T1")
    example_if.gen(":=", "T1", target="B")
    skip_else = example_if.gen("j")
    example_if.patch(no, example_if.nextquad)
    example_if.gen("*", "A", "B", "T2")
    example_if.gen(":=", "T2", target="A")
    example_if.patch([skip_else], example_if.nextquad)
    assert skip_else == 7 and example_if.nextquad == 10
    assert list(example_if.rows.values()) == [
        ("j>", "A", "B", 5), ("j", "_", "_", 3), ("jnz", "C", "_", 5), ("j", "_", "_", 8),
        ("+", "B", 1, "T1"), (":=", "T1", "_", "B"), ("j", "_", "_", 10),
        ("*", "A", "B", "T2"), (":=", "T2", "_", "A"),
    ]
    without_jump = {idx if idx < 7 else idx - 1: row for idx, row in example_if.rows.items() if idx != 7}
    without_jump[4] = ("j", "_", "_", 7)
    wrong_path, wrong = run(without_jump, {"A": 2, "B": 3, "C": True}, 1)
    assert wrong_path == [1, 2, 3, 5, 6, 7, 8] and (wrong["A"], wrong["B"]) == (8, 4)
    for initial, expected_path, expected_ab in [
        ({"A": 2, "B": 3, "C": True}, [1, 2, 3, 5, 6, 7], (2, 4)),
        ({"A": 4, "B": 3, "C": False}, [1, 5, 6, 7], (4, 4)),
        ({"A": 2, "B": 3, "C": False}, [1, 2, 3, 4, 8, 9], (6, 3)),
    ]:
        trace, env = run(example_if.rows, initial, 1)
        assert trace == expected_path and (env["A"], env["B"]) == expected_ab

    # Ex 8.14: exact jump targets and one pass through each path.
    while_code = compile_lecture_while()
    assert while_code.nextquad == 112
    assert [while_code.rows[index][3] for index in range(100, 112)] == [
        106, 102, 104, 111, 106, 111, 108, 100, "T1", "x", 100, "x"
    ]
    def one_iteration(env):
        # Separate the first entry into 100 from a later loop return.
        op, a, b, target = while_code.rows[100]
        assert op == "j<"
        next_pc = target if env[a] < env[b] else 101
        return run(while_code.rows, env, next_pc, stop=100)

    common = {"e": 4, "f": 3, "y": 7, "z": 9, "x": 0}
    trace, env = one_iteration(dict(common, a=0, b=1, c=0, d=1))
    assert trace == [106, 108, 109, 110] and env["x"] == 16
    trace, env = one_iteration(dict(common, a=0, b=1, c=3, d=2))
    assert trace == [106, 107] and env["x"] == 0
    trace, env = one_iteration(dict(common, a=2, b=1, c=0, d=1))
    assert trace == [101, 102, 104, 105, 111] and env["x"] == 1

    # Q11 and Q13: successor marker versus actual jump instruction.
    q11 = Quads(21)
    assert q11.gen("j") == 21 and q11.nextquad == 22
    q13 = Quads()
    truth, statement_next = q13.condition(("or", ("jnz", "p"), ("jnz", "q")))
    q13.patch(truth, q13.nextquad)
    q13.gen(":=", 1, target="x")
    q13.patch(statement_next, q13.nextquad)
    q13.gen(":=", 2, target="y")
    assert [q13.rows[index][3] for index in range(1, 7)] == [5, 3, 5, 6, "x", "y"]
    assert run(q13.rows, {"p": True, "q": False}, 1)[0] == [1, 5, 6]
    assert run(q13.rows, {"p": False, "q": True}, 1)[0] == [1, 2, 3, 5, 6]
    assert run(q13.rows, {"p": False, "q": False}, 1)[0] == [1, 2, 3, 4, 6]
    print("CMP-08 verified: attributes, assignment, Boolean values and control-flow backpatching")


if __name__ == "__main__":
    main()
