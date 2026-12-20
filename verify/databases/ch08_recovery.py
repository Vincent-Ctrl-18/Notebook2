"""Verify the lecture's SQL transfer, buffer timeline and recovery schedules."""

from collections import defaultdict
import sqlite3


def transfer_steps():
    memory = {}
    disk = {"A": 20000, "B": 13000}
    trace = []
    variable = None
    instructions = [
        ("READ", "A"), ("ARITHMETIC", -1000), ("WRITE", "A"),
        ("READ", "B"), ("ARITHMETIC", 1000), ("WRITE", "B"),
        ("OUTPUT", "A"), ("OUTPUT", "B"),
    ]
    for action, operand in instructions:
        if action == "READ":
            memory.setdefault(operand, disk[operand])
            variable = memory[operand]
        elif action == "ARITHMETIC":
            variable += operand
        elif action == "WRITE":
            memory[operand] = variable
        else:
            disk[operand] = memory[operand]
        trace.append((variable, memory.get("A"), memory.get("B"), disk["A"], disk["B"]))
    return trace


def classify(events, active=()):
    undo = set(active)
    redo = set()
    trace = [(undo.copy(), redo.copy())]
    for action, transaction, *_ in events:
        if action == "begin":
            undo.add(transaction)
        elif action == "commit":
            undo.remove(transaction)
            redo.add(transaction)
        elif action == "rollback":
            undo.remove(transaction)
        trace.append((undo.copy(), redo.copy()))
    return trace


def recover(initial, events, *, disk_at_crash=None, checkpoint=0):
    """Rebuild the update log. A complete checkpoint covers the first N events."""
    latest = initial.copy()
    logged = []
    journal = defaultdict(list)
    for action, transaction, *operands in events:
        if action == "write":
            name, new = operands
            item = (transaction, name, latest[name], new)
            journal[transaction].append(item)
            logged.append(item)
            latest[name] = new
        elif action == "rollback":
            for _, name, old, _ in reversed(journal[transaction]):
                latest[name] = old
    active, _ = classify(events[:checkpoint])[-1]
    undo, redo = classify(events[checkpoint:], active)[-1]
    disk = latest if disk_at_crash is None else disk_at_crash.copy()
    trace = [disk.copy()]
    for transaction, name, old, _ in reversed(logged):
        if transaction in undo:
            disk[name] = old
            trace.append(disk.copy())
    # A checkpoint flushes page changes without committing the transactions.
    # It bounds REDO only. UNDO above needs all the before-images.
    covered = sum(event[0] == "write" for event in events[:checkpoint])
    for transaction, name, _, new in logged[covered:]:
        if transaction in redo:
            disk[name] = new
            trace.append(disk.copy())
    return undo, redo, disk, trace


def check_sql_transfers():
    with sqlite3.connect(":memory:", isolation_level=None) as db:
        db.execute("CREATE TABLE Account(ANO TEXT PRIMARY KEY,UName TEXT,Balance INTEGER)")
        db.executemany("INSERT INTO Account VALUES (?,?,?)", [
            ("78001", "李飞", 20000), ("78002", "张军", 13000),
        ])
        get_balances = "SELECT Balance FROM Account ORDER BY ANO"
        db.execute("BEGIN TRANSACTION")
        db.execute("UPDATE Account SET Balance=Balance-1000 WHERE ANO='78001'")
        db.execute("UPDATE Account SET Balance=Balance+1000 WHERE ANO='78002'")
        db.execute("COMMIT")
        assert db.execute(get_balances).fetchall() == [(19000,), (14000,)]
        assert db.execute("SELECT SUM(Balance) FROM Account").fetchone() == (33000,)
        db.execute("UPDATE Account SET Balance=20000 WHERE ANO='78001'")
        db.execute("UPDATE Account SET Balance=13000 WHERE ANO='78002'")
        db.execute("BEGIN TRANSACTION")
        db.execute("UPDATE Account SET Balance=Balance+30000 WHERE ANO='78002'")
        assert db.execute(get_balances).fetchall() == [(20000,), (43000,)]
        available, = db.execute("SELECT Balance FROM Account WHERE ANO='78001'").fetchone()
        assert available - 30000 == -10000
        if available < 30000:
            db.execute("ROLLBACK")
        assert db.execute(get_balances).fetchall() == [(20000,), (13000,)]

        for decision, expected in [("ROLLBACK", 20000), ("COMMIT", 19000)]:
            db.execute("BEGIN TRANSACTION")
            assert db.execute("UPDATE Account SET Balance=Balance-1000 WHERE ANO='78001'").rowcount == 1
            assert db.execute("UPDATE Account SET Balance=Balance+1000 WHERE ANO='78020'").rowcount == 0
            assert db.execute(get_balances).fetchall() == [(19000,), (13000,)]
            db.execute(decision)
            assert db.execute(get_balances).fetchall() == [(expected,), (13000,)]


