"""Verify chapter 12 accumulator code, addressing costs, and local rewrites."""

from fractions import Fraction
from operator import add, mul, neg, sub


INSTRUCTIONS = {"+": "ADD", "*": "MULT", "-": "SUB", "/": "DIV", "neg": "CHS", "abs": "ABS"}
EXPRESSION = [
    ("*", "A", "B", "T1"), ("+", "T1", "C", "T2"), ("*", "C", "D", "T3"),
    ("-", "T2", "T3", "T4"), ("*", "A", "T4", "T5"),
]


def generate(quads, current=None):
    """Generate p.60–63 code, preserving the course's conservative stores."""
    code = []
    for operation, lhs, rhs, result in quads:
        if operation in {"+", "*"} and current == rhs:
            lhs, rhs = rhs, lhs
        elif current != lhs:
            if current is not None:
                code.append(("ST", current))
            code.append(("LD", lhs))
        code.append((INSTRUCTIONS[operation], rhs))
        current = result
    return code, current


def execute(code, memory, initial_acc=None):
    memory = memory.copy()
    acc = initial_acc
    values = []
    binary = {"ADD": add, "MULT": mul, "SUB": sub, "DIV": Fraction}
    unary = {"CHS": neg, "ABS": abs}
    for operation, address in code:
        if operation == "LD":
            acc = memory[address]
        elif operation == "ST":
            memory[address] = acc
        elif operation in unary:
            acc = unary[operation](acc)
        else:
            rhs = int(address[1:]) if address.startswith("#") else memory[address]
            acc = binary[operation](acc, rhs)
        values.append(acc)
    return values, memory


def access_cost(operands):
    visits = []
    for operand in operands:
        memory_location = operand.removeprefix("*")
        visits.append(int(memory_location == "M") + int(operand.startswith("*")))
    return sum(visits), sum(count + 1 for count in visits)


def resolve_jump(target, jump_only):
    while target in jump_only:
        target = jump_only[target]
    return target


def check_target_operands():
    # Chapter 1's floating point instructions, using source, destination.
    r2 = 0.25
    r2 *= 60.0
    r1 = 10.0
    assert (r1, r2) == (10.0, 15.0)
    r1 += r2
    assert r1 == 25.0
    assert (10.0 + 0.25) * 60.0 == 615.0
    assert [start + 24 for start in [3000, 5000]] == [3024, 5024]
    initial = {"A": 9, "B": 4}
    steps = [("LD", "A"), ("SUB", "B"), ("ST", "X")]
    assert execute(steps, initial) == ([9, 5, 5], initial | {"X": 5})
    assert execute([("LD", "B"), ("SUB", "A")], initial)[0] == [4, -5]
    assert execute([("ADD", "T1")], {"T1": 2}, 7)[0] == [9]


def check_faulty_programs():
    # Same stale memory as the interactive exercise: the missing T3 store
    # is masked by the D=1 input, but observable for D=2.
    original, _ = generate(EXPRESSION)
    variants = [
        (original, [12, 4]),
        (original[:3] + original[4:], [-6, -14]),
        (original[:6] + original[7:], [12, 12]),
        (original[:6] + [("SUB", "T2")] + original[9:], [-12, -4]),
        (original[:9] + [("LD", "A"), ("MULT", "T4")], [6, 6]),
    ]
    for instructions, expected in variants:
        values = []
        for factor in [1, 2]:
            inputs = {"A": 2, "B": 3, "C": 4, "D": factor, "T2": 1, "T3": 4, "T4": 3}
            trace, memory = execute(instructions, inputs)
            assert memory["T4"] == 3
            if instructions == original:
                assert trace[4:7] == [4, 4 * factor, 4 * factor]
                assert trace[-1] == 2 * ((2 * 3 + 4) - 4 * factor)
            values.append(trace[-1])
        assert values == expected


def check_descriptors():
    # Fig. 8.16 uses destination, input, input; ST writes the first operand.
    memory = {"a": 9, "b": 4, "c": 7, "d": 6}
    registers = {"R1": None, "R2": None, "R3": None}
    trace = []
    for instruction in [
        "LD R1 a", "LD R2 b", "SUB R2 R1 R2", "LD R3 c", "SUB R1 R1 R3",
        "ADD R3 R2 R1", "LD R2 d", "ADD R1 R3 R1", "ST a R2", "ST d R1",
    ]:
        op, target, source, *rest = instruction.split()
        if op == "LD":
            registers[target] = memory[source]
        elif op == "ST":
            memory[target] = registers[source]
        else:
            operation = {"ADD": add, "SUB": sub}[op]
            registers[target] = operation(registers[source], registers[rest[0]])
        trace.append(tuple(registers.values()))
    assert trace == [
        (9, None, None), (9, 4, None), (9, 5, None), (9, 5, 7), (2, 5, 7),
        (2, 5, 7), (2, 6, 7), (9, 6, 7), (9, 6, 7), (9, 6, 7),
    ]
    assert memory == {"a": 6, "b": 4, "c": 7, "d": 9}


