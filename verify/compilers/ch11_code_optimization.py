"""Recompute chapter 11 block boundaries, DAGs, and optimization traces."""

from math import gcd
from operator import add, mul, sub


def partition(first, last, tests, jumps, stops):
    """Use the course's leaders and stop at a transfer or a halt."""
    leaders = sorted({first, *tests.values(), *jumps.values(), *(i + 1 for i in tests)})
    ends = tests.keys() | jumps.keys() | set(stops)
    blocks = {}
    for start, next_start in zip(leaders, [*leaders[1:], last + 1]):
        end = next((i for i in range(start, next_start) if i in ends), next_start - 1)
        blocks[start] = (start, end)
    successors = {}
    for start, end in blocks.values():
        if end in tests:
            successors[start] = {end + 1, tests[end]}
        elif end in jumps:
            successors[start] = {jumps[end]}
        elif end in stops or end == last:
            successors[start] = set()
        else:
            successors[start] = {end + 1}
    covered = {i for start, end in blocks.values() for i in range(start, end + 1)}
    return list(blocks.values()), successors, set(range(first, last + 1)) - covered


def gcd_trace(x, y):
    trace = []
    while y:
        remainder = x % y
        trace.append((x, y, remainder))
        x, y = y, remainder
    return x, trace


def check_control_flow():
    block = [("t", "+", "a", "b"), ("u", "*", "t", 2)]
    memory = dict(a=2, b=3, t=7)
    assert run(block, memory) == [5, 10] and run(block[1:], memory) == [14]
    # Examples 11.1–2, 11.5–6, and Q1–2.
    assert partition(1, 9, {4: 8}, {7: 3}, {9}) == (
        [(1, 2), (3, 4), (5, 7), (8, 9)], {1: {3}, 3: {5, 8}, 5: {3}, 8: set()}, set(),
    )
    result, trace = gcd_trace(48, 18)
    assert result == gcd(48, 18) == 6
    assert trace == [(48, 18, 12), (18, 12, 6), (12, 6, 0)]
    assert gcd_trace(24, 6) == (6, [(24, 6, 0)])
    # p.35: one real path suffices to disprove the unreachability of (12).
    i, j, k = 50, 49, 100
    t1 = i + j
    tests, path = [], [1, 2, 3]
    while True:
        path.extend([4, 5])
        tests.append(k > t1)
        if not tests[-1]:
            break
        k -= 1
        path.extend([6, 7])
    t3, t4 = i * 2, j * 2
    k, j, i = t3 - t4, 0, 0
    path.extend(range(9, 15))
    assert (t1, tests, t3, t4, k, j, i) == (99, [True, False], 100, 98, 2, 0, 0)
    assert path == [1, 2, 3, 4, 5, 6, 7, 4, 5, 9, 10, 11, 12, 13, 14]
    assert partition(1, 14, {5: 9}, {7: 4, 8: 12}, {14}) == (
        [(1, 3), (4, 5), (6, 7), (9, 11), (12, 14)],
        {1: {4}, 4: {6, 9}, 6: {4}, 9: {12}, 12: set()}, {8},
    )
    assert partition(100, 111, {101: 111}, {110: 101}, set()) == (
        [(100, 100), (101, 101), (102, 110), (111, 111)],
        {100: {101}, 101: {102, 111}, 102: {101}, 111: set()}, set(),
    )
    assert partition(1, 9, {6: 9}, {8: 3}, {9}) == (
        [(1, 2), (3, 6), (7, 8), (9, 9)], {1: {3}, 3: {7, 9}, 7: {3}, 9: set()}, set(),
    )
    assert partition(1, 6, {2: 5}, {4: 6}, {6}) == (
        [(1, 2), (3, 4), (5, 5), (6, 6)], {1: {3, 5}, 3: {6}, 5: {6}, 6: set()}, set(),
    )


ARITHMETIC = {"+": add, "-": sub, "*": mul}
DAG_STATEMENTS = [
    ("t1", "*", 3, "A"), ("t2", "*", 2, "C"), ("t3", "+", "t1", "t2"),
    ("t4", "+", "t3", 5), ("t5", "*", 2, "C"), ("t6", "*", 3, "A"),
    ("t7", "+", "t6", "t5"), ("t8", "-", "t7", 1), ("t9", "-", "t4", "t8"),
]
OPTIMIZED_DAG = DAG_STATEMENTS[:4] + [("t8", "-", "t3", 1), DAG_STATEMENTS[-1]]


def run(code, memory):
    values = memory.copy()
    trace = []
    for target, operation, left, right in code:
        left_value = values[left] if isinstance(left, str) else left
        right_value = values[right] if isinstance(right, str) else right
        value = left_value if operation == ":=" else ARITHMETIC[operation](left_value, right_value)
        values[target] = value
        trace.append(value)
    return trace