def check_transfer_crashes():
    original = {"A": 20000, "B": 13000}
    completed = {"A": 19000, "B": 14000}
    only_a = {"A": completed["A"], "B": original["B"]}
    mixed_backup = {"A": original["A"], "B": completed["B"]}
    assert sum(only_a.values()) == 32000
    assert sum(mixed_backup.values()) == 34000
    assert sum(original.values()) == sum(completed.values()) == 33000
    assert completed["A"] + original["B"] + 100 != 33000
    transfer = [("begin", "T"), ("write", "T", "A", 19000), ("write", "T", "B", 14000)]
    # Moving the crash point across three legal page/log orderings.
    confirmed = transfer + [("commit", "T")]
    for steps in ("pcAB", "ABpc", "ApcB"):  # p appends to volatile buffer, c flushes
        disk, durable = original.copy(), list(transfer)
        for index, step in enumerate("-" + steps):
            if step in "AB":
                disk[step] = completed[step]
            elif step == "c":
                durable = confirmed
            undo, redo, balances, trace = recover(original, durable, disk_at_crash=disk)
            assert balances == (completed if index > steps.index("c") else original)
            if step == "p":
                assert undo == {"T"} and not redo
            if steps == "ApcB" and index in (2, 3):
                assert disk == only_a and sum(disk.values()) == 32000
    trace = recover(original, confirmed, disk_at_crash=original)[3]
    assert trace == [original, only_a, completed]
    assert recover(original, confirmed, disk_at_crash=trace[1])[3] == [only_a, only_a, completed]
    assert only_a["A"] - 1000 == 18000 and only_a["A"] - 1000 + completed["B"] == 32000

    for persisted in (only_a, completed, mixed_backup):
        before = recover(original, transfer, disk_at_crash=persisted)
        after = recover(original, transfer + [("commit", "T")], disk_at_crash=persisted)
        assert before[:3] == ({"T"}, set(), original)
        assert after[:3] == (set(), {"T"}, completed)
    assert recover(original, transfer, disk_at_crash=completed)[3] == [
        completed, only_a, original,
    ]
    # Section 8.4: transaction 201 changes both the stock and the amount owed.
    assert recover({"stock": 410, "owed": 1000}, [
        ("begin", "201"), ("write", "201", "stock", 310), ("write", "201", "owed", 6000),
        ("commit", "201"),
    ], disk_at_crash={"stock": 410, "owed": 1000})[3] == [
        {"stock": 410, "owed": 1000}, {"stock": 310, "owed": 1000}, {"stock": 310, "owed": 6000},
    ]


def check_local_rollback():
    # Section 8.5: an isolated transaction rollback must not erase a later committed write.
    def overwrite_trace(order):
        grade = 80
        trace = [grade]
        for action in order:
            if action == "first":
                old, grade = grade, 90
            elif action == "second":
                grade = 95
            else:
                assert action == "undo_first"
                grade = old
            trace.append(grade)
        return trace

    assert overwrite_trace(("first", "second", "undo_first")) == [80, 90, 95, 80]
    assert overwrite_trace(("first", "undo_first", "second")) == [80, 90, 80, 95]


def check_checkpoint_boundary():
    initial = {"A": 10, "B": 20}
    before = [("begin", "T2"), ("begin", "T3"), ("write", "T2", "A", 12), ("write", "T3", "B", 25)]
    after = [("write", "T2", "A", 15), ("commit", "T2"), ("write", "T3", "B", 28)]
    active, _ = classify(before)[-1]
    assert active == {"T2", "T3"}
    assert classify(after, active)[-1] == ({"T3"}, {"T2"})
    flushed = {"A": 12, "B": 25}
    for b in (28, 25):
        disk = dict(A=12, B=b)
        undo, redo, final, trace = recover(initial, before + after, disk_at_crash=disk, checkpoint=len(before))
        assert (undo, redo, final) == ({"T3"}, {"T2"}, {"A": 15, "B": 20})
        assert [(d["A"], d["B"]) for d in trace] == [(12, b), (12, 25), (12, 20), (15, 20)]
        assert recover(initial, before + after, disk_at_crash=disk)[2] == final
        # Deliberately omit T3's earlier update to expose the missing UNDO.
        suffix = [("begin", name) for name in sorted(active)] + after
        truncated = recover(flushed, suffix, disk_at_crash=disk)[2]
        assert truncated == {"A": 15, "B": 25} and truncated["B"] - final["B"] == 5

