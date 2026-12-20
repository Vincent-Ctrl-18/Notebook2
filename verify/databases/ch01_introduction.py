"""Check database chapter 1 examples, including the shared enrollment data."""

from bisect import bisect_right
from itertools import combinations, product

from statistics import mean


def check_enrollment():
    students = {"9801": "胡伟", "9802": "张春"}
    courses = {1: "数据库", 2: "数学"}
    grades = [("9801", 1, 95), ("9801", 2, 90), ("9802", 1, 88)]
    assert len({(s, c) for s, c, _ in grades}) == len(grades) == 3
    assert [(students[s], courses[c], g) for s, c, g in grades] == [
        ("胡伟", "数据库", 95), ("胡伟", "数学", 90), ("张春", "数据库", 88),
    ]
    first_student = [(c, g) for s, c, g in grades if s == "9801"]
    first_course = [(s, g) for s, c, g in grades if c == 1]
    assert first_student == [(1, 95), (2, 90)]
    assert first_course == [("9801", 95), ("9802", 88)]
    marks = [g for _, g in first_course]
    assert mean(marks) == mean(marks[::-1]) == 91.5 and marks[0] != marks[1]
    assert sum(g for _, g in first_student) == 185
    alternatives = {(g, 185 - g) for g in range(101) if 0 <= 185 - g <= 100}
    assert {(95, 90), (90, 95)} <= alternatives

    lessons = [("林", "甲"), ("林", "乙")]
    pays = {("林", "本月"): 1}
    assert sum(pays[t, "本月"] for t, _ in lessons) == 2 * pays["林", "本月"]
    combined = [(t, course, pays[t, "本月"] if i == 0 else None) for i, (t, course) in enumerate(lessons)]
    assert all(amount is None for t, course, amount in combined if course != "甲")

    # Each projected pair can be real while the proposed triple is false.
    supplied = {("甲", 1, "螺钉"), ("甲", 2, "螺母"), ("乙", 1, "螺母")}
    target = ("甲", 1, "螺母")
    assert target not in supplied
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        assert (target[i], target[j]) in {(t[i], t[j]) for t in supplied}


def check_cardinalities():
    rows = [("990927", "胡伟", 22, "男", "湖南"), ("990652", "张春", 24, "男", "湖北"),
            ("991091", "程军", 23, "男", "山西"), ("990676", "王翠", 22, "女", "四川")]
    assert len({r[0] for r in rows}) == len(rows) == 4
    assert [r[1] for r in rows if r[2] == 22] == ["胡伟", "王翠"]

    def multiplicity(pairs):
        # Counts next to A, B respectively: how many As share a B, and vice versa?
        columns = list(zip(*pairs))
        return tuple(max(col.count(v) for v in col) for col in reversed(columns))

    graphs = [
        [(1, 1), (2, 2), (3, 3)],
        [(1, 1), (1, 2), (2, 3), (2, 4), (3, 5)],
        [(1, 1), (2, 1), (3, 2), (4, 3), (5, 3)],
        [(1, 1), (1, 2), (2, 1), (3, 3), (4, 3)],
    ]
    assert [multiplicity(g) for g in graphs] == [(1, 1), (1, 2), (2, 1), (2, 2)]
    assert multiplicity(graphs[1] + [(2, 2)]) == (2, 3)
    # Reading an existing pair from each end, and trying a second registration.
    roster = [("一班", "胡伟"), ("一班", "张春"), ("二班", "程军")]
    assert [s for c, s in roster if c == "一班"] == ["胡伟", "张春"]
    assert [s for c, s in roster if c == "二班"] == ["程军"]
    assert [c for c, s in roster if s == "张春"] == ["一班"]
    attempted = roster + [("二班", "张春")]
    assert [c for c, s in attempted if s == "张春"] == ["一班", "二班"]
    transferred = [pair for pair in attempted if pair != ("一班", "张春")]
    assert [multiplicity(r) for r in (roster, attempted, transferred)] == [(1, 2), (2, 2), (1, 2)]
    # At one time a pupil has one class. Taking a union over days admits two.
    history = set(roster) | set(transferred)
    assert (len(transferred), len(history)) == (3, 4)
    assert {c for c, s in transferred if s == "张春"} == {"二班"}
    assert {c for c, s in history if s == "张春"} == {"一班", "二班"}
    assert multiplicity(history) == (2, 2)

    # Q15. Two records cannot have both a shared reader and differing readers.
    options = list(product("林赵", "AB"))
    assert min(n for n in range(1, 5)
               if any(min(multiplicity(g)) > 1 for g in combinations(options, n))) == 3
    assert multiplicity([("林", "A"), ("林", "B"), ("赵", "A")]) == (2, 2)


def execute_ticket_schedule(balance, quantities, schedule):
    local = {}
    trace = []
    for buyer, action in schedule:
        if action == "read":
            local[buyer] = balance
        elif action == "reserve":
            local[buyer] -= quantities[buyer]
        elif action == "write":
            balance = local[buyer]
        else:
            raise ValueError(action)
        trace.append((local.get("A"), local.get("B"), balance))
    return trace


def insert_record(rows, row, key):
    position = bisect_right([key(record) for record in rows], key(row))
    return rows[:position] + [row] + rows[position:]


if __name__ == "__main__":
    check_cardinalities()
    check_enrollment()
    # p.18 example 1.1 and Q3, including serial control.
    actions = ("read", "reserve", "write")
    interleaved = [(buyer, action) for action in actions for buyer in "AB"]
    serial = [(buyer, action) for buyer in "AB" for action in actions]
    assert execute_ticket_schedule(15, {"A": 1, "B": 1}, interleaved) == [
        (15, None, 15), (15, 15, 15), (14, 15, 15),
        (14, 14, 15), (14, 14, 14), (14, 14, 14),
    ]
    assert execute_ticket_schedule(15, {"A": 1, "B": 1}, serial)[-1] == (14, 13, 13)
    assert execute_ticket_schedule(12, {"A": 2, "B": 3}, interleaved) == [
        (12, None, 12), (12, 12, 12), (10, 12, 12),
        (10, 9, 12), (10, 9, 10), (10, 9, 9),
    ]
    assert execute_ticket_schedule(12, {"A": 2, "B": 3}, serial)[-1] == (10, 7, 7)
    # p.72–73 example 1.4. Keys compare numeric IDs or ages.
    old_rows = [("S1", 16), ("S5", 17), ("S6", 16), ("S7", 17), ("S9", 18), ("S10", 16)]
    record = ("S3", 16)
    assert (old_rows + [record])[-1] == record
    ordered = insert_record(old_rows, record, lambda item: int(item[0][1:]))
    assert [identifier for identifier, _ in ordered] == ["S1", "S3", "S5", "S6", "S7", "S9", "S10"]
    clustered = insert_record(sorted(old_rows, key=lambda item: item[1]), record, lambda item: item[1])
    assert [identifier for identifier, _ in clustered] == ["S1", "S6", "S10", "S3", "S5", "S7", "S9"]
    print("DB-01: enrollment, views, ternary facts, tickets and storage passed")