def dag(code):
    """Node labels by first appearance, with current variable versions."""
    nodes = {}
    labels = {}
    trace = []
    for lhs, operation, left, right in code:
        arguments = [left] if operation == ":=" else [left, right]
        inputs = []
        for argument in arguments:
            if argument in labels:
                inputs.append(labels[argument])
            else:
                inputs.append(nodes.setdefault(("leaf", argument), len(nodes)))
        node = inputs[0] if operation == ":=" else nodes.setdefault(
            (operation, *inputs), len(nodes)
        )
        labels[lhs] = node
        trace.append(node)
    return nodes, trace


def original_swap(array, i, j):
    result = array.copy()
    t6 = 4 * i
    x = result[t6]
    t7 = 4 * i
    t8 = 4 * j
    t9 = result[t8]
    result[t7] = t9
    t10 = 4 * j
    result[t10] = x
    return result, x


def optimized_swap(array, i, j):
    result = array.copy()
    t6 = 4 * i
    x = result[t6]
    t8 = 4 * j
    t9 = result[t8]
    result[t6] = t9
    result[t8] = x
    return result, x


def check_local_optimization():
    initial = {"a": 2, "b": 3}
    base = [("x", "+", "a", "b"), ("y", "*", "x", 2), ("x", ":=", 0, 0)]
    assert run(base + [("z", "+", "a", "b")], initial) == [5, 10, 0, 5]
    assert run(base + [("z", ":=", "x", 0)], initial)[-1] == 0
    assert run([("z", "+", "a", "b"), ("y", "*", "z", 2), base[2]], initial) == [5, 10, 0]
    u, v, s_old = 2, 3, 8
    s = u + v
    p, merged_p = s, u + v
    assert (s, p, s_old, merged_p) == (5, 5, 8, 5)
    assert p + 1 == merged_p + 1 == 6 and s != s_old

    # Example 11.3 includes the aliasing case i == j.
    array = {0: 5, 4: 7, 8: 9}
    assert original_swap(array, 1, 2) == optimized_swap(array, 1, 2) == (
        {0: 5, 4: 9, 8: 7}, 7,
    )
    assert original_swap(array, 1, 1) == optimized_swap(array, 1, 1) == (array, 7)
    wrong = array.copy()
    wrong[4] = wrong[8]
    wrong[8] = wrong[4]
    assert (wrong[4], wrong[8]) == (9, 9)
    # Dragon Book Fig. 9.3, B₂ to B₅. Vary the two scan lengths independently.
    for left in range(1, 5):
        for right in range(1, 5):
            a = [0] * (left - 1) + [9, 7] + [10] * (right - 1) + [8]
            i, j, pivot = -1, len(a) - 1, a[-1]
            while True:
                i += 1
                t2 = 4 * i
                if a[t2 // 4] >= pivot:
                    break
            while True:
                j -= 1
                t4 = 4 * j
                if a[t4 // 4] <= pivot:
                    break
            assert i < j and (t2, t4) == (4 * i, 4 * j)
            a[i], a[j] = a[j], a[i]
            assert t2 != 4 * (i + 1)

    # Same syntax, different b; the two a - d expressions still share a node.
    inputs = {"b": 2, "c": 7, "d": 4}
    first = [("a", "+", "b", "c"), ("b", "-", "a", "d"), ("c", "+", "b", "c")]
    code = first + [("d", "-", "a", "d")]
    assert dag(code)[1] == [2, 4, 5, 4]
    assert run(code, inputs) == run(first + [("d", ":=", "b", None)], inputs) == [9, 5, 12, 5]
    assert run([first[0], code[-1], ("c", "+", "d", "c")], inputs) == [9, 5, 12]
    # Example 11.4 and Q5.
    nodes, trace = dag(DAG_STATEMENTS)
    assert trace == [2, 5, 6, 8, 5, 2, 6, 10, 11]
    assert list(nodes) == [
        ("leaf", 3), ("leaf", "A"), ("*", 0, 1), ("leaf", 2), ("leaf", "C"),
        ("*", 3, 4), ("+", 2, 5), ("leaf", 5), ("+", 6, 7),
        ("leaf", 1), ("-", 6, 9), ("-", 8, 10),
    ]
    assert run(DAG_STATEMENTS, {"A": 2, "C": 4}) == [6, 8, 14, 19, 8, 6, 14, 13, 6]
    assert run(OPTIMIZED_DAG, {"A": 2, "C": 4}) == [6, 8, 14, 19, 13, 6]
    assert run(OPTIMIZED_DAG + [("t7", ":=", "t3", None)], {"A": 2, "C": 4})[-1] == 14
    # Q3 and Q4.
    redefined = [("t1", "+", "a", "b"), ("a", ":=", 2, None), ("t2", "+", "a", "b")]
    _, trace = dag(redefined)
    assert trace[0] != trace[2]
    assert run(redefined, {"a": 1, "b": 3}) == [4, 2, 5]
    assert run([("t", "*", 2, 3), ("x", "+", "t", 4)], {}) == [6, 10]

    # A store changes later reads only when it can reach their cell.
    for j, expected in [(0, (7, 9)), (1, (7, 7))]:
        b = [7, 8]
        i, c = 0, 9
        a = b[i]
        b[j] = c
        d = b[i]
        assert (a, d) == expected


def loop_original(i, j):
    k = 1
    trace = []
    while k <= 10:
        trace.append((10 * k, i + 10 * k, j + 10 * k))
        k += 1
    return k, trace


def loop_optimized(i, j):
    t1 = 10
    trace = []
    while t1 <= 100:
        trace.append((t1, i + t1, j + t1))
        t1 += 10
    return t1, trace


def assignment_original(j):
    a = 0
    i = 1
    terms = []
    while True:
        b = j + 1
        c = b + i
        a += c
        terms.append(c)
        if i >= 100:
            return a, terms
        i += 1


def assignment_optimized(j):
    a = 0
    b = j + 1
    c = b + 1
    limit = b + 100
    terms = []
    while True:
        a += c
        terms.append(c)
        if c >= limit:
            return a, terms
        c += 1


def array_clear_original(base, size, memory):
    memory = memory.copy()
    index, writes = 0, []
    while True:
        end = base + 4 * size
        address = base + 4 * index
        if address >= end:
            return writes, memory, index
        writes.append(address)
        memory[address] = 0
        index += 1


def array_clear_optimized(base, size, memory):
    memory = memory.copy()
    address, end, writes = base, base + 4 * size, []
    while address < end:
        writes.append(address)
        memory[address] = 0
        address += 4
    return writes, memory, (address - base) // 4


def check_loops():
    k, p = 5, 120
    steps = []
    while k >= 1:
        assert p == 100 + 4*k and p >= 104
        steps.append(p)
        k -= 2
        p -= 8
    assert steps == [120, 112, 104]
    assert (k, p) == (-1, 96) and (120 - 100) % 8 != 0
    # Example 11.5, Q6, Q8.
    k, old_trace = loop_original(2, 3)
    t1, new_trace = loop_optimized(2, 3)
    assert new_trace == old_trace == [
        (10, 12, 13), (20, 22, 23), (30, 32, 33), (40, 42, 43), (50, 52, 53),
        (60, 62, 63), (70, 72, 73), (80, 82, 83), (90, 92, 93), (100, 102, 103),
    ]
    assert (k, t1) == (11, 110)
    repetitions = len(old_trace)
    assert [(repetitions * m + init, repetitions * a)
            for m, init, a in [(2, 0, 1), (1, 0, 1), (0, 1, 2), (0, 1, 1)]] == [
        (20, 10), (10, 10), (1, 20), (1, 10)]
    assert [10 * k for k in range(1, 12, 2)] == list(range(10, 111, 20)) == [
        10, 30, 50, 70, 90, 110]
    t = 10
    for _ in range(20):
        t = 10 * 1  # Bug: the back edge runs the initialization again.
        assert t <= 100
        t += 10
    # The unguarded preheader traps on a zero-trip loop. A guard preserves behavior.
    for count, y in [(0, 0), (0, 5), (1, 5), (5, 2)]:
        expected = sum(10 // y for _ in range(count))
        quotient = 10 // y if count > 0 else None
        assert expected == sum(quotient for _ in range(count))
        if y == 0:
            try:
                10 // y
            except ZeroDivisionError:
                assert count == 0
            else:
                raise AssertionError("Expected premature division to trap")
    # Example 11.6 and Q9, plus a negative invariant.
    for j, expected in [(2, 5350), (0, 5150), (-20, 3150)]:
        old_result, old_terms = assignment_original(j)
        new_result, new_terms = assignment_optimized(j)
        assert old_terms == new_terms == list(range(j + 2, j + 102))
        assert old_result == new_result == expected == 100 * (j + 1) + 5050
    # Example 11.7: compare written addresses, outside memory, and a live index at exit.
    initial = {1000: 5, 1004: 7, 1008: 9, 1012: 11}
    for size, addresses in [(0, []), (1, [1000]), (3, [1000, 1004, 1008])]:
        result = array_clear_original(1000, size, initial)
        assert result == array_clear_optimized(1000, size, initial)
        assert result == (addresses, initial | dict.fromkeys(addresses, 0), size)
        assert 1000 + 4 * size not in addresses


if __name__ == "__main__":
    check_control_flow()
    check_local_optimization()
    check_loops()
    print("CMP-10 ch11: blocks, DAG, and optimization traces passed")
