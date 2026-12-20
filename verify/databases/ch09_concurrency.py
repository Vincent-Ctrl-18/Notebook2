"""Replay the chapter's transaction schedules, lock modes, and wait graphs."""

from collections import defaultdict
from itertools import combinations, permutations
import sqlite3


def schedule(specification):
    return [tuple(token) for token in specification.split()]


def replay(initial, operations, computations):
    memory = initial.copy()
    local = defaultdict(dict)
    before_write = defaultdict(dict)
    reads = []
    history = [memory.copy()]
    for operation, transaction, item in operations:
        if operation == "r":
            local[transaction][item] = memory[item]
            reads.append((transaction, item, memory[item]))
        elif operation == "w":
            before_write[transaction].setdefault(item, memory[item])
            memory[item] = computations[transaction, item](local[transaction])
        elif operation == "a":
            memory.update(before_write.pop(transaction, {}))
        else:
            assert operation == "c"
            before_write.pop(transaction, None)
        history.append(memory.copy())
    return memory, reads, history


def conflict_pairs(operations):
    return [
        (left, right)
        for left, right in combinations(operations, 2)
        if left[1] != right[1] and left[2] == right[2] and "w" in (left[0], right[0])
    ]


def precedence(operations):
    return {(left[1], right[1]) for left, right in conflict_pairs(operations)}


def serial_order(nodes, edges):
    remaining = set(nodes)
    ordered = []
    while remaining:
        sources = remaining - {target for left, target in edges if left in remaining}
        if not sources:
            return None
        vertex = min(sources)
        remaining.remove(vertex)
        ordered.append(vertex)
    return tuple(ordered)


COMPATIBLE = {
    "S": {"S", "IS", "-"},
    "X": {"-"},
    "IS": {"S", "IS", "IX", "SIX", "-"},
    "IX": {"IS", "IX", "-"},
    "SIX": {"IS", "-"},
    "-": {"S", "X", "IS", "IX", "SIX", "-"},
}


class Locks:
    def __init__(self):
        self.held = defaultdict(dict)
        self.waiting = {}
        self.shrinking = set()

    def request(self, transaction, node, mode, *, two_phase=True):
        assert not two_phase or transaction not in self.shrinking
        blockers = {owner for owner, held_mode in self.held[node].items()
                    if owner != transaction and mode not in COMPATIBLE[held_mode]}
        if blockers:
            self.waiting[transaction] = (node, mode)
        else:
            self.held[node][transaction] = mode
            self.waiting.pop(transaction, None)
        return blockers

    def release(self, transaction, node):
        del self.held[node][transaction]
        self.shrinking.add(transaction)

    def abort(self, transaction):
        original = [node for node, owners in self.held.items() if transaction in owners]
        for node in original:
            self.release(transaction, node)
        self.waiting.pop(transaction, None)

    def wait_edges(self):
        return {(transaction, owner) for transaction, (node, mode) in self.waiting.items()
                for owner, held_mode in self.held[node].items()
                if owner != transaction and mode not in COMPATIBLE[held_mode]}


def follows_two_phase(actions):
    first_release = next((i for i, action in enumerate(actions) if action.startswith("U")), len(actions))
    return all(action.startswith("U") for action in actions[first_release:])


