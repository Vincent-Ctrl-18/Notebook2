"""Verify section 8.3 expression layouts and both control-flow paths."""

from enum import Enum
from fractions import Fraction
import operator
import re


ORDINARY = {"∨": 1, "∧": 2, "≤": 3, ">": 3, "+": 4, "-": 4, "*": 5, "/": 5}
OPERATIONS = {
    "+": operator.add, "-": operator.sub, "*": operator.mul,
    "/": lambda left, right: Fraction(left) / Fraction(right),
    "≤": operator.le, ">": operator.gt, "∧": operator.and_, "∨": operator.or_,
}


def expression(text, precedence=ORDINARY, right_associative=()):
    tokens = iter(re.findall(r"\d+|[a-z]|[+\-*/()$≤>∨∧]", text))
    current = next(tokens, None)

    def take():
        nonlocal current
        consumed = current
        current = next(tokens, None)
        return consumed

    def parse(minimum=0):
        token = take()
        if token == "(":
            left = parse()
            assert take() == ")"
        elif token == "-":
            left = ("neg", parse(max(precedence.values()) + 1))
        else:
            left = int(token) if token.isdigit() else token
        while current in precedence and precedence[current] >= minimum:
            op = take()
            right = parse(precedence[op] + (op not in right_associative))
            left = (op, left, right)
        return left

    root = parse()
    assert current is None
    return root


def postfix(tree):
    if not isinstance(tree, tuple):
        return (tree,)
    op, *children = tree
    return tuple(token for child in children for token in postfix(child)) + (op,)


class Jump(Enum):
    IF_FALSE = 'jf'
    ALWAYS = 'j'


def execute_postfix(code, initial):
    memory = initial.copy()
    stack = []
    steps = []
    position = 1
    while position <= len(code):
        token = code[position - 1]
        next_position = position + 1
        if token in OPERATIONS:
            right = stack.pop()
            left = stack.pop()
            stack.append(OPERATIONS[token](memory.get(left, left), memory.get(right, right)))
        elif token == ":=":
            source = stack.pop()
            memory[stack.pop()] = memory.get(source, source)
        elif isinstance(token, Jump):
            target = stack.pop()
            if token is Jump.ALWAYS or not stack.pop():
                next_position = target
        else:
            stack.append(token)
        steps.append((position, tuple(memory.get(item, item) for item in stack)))
        position = next_position
    return memory, steps, position


def emit_quads(tree, rows, counter):
    if not isinstance(tree, tuple):
        return tree
    op, *children = tree
    first, *rest = (emit_quads(child, rows, counter) for child in children)
    output = f"T{next(counter)}"
    rows.append(("-" if op == "neg" else op, first, rest[0] if rest else "_", output))
    return output


def triples(rows):
    names = {}
    result = []
    for position, (op, left, right, output) in enumerate(rows, 1):
        first = names.get(left, left)
        if op in (":=", "jump", "jumpf"):
            result.append((op, first, output))
        else:
            result.append((op, first, names.get(right, right)))
            names[output] = f"({position})"
    return result


def execute_ir(rows, initial):
    values = initial.copy()
    position = 1
    trace = []
    outputs = []
    while position <= len(rows):
        op, left, right, *explicit_destination = rows[position - 1]
        next_position = position + 1
        destination = explicit_destination[0] if explicit_destination else f"({position})"
        trace.append(position)
        if op == ":=":
            values[explicit_destination[0] if explicit_destination else right] = values.get(left, left)
        elif op in ("jumpf", "jump"):
            if op == "jump" or not values.get(left, left):
                target = explicit_destination[0] if explicit_destination else right
                next_position = int(target[1:-1])
        else:
            first = values.get(left, left)
            next_value = -first if right == "_" else OPERATIONS[op](first, values.get(right, right))
            values[destination] = next_value
            outputs.append(next_value)
        position = next_position
    return values, trace, position, outputs


# 8.6 and the two examples in the p.31 table.
assert postfix(expression("a*(b+c)")) == tuple("abc+*")
assert postfix(expression("a*(b+c*d)")) == tuple("abcd*+*")
tree = expression("a+b*c/(d-e)")
assert tree == ("+", "a", ("/", ("*", "b", "c"), ("-", "d", "e")))
assert postfix(tree) == tuple("abc*de-/+")
_, stack, _ = execute_postfix(postfix(tree), dict(a=2, b=3, c=4, d=8, e=6))
assert [values for _, values in stack] == [
    (2,), (2, 3), (2, 3, 4), (2, 12), (2, 12, 8),
    (2, 12, 8, 6), (2, 12, 2), (2, 6), (8,),
]

