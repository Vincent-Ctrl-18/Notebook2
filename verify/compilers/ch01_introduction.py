"""Verify the worked traces and self-tests for chapter 1."""

import re
from itertools import product
from operator import add, mul
from typing import NamedTuple


def interpret(program):
    """Run the chapter's toy assignments, additions, and write statements."""
    memory = {}
    trace = []
    outputs = []
    for statement in filter(None, map(str.strip, program.split(";"))):
        if statement.startswith("write "):
            outputs.append(memory[statement.split()[1]])
        else:
            name, expression = map(str.strip, statement.split(":="))
            operands = (part.strip() for part in expression.split("+"))
            memory[name] = sum(
                int(part) if part.isdigit() else memory[part] for part in operands
            )
        trace.append(memory.copy())
    return trace, outputs


def accumulator_trace(program):
    memory = {}
    accumulator = None
    trace = []
    for instruction in program:
        operation, operand = instruction.split()
        if operation == "Int":
            accumulator = int(operand)
        elif operation == "St":
            memory[operand] = accumulator
        elif operation == "Ld":
            accumulator = memory[operand]
        elif operation == "add":
            accumulator += int(operand)
        else:
            raise ValueError(operation)
        trace.append((accumulator, memory.copy()))
    return trace


def scan(source):
    """Number symbol entries by first appearance as on p.19."""
    words = re.findall(r"[a-z][a-z0-9]*|[0-9]+|:=|[+*]", source)
    assert "".join(words) == re.sub(r"\s", "", source)
    symbols = {}
    tokens = []
    for word in words:
        if word in (":=", "+", "*"):
            tokens.append((word,))
        else:
            index = symbols.setdefault(word, len(symbols) + 1)
            tokens.append(("number" if word.isdigit() else "id", index))
    return tokens, tuple(symbols.items())


UNOPTIMIZED = [
    ("inttoreal", 60, None, "t1"),
    ("*", "id3", "t1", "t2"),
    ("+", "id2", "t2", "t3"),
    (":=", "t3", None, "id1"),
]
OPTIMIZED = [("*", "id3", 60.0, "t1"), ("+", "id2", "t1", "id1")]
INSTRUCTIONS = [
    ("movf", "id3", "R2"),
    ("mulf", "#60.0", "R2"),
    ("movf", "id2", "R1"),
    ("addf", "R2", "R1"),
    ("movf", "R1", "id1"),
]


def quadruple_trace(code, variables):
    state = variables.copy()
    binary_operations = {"*": mul, "+": add}
    trace = []
    for operation, left, right, destination in code:
        first_value = state[left] if isinstance(left, str) else left
        if operation == "inttoreal":
            result = float(first_value)
        elif operation == ":=":
            result = first_value
        else:
            second_value = state[right] if isinstance(right, str) else right
            result = binary_operations[operation](first_value, second_value)
        state[destination] = result
        trace.append((destination, result))
    return trace


def register_trace(variables):
    state = variables.copy()
    trace = []
    for operation, source, destination in INSTRUCTIONS:
        value = float(source[1:]) if source.startswith("#") else state[source]
        if operation == "mulf":
            value *= state[destination]
        elif operation == "addf":
            value += state[destination]
        else:
            assert operation == "movf"
        state[destination] = value
        trace.append(tuple(state.get(name) for name in ("R1", "R2", "id1")))
    return trace


def components_and_configurations(frontends, backends):
    return len(frontends) + len(backends), len(list(product(frontends, backends)))


class Diagram(NamedTuple):
    source: str
    target: str
    implementation: str

    def chain(self, other):
        if self.target != other.source or self.implementation != other.implementation:
            raise ValueError("incompatible translator pipeline")
        return Diagram(self.source, other.target, self.implementation)

    def compile_source(self, code):
        if self.source != code.implementation:
            raise ValueError("tool cannot read the language of this implementation")
        return Diagram(code.source, code.target, self.target)


def check_interpretation():
    # Same program on two inputs, followed by a source change and recompilation.
    assert [interpret(f"b := {b}; a := b + {addend}; write a;")[1][0]
            for b, addend in ((75, 2), (80, 2), (80, 3))] == [77, 82, 83]
    # Example 1.1 and Q2, including every visible state change.
    assert interpret("b := 2; a := b + 2; write a;") == (
        [{"b": 2}, {"b": 2, "a": 4}, {"b": 2, "a": 4}],
        [4],
    )
    assert accumulator_trace(("Int 2", "St b", "Ld b", "add 2", "St a")) == [
        (2, {}), (2, {"b": 2}), (2, {"b": 2}), (4, {"b": 2}), (4, {"b": 2, "a": 4}),
    ]
    assert interpret("b := 5; a := b + 2; b := 1; write a;") == (
        [{"b": 5}, {"b": 5, "a": 7}, {"b": 1, "a": 7}, {"b": 1, "a": 7}],
        [7],
    )