def check_anomalies():
    reserve = {(t, "A"): lambda values: values["A"] - 1 for t in "12"}
    result, reads, _ = replay({"A": 16}, schedule("r1A r2A w1A w2A"), reserve)
    assert reads == [("1", "A", 16), ("2", "A", 16)] and result == {"A": 15}
    booked = schedule("r1A w1A c1- r2A w2A c2-")
    result, reads, history = replay({"A": 16}, booked, reserve)
    assert [row["A"] for row in history] == [16, 16, 15, 15, 15, 14, 14]
    assert precedence(booked) == {("1", "2")}
    assert reads[-1] == ("2", "A", 15) and result == {"A": 14}

    doubled = {("2", "B"): lambda values: values["B"] * 2}
    initial = {"A": 50, "B": 100}
    _, reads, _ = replay(initial, schedule("r1A r1B r2B w2B c2- r1A r1B"), doubled)
    one_reads = [value for transaction, _, value in reads if transaction == "1"]
    assert tuple(map(sum, (one_reads[:2], one_reads[2:]))) == (150, 250)
    _, reads, _ = replay(initial, schedule("r1A r1B r1A r1B c1- r2B w2B c2-"), doubled)
    assert [value for t, item, value in reads if t == "1" and item == "B"] == [100, 100]

    doubled = {("1", "C"): lambda values: values["C"] * 2}
    result, reads, _ = replay({"C": 100}, schedule("r1C w1C r2C a1-"), doubled)
    assert reads[-1] == ("2", "C", 200) and result == {"C": 100}
    result, reads, _ = replay({"C": 100}, schedule("r1C w1C a1- r2C"), doubled)
    assert reads[-1] == ("2", "C", 100) and result == {"C": 100}

    for item, mode in (("A", "X"), ("C", "S")):
        locks = Locks()
        assert locks.request("1", item, "X") == set()
        assert locks.request("2", item, mode) == {"1"}
        assert locks.wait_edges() == {("2", "1")}
        locks.release("1", item)
        assert locks.request("2", item, mode) == set()
        assert not locks.wait_edges()
    locks = Locks()
    assert not locks.request("1", "A", "S")
    assert locks.request("2", "A", "X") == {"1"}
    assert locks.request("3", "B", "X") == set()


def check_serialization():
    add_or_double = {("1", "A"): lambda row: row["A"] + 2, ("2", "A"): lambda row: row["A"] * 2}
    assert replay({"A": 3}, schedule("r1A w1A r2A w2A"), add_or_double)[0]["A"] == 10
    assert replay({"A": 3}, schedule("r2A w2A r1A w1A"), add_or_double)[0]["A"] == 8
    for start, interleaved, double_first, add_first in [(0, 2, 2, 4), (3, 5, 8, 10)]:
        crossed = schedule("r1A r2A w2A w1A")
        final, reads, history = replay({"A": start}, crossed, add_or_double)
        assert [r[2] for r in reads] == [start, start]
        assert history[3]["A"] == 2 * start and final["A"] == interleaved
        assert replay({"A": start}, schedule("r2A w2A r1A w1A"), add_or_double)[0]["A"] == double_first
        assert replay({"A": start}, schedule("r1A w1A r2A w2A"), add_or_double)[0]["A"] == add_first
        assert precedence(crossed) == {("1", "2"), ("2", "1")}
    # 9.9a. Only non-adjacent pairs contribute conflict edges.
    update = {("1", item): lambda _: 1 for item in "AB"}
    separated = schedule("w1A r2B r2A w1B")
    assert all(not conflict_pairs(separated[i:i+2]) for i in range(3))
    assert precedence(separated) == {("1", "2"), ("2", "1")}
    for ops, observed in [
        (separated, (0, 1)),
        (schedule("w1A w1B r2B r2A"), (1, 1)),
        (schedule("r2B r2A w1A w1B"), (0, 0)),
    ]:
        final, reads, trace = replay({"A": 0, "B": 0}, ops, update)
        assert final == {"A": 1, "B": 1} and tuple(row[2] for row in reads) == observed
        if ops == separated:
            assert [tuple(s.values()) for s in trace[1:]] == [(1, 0), (1, 0), (1, 0), (1, 1)]
    for spec, expected in (
        ("r1A r2A", set()), ("r1A w2A", {("1", "2")}),
        ("w1A r2A", {("1", "2")}), ("w1A w2A", {("1", "2")}),
    ):
        assert precedence(schedule(spec)) == expected
    independent_writes = schedule("w1A w2B r3A r3B")
    edges = precedence(independent_writes)
    assert edges == {("1", "3"), ("2", "3")}
    orders = {
        "".join(order) for order in permutations("123")
        if all(order.index(left) < order.index(right) for left, right in edges)
    }
    assert orders == {"123", "213"}
    assert set(conflict_pairs(independent_writes)) == set(conflict_pairs(schedule("w2B w1A r3A r3B")))
    computations = {("1", "A"): lambda row: row["B"] + 1, ("2", "B"): lambda row: row["A"] + 1}
    initial = {"A": 2, "B": 2}
    for spec, values, edges, order in (
        ("r1B w1A r2A w2B", (3, 4), {("1", "2")}, ("1", "2")),
        ("r2A w2B r1B w1A", (4, 3), {("2", "1")}, ("2", "1")),
        ("r1B r2A w1A w2B", (3, 3), {("1", "2"), ("2", "1")}, None),
    ):
        ops = schedule(spec)
        memory, _, _ = replay(initial, ops, computations)
        assert tuple(memory.values()) == values
        assert precedence(ops) == edges and serial_order("12", edges) == order

    equivalent = schedule("r1A w1A r2A w2A r1B w1B r2B w2B")
    before = conflict_pairs(equivalent)
    assert [(left[0], right[0]) for left, right in before if left[2] == "A"] == [
        ("r", "w"), ("w", "r"), ("w", "w"),
    ]
    for index in (3, 4, 2, 3):
        left, right = equivalent[index:index + 2]
        assert left[1] != right[1] and not conflict_pairs([left, right])
        equivalent[index:index + 2] = right, left
    assert equivalent == schedule("r1A w1A r1B w1B r2A w2A r2B w2B")
    assert set(conflict_pairs(equivalent)) == set(before)
    assert precedence(equivalent) == {("1", "2")}

    computations = {(t, item): (lambda row, value=int(t): value)
                    for t, item in [("1", "Y"), ("1", "X"), ("2", "Y"), ("2", "X"), ("3", "X")]}
    standard = schedule("w1Y w1X w2Y w2X w3X")
    reordered = schedule("w1Y w2Y w2X w1X w3X")
    initial = {"Y": 0, "X": 0}
    assert replay(initial, standard, computations)[0] == replay(initial, reordered, computations)[0] == {"Y": 2, "X": 3}
    assert precedence(reordered) == {("1", "2"), ("2", "1"), ("1", "3"), ("2", "3")}
    assert serial_order("123", precedence(reordered)) is None