# 8.7. Use exactly the unusual operator precedence and associativity from p.33.
boolean = expression("x+y≤z ∨ a>0 ∧ (8+z)>3")
assert postfix(boolean) == ("x", "y", "+", "z", "≤", "a", 0, ">", 8, "z", "+", 3, ">", "∧", "∨")
custom = expression("a*b-c-d$e$f-g-h*i", {"-": 3, "*": 2, "$": 1}, "-*$")
assert custom == (
    "$", ("*", "a", ("-", "b", ("-", "c", "d"))),
    ("$", "e", ("*", ("-", "f", ("-", "g", "h")), "i")),
)
assert postfix(custom) == tuple("abcd--*efgh--i*$$")

# 8.8. Compile the input blocks, then calculate word addresses.
condition = expression("k>i+j")
true_value = expression("k-1")
false_value = expression("i*2-j*2")
words = ["k", 100, ":=", *postfix(condition), 0, Jump.IF_FALSE,
         "k", *postfix(true_value), ":=", 0, Jump.ALWAYS]
words[8] = len(words) + 1
words.extend(("k", *postfix(false_value), ":="))
words[15] = len(words) + 1
assert [word.value if isinstance(word, Jump) else word for word in words] == [
    "k", 100, ":=", "k", "i", "j", "+", ">", 18, "jf",
    "k", "k", 1, "-", ":=", 27, "j", "k", "i", 2, "*", "j", 2, "*", "-", ":=",
]
for i, j, expected, tail in ((2, 3, 99, range(11, 18)), (40, 60, -40, range(18, 27))):
    memory, trace, end = execute_postfix(words, dict(i=i, j=j))
    assert [position for position, _ in trace] == [*range(1, 11), *tail]
    assert memory["k"] == expected and end == 27 and trace[-1][1] == ()

# 8.9. Derive the listed tuples from the AST, then execute both layouts.
rows = []
emit_quads(expression("-(a+b)/(c-d)-(a+b*c)"), rows, iter(range(1, 8)))
assert rows == [
    ("+", "a", "b", "T1"), ("-", "T1", "_", "T2"), ("-", "c", "d", "T3"),
    ("/", "T2", "T3", "T4"), ("*", "b", "c", "T5"), ("+", "a", "T5", "T6"),
    ("-", "T4", "T6", "T7"),
]
tripled = triples(rows)
assert tripled == [
    ("+", "a", "b"), ("-", "(1)", "_"), ("-", "c", "d"), ("/", "(2)", "(3)"),
    ("*", "b", "c"), ("+", "a", "(5)"), ("-", "(4)", "(6)"),
]
for instructions in (rows, tripled):
    assert execute_ir(instructions, dict(a=2, b=4, c=7, d=5))[3] == [6, -6, 2, -3, 28, 30, -33]

rows = [(":=", 100, "_", "k")]
counter = iter(range(1, 7))
condition_output = emit_quads(condition, rows, counter)
rows.append(("jumpf", condition_output, "_", "(8)"))
true_output = emit_quads(true_value, rows, counter)
rows.extend(((":=", true_output, "_", "k"), ("jump", "_", "_", "(12)")))
false_output = emit_quads(false_value, rows, counter)
rows.append((":=", false_output, "_", "k"))
assert rows == [
    (":=", 100, "_", "k"), ("+", "i", "j", "T1"), (">", "k", "T1", "T2"),
    ("jumpf", "T2", "_", "(8)"), ("-", "k", 1, "T3"), (":=", "T3", "_", "k"),
    ("jump", "_", "_", "(12)"), ("*", "i", 2, "T4"), ("*", "j", 2, "T5"),
    ("-", "T4", "T5", "T6"), (":=", "T6", "_", "k"),
]
tripled = triples(rows)
assert tripled == [
    (":=", 100, "k"), ("+", "i", "j"), (">", "k", "(2)"), ("jumpf", "(3)", "(8)"),
    ("-", "k", 1), (":=", "(5)", "k"), ("jump", "_", "(12)"), ("*", "i", 2),
    ("*", "j", 2), ("-", "(8)", "(9)"), (":=", "(10)", "k"),
]
for instructions in (rows, tripled):
    for i, j, value, tail in ((2, 3, 99, (5, 6, 7)), (40, 60, -40, (8, 9, 10, 11))):
        result, trace, end, _ = execute_ir(instructions, dict(i=i, j=j))
        assert result["k"] == value and end == 12 and trace == [1, 2, 3, 4, *tail]

# Q7: generate and execute both layouts, including access to row 1's sum.
assignment = []
result = emit_quads(expression("a*(b+c)"), assignment, iter((1, 2)))
assignment.append((":=", result, "_", "x"))
assert assignment == [("+", "b", "c", "T1"), ("*", "a", "T1", "T2"), (":=", "T2", "_", "x")]
assignment_triples = triples(assignment)
assert assignment_triples == [("+", "b", "c"), ("*", "a", "(1)"), (":=", "(2)", "x")]
for instructions in (assignment, assignment_triples):
    result, trace, end, values = execute_ir(instructions, dict(a=2, b=3, c=4))
    assert result["x"] == 14 and trace == [1, 2, 3] and end == 4
    assert values == [7, 14]

print("Chapter 8.3: ASTs, postfix words, all tuples and both jump paths passed.")
