"""Independently recompute the examples and exercises for runtime storage."""

from dataclasses import dataclass
from itertools import product
from math import prod
import re


def offset_address(base, offset):
    return base + offset


def horner_position(indices, lengths):
    value = 0
    for index, length in zip(indices, lengths, strict=True):
        value = value * length + index
    return value


def array_details(bounds, indices, base, width):
    lengths = tuple(high - low + 1 for low, high in bounds)
    assert all(low <= index <= high for index, (low, high) in zip(indices, bounds, strict=True))
    terms = tuple(
        (index - low) * prod(lengths[axis + 1:])
        for axis, (index, (low, _)) in enumerate(zip(indices, bounds, strict=True))
    )
    constant = base - width * horner_position([low for low, _ in bounds], lengths)
    variable = width * horner_position(indices, lengths)
    explicit_addresses = {
        item: base + slot * width
        for slot, item in enumerate(product(*(range(low, high + 1) for low, high in bounds)))
    }
    assert base + width * sum(terms) == constant + variable == explicit_addresses[indices]
    return lengths, terms, constant, variable, explicit_addresses[indices]


def aligned_layout(first, sizes):
    location = first
    result = []
    for size, boundary in sizes:
        padding = -location % boundary
        address = location + padding
        result.append((location, address, padding, address + size))
        location = address + size
    return result


@dataclass
class Cell:
    value: int


def pass_a(initial, x_change, a_change, mode):
    actual = Cell(initial)
    formal = actual if mode == "reference" else Cell(actual.value)
    formal.value += x_change
    after_formal = (formal.value, actual.value)
    actual.value += a_change
    output = (formal.value, actual.value)
    if mode == "result":
        actual.value = formal.value
    return after_formal, output, actual.value


def pass_array(initial, replacements, *, by_name):
    caller_index = Cell(initial)
    array = {4: Cell(11), 6: Cell(13)}
    original_address = array[initial * 2]
    writes = []
    for index, value_expression in replacements:
        caller_index.value = index
        address = array[caller_index.value * 2] if by_name else original_address
        address.value = value_expression(caller_index.value)
        writes.append((caller_index.value, array[4].value, array[6].value))
    return writes


def live_interval(name, code):
    mentions = [
        index for index, line in enumerate(code, 1)
        if re.search(rf"\b{re.escape(name)}\b", line)
    ]
    return mentions[0], mentions[-1]


def disjoint(first, second):
    return first[1] < second[0] or second[1] < first[0]


PARENT = {"main": None, "p": "main", "q": "p", "t": "main"}
DECLARATIONS = {
    "main": {"a", "b", "c", "d", "e"},
    "p": {"x", "f"},
    "q": {"y", "g", "n"},
    "t": {"j"},
}


def declaration_owner(frame_name, variable):
    while frame_name is not None:
        if variable in DECLARATIONS[frame_name]:
            return frame_name
        frame_name = PARENT[frame_name]
    return None


@dataclass
class Frame:
    name: str
    base: int
    dynamic: "Frame | None"
    static: "Frame | None"
    display: tuple
    saved_display_address: int | None
    return_address: int | None


class Runtime:
    def __init__(self):
        self.stack = []
        self.global_display_address = None

    def enter(self, name, base, return_address=None):
        caller = self.stack[-1] if self.stack else None
        outer = caller
        parent_name = PARENT[name]
        while outer is not None and outer.name != parent_name:
            outer = outer.static
        assert (outer.name if outer else None) == parent_name
        display = (base,) + (outer.display if outer else ())
        entry = Frame(name, base, caller, outer, display, self.global_display_address, return_address)
        self.stack.append(entry)
        self.global_display_address = base + 56
        return entry

    def leave(self):
        current = self.stack.pop()
        assert current.dynamic is (self.stack[-1] if self.stack else None)
        self.global_display_address = current.saved_display_address
        assert self.global_display_address == (self.stack[-1].base + 56 if self.stack else None)
        return current.dynamic, current.return_address


def lexical_lookup(current, name, offset):
    owner = declaration_owner(current.name, name)
    frame = current
    path = []
    while frame.name != owner:
        path.append(frame.base)
        frame = frame.static
    path.append(frame.base)
    assert current.display[len(path) - 1] == frame.base
    return path, frame.base + offset


# Examples 9.1, 9.8–9.9 and questions 6, 10–12.
runtime = Runtime()
priority_calls = [("main", 1000), ("t", 1100), ("p", 1200), ("q", 1300), ("p", 1400), ("q", 1500)]
frames = []
for sequence_number, (name, base) in enumerate(priority_calls, 1):
    frames.append(runtime.enter(name, base, 4000 + sequence_number))
    assert [frame.name for frame in runtime.stack] == [name for name, _ in priority_calls[:sequence_number]]