def check_two_phase_and_deadlock():
    assert follows_two_phase(("SA", "SB", "XC", "UB", "UA", "UC"))
    assert not follows_two_phase(("LA", "LB", "UB", "LC", "UA", "UC"))
    assert not follows_two_phase(("SA", "SB", "UB", "XC"))
    # Both upgraders keep their S locks while waiting for X.
    locks = Locks()
    for txn in ("1", "2"):
        assert not locks.request(txn, "A", "S")
    assert locks.request("1", "A", "X") == {"2"} and locks.wait_edges() == {("1", "2")}
    assert locks.request("2", "A", "X") == {"1"} and locks.wait_edges() == {("1", "2"), ("2", "1")}
    assert locks.held["A"] == {"1": "S", "2": "S"}
    locks = Locks()
    assert not locks.request("1", "A", "X")
    assert locks.request("2", "A", "X") == {"1"} and locks.wait_edges() == {("2", "1")}
    locks.release("1", "A")
    assert not locks.request("2", "A", "X") and not locks.wait_edges()
    # 9.3: requests on different rows succeed until the wait edges close a cycle.
    locks = Locks()
    assert not locks.request("1", "A", "X")
    assert not locks.request("2", "B", "X")
    assert not locks.wait_edges()
    assert locks.request("1", "B", "X") == {"2"}
    assert locks.wait_edges() == {("1", "2")}
    assert locks.request("2", "A", "X") == {"1"}
    assert locks.wait_edges() == {("1", "2"), ("2", "1")}
    locks.abort("2")
    assert not locks.wait_edges()
    assert not locks.request("1", "B", "X")
    # Basic 2PL can release X before commit, letting another transaction read too soon.
    locks = Locks()
    assert not locks.request("1", "A", "X")
    assert locks.request("2", "A", "S") == {"1"}
    locks.release("1", "A")
    assert not locks.request("2", "A", "S")
    assert follows_two_phase(("XA", "UA"))
    final, reads, _ = replay({"A": 80}, schedule("w1A r2A a1-"), {("1", "A"): lambda row: 90})
    assert reads == [("2", "A", 90)] and final == {"A": 80}
    assert serial_order("1234", {("1", "2"), ("2", "3"), ("3", "4"), ("4", "1")}) is None
    assert serial_order("1234", {("1", "2"), ("2", "3"), ("3", "4")}) == tuple("1234")
    nested = {("1", "2"), ("2", "3"), ("3", "4"), ("4", "1"), ("3", "2")}
    for victim in ("2", "3", "4"):
        remaining = {edge for edge in nested if victim not in edge}
        assert (serial_order(set("1234") - {victim}, remaining) is None) == (victim == "4")

    locks = Locks()
    for txn, item, mode, blockers in (
        ("1", "A", "S", set()), ("2", "C", "S", set()),
        ("1", "A", "X", set()), ("2", "C", "X", set()),
        ("2", "A", "S", {"1"}), ("1", "B", "S", set()), ("1", "B", "X", set()),
    ):
        assert locks.request(txn, item, mode) == blockers
    locks.release("1", "A")
    assert locks.request("2", "A", "S") == set()
    assert locks.request("2", "A", "X") == set()
    locks.release("1", "B")
    locks.release("2", "C")
    locks.release("2", "A")
    compute = {
        ("1", "A"): lambda row: row["A"] - 100, ("1", "B"): lambda row: row["B"] + 100,
        ("2", "C"): lambda row: row["C"] - 50, ("2", "A"): lambda row: row["A"] + 50,
    }
    ops = schedule("r1A r2C w1A w2C r1B w1B r2A w2A")
    result, _, _ = replay(dict(A=260, B=1000, C=300), ops, compute)
    assert result == dict(A=210, B=1100, C=250)
    assert precedence(ops) == {("1", "2")}

    locks = Locks()
    assert not locks.request("1", "X", "X")
    locks.release("1", "X")
    assert not locks.request("2", "X", "X")
    assert not locks.request("1", "Y", "X", two_phase=False)
    assert not follows_two_phase(("XX", "UX", "XY", "UY"))
    compute = {("1", "X"): lambda row: row["X"] - 4, ("1", "Y"): lambda row: row["Y"] + 4,
               ("2", "X"): lambda row: row["X"] + 3}
    ops = schedule("r1X w1X r2X r1Y w2X w1Y")
    assert replay(dict(X=10, Y=5), ops, compute)[0] == dict(X=9, Y=9)
    assert precedence(ops) == {("1", "2")}

    locks = Locks()
    assert not locks.request("1", "B", "S")
    assert not locks.request("2", "A", "S")
    assert locks.request("1", "A", "X") == {"2"}
    assert locks.wait_edges() == {("1", "2")}
    assert locks.request("2", "B", "X") == {"1"}
    assert locks.wait_edges() == {("1", "2"), ("2", "1")}
    assert serial_order("12", locks.wait_edges()) is None
    locks.abort("2")
    assert locks.wait_edges() == set()
    assert not locks.request("1", "A", "X")