def main():
    check_sql_transfers()
    check_transfer_crashes()
    check_local_rollback()
    check_checkpoint_boundary()
    sunday, monday, tuesday = {"甲": 12, "乙": 8}, {"甲": 9}, {"乙": 7}
    assert sunday | monday == {"甲": 9, "乙": 8}
    assert sunday | monday | tuesday == {"甲": 9, "乙": 7}
    assert sunday | tuesday == {"甲": 12, "乙": 7}
    steps = transfer_steps()
    assert steps == [
        (20000, 20000, None, 20000, 13000), (19000, 20000, None, 20000, 13000),
        (19000, 19000, None, 20000, 13000), (13000, 19000, 13000, 20000, 13000),
        (14000, 19000, 13000, 20000, 13000), (14000, 19000, 14000, 20000, 13000),
        (14000, 19000, 14000, 19000, 13000), (14000, 19000, 14000, 19000, 14000),
    ]
    assert steps[6][1:] == (19000, 14000, 19000, 13000)
    initial = {"X": 5}
    durable_updates = [("begin", "T"), ("write", "T", "X", 8)]
    assert recover(initial, durable_updates)[2] == {"X": 5}
    assert recover(initial, [("begin", "T")])[2] == {"X": 5}

    # Example 8.4: the log is durable while the data page still has the old value.
    undo, redo, disk, trace = recover(initial, durable_updates, disk_at_crash=initial)
    assert (undo, redo, disk) == ({"T"}, set(), {"X": 5})
    durable_commit = [*durable_updates, ("commit", "T")]
    undo, redo, disk, trace = recover(initial, durable_commit, disk_at_crash=initial)
    assert (undo, redo, disk) == (set(), {"T"}, {"X": 8})
    assert [snapshot["X"] for snapshot in trace] == [5, 8]
    # Crash after each of the six actions, using just the surviving log and data page.
    snapshots = [
        ([], 5), ([], 5), (durable_updates, 5), (durable_updates, 5),
        (durable_commit, 5), (durable_commit, 8),
    ]
    assert [
        recover(initial, log, disk_at_crash={"X": value})[2]["X"] for log, value in snapshots
    ] == [5, 5, 5, 5, 8, 8]

    undo, redo, disk, trace = recover({"A": 10, "B": 20}, [
        ("begin", "T1"), ("write", "T1", "A", 12), ("commit", "T1"),
        ("begin", "T2"), ("write", "T2", "B", 25), ("write", "T2", "B", 28),
    ], disk_at_crash={"A": 10, "B": 28})
    assert (undo, redo, disk) == ({"T2"}, {"T1"}, {"A": 12, "B": 20})
    assert [row["B"] for row in trace] == [28, 25, 20, 20]
    assert [row["A"] for row in trace] == [10, 10, 10, 12]
    both = [("begin", "T"), ("write", "T", "B", 25), ("write", "T", "B", 28), ("commit", "T")]
    assert [row["B"] for row in recover({"B": 20}, both, disk_at_crash={"B": 20})[3]] == [20, 25, 28]

    assert classify([("commit", "T2"), ("begin", "T4"), ("commit", "T4"), ("begin", "T5")],
                    ("T2", "T3")) == [
        ({"T2", "T3"}, set()), ({"T3"}, {"T2"}), ({"T3", "T4"}, {"T2"}),
        ({"T3"}, {"T2", "T4"}), ({"T3", "T5"}, {"T2", "T4"})
    ]
    assert classify([("commit", "P"), ("begin", "R"), ("rollback", "Q")], ("P", "Q"))[-1] == (
        {"R"}, {"P"}
    )

    lecture = [
        ("begin", "T1"), ("write", "T1", "A", 10), ("begin", "T2"), ("write", "T2", "B", 9),
        ("write", "T1", "C", 11), ("commit", "T1"), ("write", "T2", "C", 13), ("begin", "T3"),
        ("write", "T3", "A", 8), ("rollback", "T2"), ("write", "T3", "B", 7), ("begin", "T4"),
        ("commit", "T3"), ("write", "T4", "C", 12),
    ]
    # All 14 log prefixes, including the six lecture cutoffs and Q11.
    expected = [
        ("1", "", (0, 0, 0)), ("1", "", (0, 0, 0)),
        ("12", "", (0, 0, 0)), ("12", "", (0, 0, 0)), ("12", "", (0, 0, 0)),
        ("2", "1", (10, 0, 11)), ("2", "1", (10, 0, 11)),
        ("23", "1", (10, 0, 11)), ("23", "1", (10, 0, 11)),
        ("3", "1", (10, 0, 11)), ("3", "1", (10, 0, 11)), ("34", "1", (10, 0, 11)),
        ("4", "13", (8, 7, 11)), ("4", "13", (8, 7, 11)),
    ]
    assert len(expected) == len(lecture)
    for index, (expected_undo, expected_redo, expected_values) in enumerate(expected, 1):
        undo, redo, disk, _ = recover(dict.fromkeys("ABC", 0), lecture[:index])
        assert undo == {"T" + number for number in expected_undo}
        assert redo == {"T" + number for number in expected_redo}
        assert tuple(disk[k] for k in "ABC") == expected_values

    _, _, _, trace = recover({"X": 4}, [("begin", "T"), ("write", "T", "X", 8), ("write", "T", "X", 10)])
    assert [row["X"] for row in trace] == [10, 8, 4]
    print("DB-08 verified: SQL transfers, mixed backup, WAL, isolated rollback, checkpoints, "
          "15 transfer crash cases and 14 lecture log prefixes")


if __name__ == "__main__":
    main()