assert frames[2].base + 16 != frames[4].base + 16
assert [
    (frame.base, frame.dynamic.base if frame.dynamic else None, frame.static.base if frame.static else None)
    for frame in frames
] == [
    (1000, None, None), (1100, 1000, 1000), (1200, 1100, 1000),
    (1300, 1200, 1200), (1400, 1300, 1000), (1500, 1400, 1400),
]
assert [frame.display for frame in frames] == [
    (1000,), (1100, 1000), (1200, 1000), (1300, 1200, 1000), (1400, 1000), (1500, 1400, 1000),
]
assert lexical_lookup(frames[3], "f", 16) == ([1300, 1200], 1216)
assert lexical_lookup(frames[3], "e", 24) == ([1300, 1200, 1000], 1024)
assert lexical_lookup(frames[5], "f", 16) == ([1500, 1400], 1416)
assert lexical_lookup(frames[5], "e", 24) == ([1500, 1400, 1000], 1024)
assert frames[5].dynamic is frames[5].static
assert frames[5].dynamic.dynamic.base + 24 == 1324
assert frames[5].static.static.base + 24 == frames[5].display[2] + 24 == 1024
display_after_returns = []
for expected in range(6, 1, -1):
    recovered, address = runtime.leave()
    assert address == 4000 + expected
    display_after_returns.append(recovered.display)
assert display_after_returns == [(1400, 1000), (1300, 1200, 1000), (1200, 1000), (1100, 1000), (1000,)]
assert [declaration_owner("q", variable) for variable in ("f", "e", "n", "j")] == ["p", "main", "q", None]

runtime = Runtime()
runtime.enter("main", 1220)
p = runtime.enter("p", 1250, 5040)
assert p.dynamic.base == 1220
assert p.static.base == 1220 and p.base == 1250
restored_frame, instruction = runtime.leave()
assert (restored_frame.base, instruction) == (1220, 5040)

runtime = Runtime()
runtime.enter("main", 100)
runtime.enter("p", 200)
q = runtime.enter("q", 300)
p2 = runtime.enter("p", 400)
assert (p2.dynamic.base, p2.static.base) == (300, 100)
assert lexical_lookup(q, "f", 8) == ([300, 200], 208)
assert q.display == (300, 200, 100) and p2.display == (400, 100)
assert runtime.leave()[0].display == (300, 200, 100)

# The four-frame comparison uses the same activations for both display layouts.
runtime = Runtime()
runtime.enter("main", 1000)
p1 = runtime.enter("p", 1100)
q1 = runtime.enter("q", 1200)
caller_display_address = runtime.global_display_address
shared_display = list(reversed(q1.display))
assert shared_display == [1000, 1100, 1200]
q2 = runtime.enter("q", 1300)
assert q2.dynamic is q1 and q2.static is p1
old_level_two = shared_display[2]
shared_display[2] = q2.base
assert shared_display == list(reversed(q2.display)) == [1000, 1100, 1300]
assert lexical_lookup(q2, "e", 24) == ([1300, 1100, 1000], 1024)
assert shared_display[0] + 24 == q2.display[2] + 24 == 1024
assert q2.saved_display_address == caller_display_address
assert runtime.leave()[0] is q1
shared_display[2] = old_level_two
assert shared_display == list(reversed(q1.display)) == [1000, 1100, 1200]
assert runtime.global_display_address == caller_display_address

# Data area addresses, examples 9.2–9.4 and questions 2–5.
for index, final in [(3, 1000), (4, 1004), (6, 1012)]:
    details = array_details(((3, 6),), (index,), 1000, 4)
    assert details[2:] == (988, index * 4, final)
rows = [(r, c) for r in (1, 2) for c in (1, 2, 3)]
columns = [(r, c) for c in (1, 2, 3) for r in (1, 2)]
for element, places in [((2, 1), (612, 604)), ((1, 2), (604, 608))]:
    assert tuple(600 + 4 * order.index(element) for order in (rows, columns)) == places