def check_illustrations():
    # Figure 17.12 and Q15. Enumerate all orders independently of the greedy sorter.
    edges = precedence(schedule("wiA wiB rjA rkB wjC wkD rmC rmD"))
    assert edges == {("i", "j"), ("i", "k"), ("j", "m"), ("k", "m")}

    def orders(required):
        return {"".join(seq) for seq in permutations("ijkm")
                if all(seq.index(a) < seq.index(b) for a, b in required)}

    assert orders(edges) == {"ijkm", "ikjm"}
    assert orders(edges | {("k", "j")}) == {"ikjm"}
    assert orders(edges | {("m", "i")}) == set()

    # Resource drawing on p.23: the same requests only block for incompatible modes.
    for mode in ("X", "S"):
        locks = Locks()
        assert not locks.request("1", "R1", mode)
        assert not locks.request("2", "R2", mode)
        locks.request("1", "R2", mode)
        assert locks.wait_edges() == ({("1", "2")} if mode == "X" else set())
        locks.request("2", "R1", mode)
        assert locks.wait_edges() == ({("1", "2"), ("2", "1")} if mode == "X" else set())

    locks = Locks()
    for node, mode in [("DB", "IX"), ("R1", "X")]:
        assert not locks.request("1", node, mode)
    assert not locks.request("2", "DB", "IS")
    assert locks.request("2", "R1", "IS") == {"1"}
    assert not locks.request("3", "DB", "IX")
    assert not locks.request("3", "Rn", "IX")
    assert not locks.request("3", "Rn.row", "X")