def check_tokens():
    assert scan("position := initial + rate * 60")[0][:3] == [
        ("id", 1), (":=",), ("id", 2),
    ]
    changed, symbols = scan("position := position + rate * 60")
    assert len("position") == 8 and len(changed) == 7
    assert changed[0] == changed[2] == ("id", 1)
    assert symbols == (("position", 1), ("rate", 2), ("60", 3))
    tokens, entries = scan("position := initial + rate * 60")
    tokens[4] = ("id", 2)
    by_index = {i: word for word, i in entries}
    assert " ".join(by_index[t[1]] if len(t) == 2 else t[0] for t in tokens) == (
        "position := initial + initial * 60"
    )
    # Example 1.2, Q4, Q5 and the identifier example in the text.
    assert scan("position := initial + rate * 60") == (
        [("id", 1), (":=",), ("id", 2), ("+",), ("id", 3), ("*",), ("number", 4)],
        (("position", 1), ("initial", 2), ("rate", 3), ("60", 4)),
    )
    assert scan("rate := rate * 60") == (
        [("id", 1), (":=",), ("id", 1), ("*",), ("number", 2)],
        (("rate", 1), ("60", 2)),
    )
    assert [
        word for word in ("a", "a1b", "1ab", "a_b", "7ab")
        if re.fullmatch(r"[a-z][a-z0-9]*", word)
    ] == ["a", "a1b"]


def check_codegen():
    initial, rate, seconds = 10, 0.25, 60
    assert (rate * seconds, initial + rate * seconds) == (15, 25)
    assert (initial + rate, (initial + rate) * seconds) == (10.25, 615)
    for rate, expected in [(0.25, 25.0), (0.5, 40.0)]:
        values = {"id2": 10.0, "id3": rate}
        assert quadruple_trace(UNOPTIMIZED, values)[:2] == [
            ("t1", 60.0), ("t2", expected - 10.0),
        ]
        assert quadruple_trace(OPTIMIZED, values)[-1] == ("id1", expected)
        assert register_trace(values)[-1][2] == expected
    assert expected - 25.0 == 15.0
    # Examples 1.3 and 1.4.
    values = {"id2": 10.0, "id3": 0.25}
    assert quadruple_trace(UNOPTIMIZED, values) == [
        ("t1", 60.0), ("t2", 15.0), ("t3", 25.0), ("id1", 25.0),
    ]
    assert quadruple_trace(OPTIMIZED, values) == [("t1", 15.0), ("id1", 25.0)]
    assert register_trace(values) == [
        (None, 0.25, None), (None, 15.0, None), (10.0, 15.0, None),
        (25.0, 15.0, None), (25.0, 15.0, 25.0),
    ]
    # Q7.
    values = {"id2": 1.5, "id3": 0.5}
    assert quadruple_trace(UNOPTIMIZED, values) == [
        ("t1", 60.0), ("t2", 30.0), ("t3", 31.5), ("id1", 31.5),
    ]
    assert quadruple_trace(OPTIMIZED, values) == [("t1", 30.0), ("id1", 31.5)]
    assert register_trace(values) == [
        (None, 0.5, None), (None, 30.0, None), (1.5, 30.0, None),
        (31.5, 30.0, None), (31.5, 30.0, 31.5),
    ]


def check_compiler_construction():
    for direction, count in [(None, 4), (("X", "Y"), 4), (("Y", "X"), 6)]:
        assert sum(ir == target or (ir, target) == direction
                   for ir in ("X", "X", "Y") for target in ("X", "X")) == count
    # Example 1.5 and Q10.
    assert components_and_configurations(
        ("Fortran", "Scheme", "Java", "Smalltalk"), ("SPARC", "i86", "Power PC"),
    ) == (7, 12)
    assert components_and_configurations(range(3), range(5)) == (8, 15)
    # p.47 composition and Q11.
    assert Diagram("A", "B", "H").chain(Diagram("B", "C", "H")) == Diagram("A", "C", "H")
    assert Diagram("P", "Q", "H").chain(Diagram("Q", "R", "H")) == Diagram("P", "R", "H")
    try:
        Diagram("P", "Q", "H").chain(Diagram("X", "R", "H"))
    except ValueError:
        pass
    else:
        raise AssertionError("Q cannot feed a tool that expects X")
    # Example 1.6, Q12, and the p.50 self-expansion illustration.
    pascal = Diagram("Pascal", "A", "A")
    assert pascal.compile_source(Diagram("Pascal", "A", "Pascal")) == pascal
    l0 = Diagram("L0", "H", "H")
    l1 = l0.compile_source(Diagram("L1", "H", "L0"))
    assert l1 == Diagram("L1", "H", "H")
    l2 = l1.compile_source(Diagram("L2", "H", "L1"))
    assert l2 == Diagram("L2", "H", "H")
    assert Diagram("Ln-1", "H", "H").compile_source(
        Diagram("Ln", "H", "Ln-1"),
    ) == Diagram("Ln", "H", "H")
    # Example 1.7 and Q13.
    compiler_source = Diagram("L", "B", "L")
    original = Diagram("L", "A", "A")
    cross = original.compile_source(compiler_source)
    assert cross == Diagram("L", "B", "A")
    assert cross.compile_source(compiler_source) == Diagram("L", "B", "B")


if __name__ == "__main__":
    check_interpretation()
    check_tokens()
    check_codegen()
    check_compiler_construction()
    print("CMP-01: interpretation, tokens, code generation, and T-diagrams passed")