def check_accumulator():
    memory = {"initial": 10, "rate": 0.25, "T2": 8, "K1": 60}
    for middle, count, expected in (
        ([("ST", "T2"), ("LD", "initial"), ("ADD", "T2")], 6, 15),
        ([("ADD", "initial")], 4, 8),
        ([("ST", "T2"), ("ADD", "initial")], 5, 15),
    ):
        code = [("LD", "rate"), ("MULT", "K1"), *middle, ("ST", "position")]
        values, result = execute(code, memory)
        assert len(code) == count and values[1] == 15
        assert (result["position"], result["T2"]) == (25, expected)
    # Example 12.1 and Q5.
    code, final = generate(EXPRESSION)
    assert final == "T5"
    assert code == [
        ("LD", "A"), ("MULT", "B"), ("ADD", "C"), ("ST", "T2"), ("LD", "C"),
        ("MULT", "D"), ("ST", "T3"), ("LD", "T2"), ("SUB", "T3"), ("MULT", "A"),
    ]
    values, memory = execute(code, {"A": 2, "B": 3, "C": 4, "D": 1})
    assert values == [2, 6, 10, 10, 4, 4, 4, 10, 6, 12]
    assert memory["T2"] == 10 and memory["T3"] == 4 and "T5" not in memory

    # The successor overwrites ACC. Reading the live result requires a fresh memory copy.
    initial = {"A": 2, "B": 3, "C": 4, "D": 1, "T5": -1}
    reads_live = [("LD", "C"), ("LD", "T5")]
    assert execute(code + reads_live, initial)[0][-2:] == [4, -1]
    with_store, updated_memory = execute(code + [("ST", "T5")] + reads_live, initial)
    assert with_store[-3:] == [12, 4, 12] and updated_memory["T5"] == 12
    dead_result, untouched_memory = execute(code + [("LD", "C")], initial)
    assert dead_result[-1] == 4 and untouched_memory["T5"] == -1

    values, _ = execute(code, {"A": 3, "B": 2, "C": 1, "D": 4})
    assert [values[i] for i in [1, 2, 5, 8, 9]] == [6, 7, 4, 3, 9]
    # Example 12.2.
    code, final = generate([
        ("/", "A", "B", "T1"), ("neg", "T1", None, "T2"),
        ("-", "C", "T2", "T3"), ("abs", "T3", None, "T4"),
    ])
    assert final == "T4"
    assert code == [
        ("LD", "A"), ("DIV", "B"), ("CHS", None), ("ST", "T2"), ("LD", "C"),
        ("SUB", "T2"), ("ABS", None),
    ]
    values, memory = execute(code, {"A": 8, "B": 2, "C": 3})
    assert values == [8, 4, -4, -4, 3, 7, 7]
    assert memory["T2"] == -4
    # Q3 and Q4.
    code, final = generate([("+", "A", "B", "T")], "B")
    assert final == "T" and code == [("ADD", "A")]
    assert execute(code, {"A": 5}, 4)[0] == [9]
    code, final = generate([("-", "A", "B", "T")], "B")
    assert final == "T" and code == [("ST", "B"), ("LD", "A"), ("SUB", "B")]
    assert execute(code, {"A": 5}, 4) == ([4, 5, 1], {"A": 5, "B": 4})
    # When both operands are the same newly computed value, the memory
    # operand needs a fresh copy even though the first operand is already in ACC.
    values, memory = execute([("ST", "T1"), ("ADD", "T1")], {"T1": 2}, 7)
    assert values == [7, 14] and memory["T1"] == 7


def check_costs_and_peepholes():
    data = {240: 7, 300: 9}
    pointers = [240, 240, 300]
    assert [data[p] for p in pointers] == [7, 7, 9]
    assert [data[pointers[0]]] * 3 == [7, 7, 7]
    assert access_cost(["M", "*Ri", "*Ri", "M", "*Ri"])[1] == 10
    for n, costs in enumerate([(3, 4), (6, 6), (9, 8)], 1):
        assert (access_cost(["*M"] * n)[1], access_cost(["M"] + ["*Ri"] * n)[1]) == costs
    # Example 12.3 and Q6.
    assert access_cost(["Ri"]) == (0, 1)
    assert access_cost(["M"]) == access_cost(["*Ri"]) == (1, 2)
    assert access_cost(["*M"]) == (2, 3)
    assert access_cost(["Ri", "*Ri", "*M"]) == (3, 6)
    assert access_cost(["*M"])[1] - access_cost(["*Ri"])[1] == 1
    memory = {120: 240, 240: 7}
    ri, m = 240, 120
    assert (ri, memory[m], memory[ri], memory[memory[m]]) == (240, 240, 7, 7)
    assert [(access_cost(["*M"] * n)[1], access_cost(["M"] + ["*Ri"] * n)[1])
            for n in range(4)] == [(0, 2), (3, 4), (6, 6), (9, 8)]
    # Example 12.4, Q8 and Q9 in a model without flags or volatile operations.
    old, old_memory = execute([("ST", "A"), ("LD", "A")], {"A": 3}, 9)
    new, new_memory = execute([("ST", "A")], {"A": 3}, 9)
    assert old[-1] == new[-1] == 9
    assert old_memory == new_memory == {"A": 9}
    # Jumping directly to LD bypasses ST: the incoming R0 is not the value of A.
    assert execute([("LD", "A")], {"A": 3}, 9) == ([3], {"A": 3})
    # Keeping R+0 can affect a branch even though R is unchanged.
    initial_zero_flag = False
    r = execute([("ADD", "#0")], {}, 0)[0][-1]
    assert r == 0 and (r == 0) != initial_zero_flag
    assert resolve_jump("L1", {"L1": "L2"}) == "L2"
    values, memory = execute([("ADD", "#0"), ("MULT", "#1")], {}, 9)
    assert values == [9, 9] and not memory


if __name__ == "__main__":
    check_target_operands()
    check_faulty_programs()
    check_descriptors()
    check_accumulator()
    check_costs_and_peepholes()
    print("CMP-10 ch12: accumulator traces, memory costs, and local rewrites passed")