def check_granularity():
    order = ("S", "X", "IS", "IX", "SIX", "-")
    matrix = ("YNYNNY", "NNNNNY", "YNYYYY", "NNYYNY", "NNYNNY", "YYYYYY")
    for row, left in enumerate(order):
        for col, right in enumerate(order):
            assert (right in COMPATIBLE[left]) == (matrix[row][col] == "Y")
            assert (right in COMPATIBLE[left]) == (left in COMPATIBLE[right])
    for statement in ("table_update", "row_update"):
        locks = Locks()
        for node, mode in (("DB", "IX"), ("User", "IX"), ("B2", "IX"), ("t2", "X")):
            assert locks.request("1", node, mode) == set()
        assert locks.request("2", "DB", "IX") == set()
        if statement == "table_update":
            assert locks.request("2", "User", "X") == {"1"}
            for node in ("t2", "B2", "User", "DB"):
                locks.release("1", node)
            assert locks.request("2", "User", "X") == set()
        else:
            for node, mode in (("User", "IX"), ("B2", "IX"), ("t3", "X")):
                assert locks.request("2", node, mode) == set()

    database = sqlite3.connect(":memory:")
    database.execute("CREATE TABLE User(SID TEXT PRIMARY KEY, UName TEXT, Address TEXT, Phone TEXT)")
    database.executemany("INSERT INTO User VALUES(?,?,?,?)", (
        ("78001", "李飞", "中北路3-1-2", "7634333"), ("78002", "张军", "中南路3-1-2", "7534333"),
        ("07810", "王红", "中北路3-1-3", "7624333"),
    ))
    database.execute("UPDATE User SET Address='中南路3-1-3' WHERE SID='78002'")
    assert database.execute("SELECT UName FROM User WHERE Address='中南路3-1-3'").fetchall() == [("张军",)]
    if sqlite3.sqlite_version_info >= (3, 44, 0):
        database.execute("UPDATE User SET Phone=CONCAT('8',Phone)")
    else:
        database.execute("UPDATE User SET Phone = '8' || Phone")
    assert database.execute("SELECT Phone FROM User ORDER BY SID").fetchall() == [
        ("87624333",), ("87634333",), ("87534333",),
    ]
    database.close()


def check_homework():
    transforms = {"1": lambda a: a + 2, "2": lambda a: 2 * a, "3": lambda a: a * a}
    compute = {(t, "A"): (lambda row, f=f: f(row["A"])) for t, f in transforms.items()}
    expected = dict(zip(("123", "132", "213", "231", "312", "321"), (16, 8, 4, 2, 4, 2), strict=True))
    for order in permutations("123"):
        ops = [(op, t, "A") for t in order for op in "rw"]
        assert replay({"A": 0}, ops, compute)[0]["A"] == expected["".join(order)]
    assert set(expected.values()) == {2, 4, 8, 16}
    bad = schedule("r2A r1A w1A r3A w3A w2A")
    assert replay({"A": 0}, bad, compute)[0]["A"] == 0
    assert serial_order("123", precedence(bad)) is None

    locks = Locks()
    for txn in "123":
        assert not locks.request(txn, "A", "X")
        locks.release(txn, "A")
    locks = Locks()
    assert not locks.request("1", "A", "S") and not locks.request("2", "A", "S")
    assert locks.request("1", "A", "X") == {"2"} and locks.request("2", "A", "X") == {"1"}
    assert locks.wait_edges() == {("1", "2"), ("2", "1")}
    assert locks.request("3", "A", "X") == {"1", "2"}
    assert locks.wait_edges() == {("1", "2"), ("2", "1"), ("3", "1"), ("3", "2")}

    lessons = Locks()
    assert not lessons.request("1", "A", "S") and not lessons.request("2", "B", "S")
    assert lessons.request("1", "B", "X") == {"2"} and lessons.request("2", "A", "X") == {"1"}
    assert serial_order("12", lessons.wait_edges()) is None


if __name__ == "__main__":
    check_anomalies()
    check_serialization()
    check_two_phase_and_deadlock()
    check_illustrations()

    check_granularity()
    check_homework()
    print("DB-09 checks passed: read/write histories, lock waits, precedence graphs, and homework")