assert [offset_address(base, 24) for base in (1200, 1800)] == [1224, 1824]
assert [offset_address(base, 16) for base in (2048, 4096)] == [2064, 4112]
assert array_details(((1, 2), (-2, 0), (3, 6)), (2, 0, 5), 1000, 4) == (
    (2, 3, 4), (12, 8, 2), 972, 116, 1088,
)
assert array_details(((1, 2), (-2, 0), (3, 6)), (2, 0, 6), 1000, 4)[2:] == (972, 120, 1092)
assert array_details(((-1, 1), (2, 6)), (1, 4), 320, 2) == ((3, 5), (10, 2), 326, 18, 344)
assert aligned_layout(1002, ((1, 1), (4, 4), (8, 8), (4, 4), (4, 4))) == [
    (1002, 1002, 0, 1003), (1003, 1004, 1, 1008), (1008, 1008, 0, 1016),
    (1016, 1016, 0, 1020), (1020, 1020, 0, 1024),
]
short_layout = aligned_layout(501, ((1, 1), (4, 4), (8, 8)))
assert short_layout == [(501, 501, 0, 502), (502, 504, 2, 508), (508, 512, 4, 520)]
assert sum(entry[2] for entry in short_layout) == 6 and short_layout[-1][-1] - 501 == 19
bounds = ((1, 2), (-1, 2))
row_bases = {1: 600, 2: 900}
for i, flat, separate in [(1, [600, 604, 608, 612], [600, 604, 608, 612]),
                          (2, [616, 620, 624, 628], [900, 904, 908, 912])]:
    assert [array_details(bounds, (i, col), 600, 4)[-1] for col in range(-1, 3)] == flat
    assert [array_details((bounds[1],), (col,), row_bases[i], 4)[-1] for col in range(-1, 3)] == separate
for row, col, flat_address, row_address in ((2, 1, 624, 908), (1, 2, 612, 612)):
    assert array_details(bounds, (row, col), 600, 4)[-1] == flat_address
    assert array_details((bounds[1],), (col,), row_bases[row], 4)[-1] == row_address

# Parameter passing, examples 9.5–9.6 and questions 7–8.
modes = ("reference", "value", "result")
assert [pass_a(3, 5, 0, mode) for mode in modes] == [
    ((8, 8), (8, 8), 8), ((8, 3), (8, 3), 3), ((8, 3), (8, 3), 8),
]
assert [pass_a(4, 2, 10, mode) for mode in modes] == [
    ((6, 6), (16, 16), 16), ((6, 4), (6, 14), 14), ((6, 4), (6, 14), 6),
]
lecture_calls = [(2, lambda _: 5), (3, lambda index: index - 1)]
assert [array_details(((0, 6),), (2 * j,), 800, 4)[-1] for j, _ in lecture_calls] == [816, 824]
assert array_details(((0, 6),), (4,), 800, 4)[-1] == 816
assert pass_array(2, lecture_calls, by_name=True) == [(2, 5, 13), (3, 5, 2)]
assert pass_array(2, lecture_calls, by_name=False) == [(2, 5, 13), (3, 2, 13)]
changed = [(3, lambda index: index + 4), (2, lambda index: index + 1)]
assert pass_array(2, changed, by_name=True) == [(3, 11, 7), (2, 3, 7)]

# Temporary storage, example 9.7 and question 9.
reusable = ("t1:=a+b", "z:=t1*c", "t2:=d+e", "y:=t2-f")
overlapping = ("t1:=a+b", "t2:=c+d", "z:=t1-t2", "v:=t2*e")
assert [live_interval(name, reusable) for name in ("t1", "t2")] == [(1, 2), (3, 4)]
assert disjoint(*(live_interval(name, reusable) for name in ("t1", "t2")))
assert [live_interval(name, overlapping) for name in ("t1", "t2")] == [(1, 3), (2, 4)]
assert not disjoint(*(live_interval(name, overlapping) for name in ("t1", "t2")))
assert aligned_layout(1002, [(1, 1), (4, 4)])[-1] == (1003, 1004, 1, 1008)
assert aligned_layout(1004, [(4, 4)])[0] == (1004, 1004, 0, 1008)


def recursive_values(shared):
    frames = []
    slot = {}
    results = []

    def f(n):
        frame = slot if shared else {}
        frame["x"] = n
        frames.append(frame)
        child = f(n - 1) if n else 0
        results.append(frame["x"] + child)
        frames.pop()
        return results[-1]

    f(2)
    assert not frames
    return results


assert recursive_values(False) == [0, 1, 3] and recursive_values(True) == [0, 0, 0]

# Example 9.5a. Two formal names may share a cell, or refer to separate copies.
for by_reference in (True, False):
    cell = [3]
    x = cell if by_reference else cell.copy()
    y = cell if by_reference else cell.copy()
    x[0] += 1
    y[0] += 2
    assert (x[0], y[0]) == ((6, 6) if by_reference else (4, 5))
    if not by_reference:
        for order, final in [((x, y), 5), ((y, x), 4)]:
            for source in order:
                cell[0] = source[0]
            assert cell[0] == final
print("Chapter 9 runtime storage: addresses, alignments, parameter traces, frame links and displays passed.")
