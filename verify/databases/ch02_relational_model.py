"""Recompute the relational algebra examples and practice results in chapter 2."""

from collections import defaultdict
from itertools import groupby, product
from statistics import mean


def project(rows, *columns):
    return {tuple(row[column] for column in columns) for row in rows}


def cross(left, right):
    return {first + last for first, last in product(left, right)}


def join(left, right, match):
    return {first + last for first, last in product(left, right) if match(first, last)}


def divide(rows, candidates, matched, requirements):
    groups = defaultdict(set)
    for row in rows:
        key = tuple(row[axis] for axis in candidates)
        groups[key].add(tuple(row[axis] for axis in matched))
    return {key for key, covers in groups.items() if covers >= requirements}


def compound_reference(value, parent):
    return all(item is None for item in value) or value in parent


# Chapter 1's three grade slips. Domain, product and relation cardinalities
# refer to different sets. Adding a column and adding a tuple differ.
roll = {"9801", "9802"}
course_ids = {1, 2}
slips = {("9801", 1, 95), ("9801", 2, 90), ("9802", 1, 88)}
enrolled_pairs = project(slips, 0, 1)
assert (len(course_ids), len(set(product(roll, course_ids))), len(enrolled_pairs)) == (2, 4, 3)
assert set(product(roll, course_ids)) - enrolled_pairs == {("9802", 2)}
assert len(list(product(roll, set()))) == 0
assert {(len(t), len(rows)) for rows in (enrolled_pairs, slips, slips | {("9802", 2, 86)}) for t in rows} == {
    (2, 3), (3, 3), (3, 4),
}
assert len(project(slips, 0)) == len(project(slips, 1)) == 2 < len(slips) == len(enrolled_pairs)
receipts = {(i,) + row for i, row in enumerate(sorted(slips))}
assert len(project(receipts, 0)) == len(project(receipts, 1, 2)) == len(receipts)
assert len(project(receipts, 1)) < len(receipts) and len(project(receipts, 2)) < len(receipts)

today = {("一班", "胡伟"), ("二班", "张春"), ("二班", "程军")}
history = today | {("一班", "张春")}
assert len([p for p in today if p[0] == "二班"]) == 2
assert (len(today), len(history), len(history | {("一班", "张春")})) == (3, 4, 4)
# 2.1–2.2 and questions 1–3.
men = ("王强", "李东", "张兵")
women = ("赵红", "吴芳")
children = ("王一", "李一", "李二")
pairs = set(product(men, women, children))
family = {("王强", "赵红", "王一"), ("李东", "吴芳", "李一"), ("李东", "吴芳", "李二")}
assert len(pairs) == 18 and len(family) == 3 and family <= pairs
small_product = list(product(range(2), range(3), range(4)))
assert len(small_product) == 24 and {len(row) for row in small_product + small_product[:5]} == {3}
assert len(set(small_product[:5])) == 5
def violations(sno, dno, age):
    if sno is None:
        return "entity"
    if not compound_reference((dno,), {("D1",), ("D2",)}):
        return "reference"
    if not 15 <= age <= 45:
        return "user"
    return None

assert [violations(*row) for row in [
    ("9801", "D1", 19), (None, "D1", 19), ("9802", "D9", 19),
    ("9803", None, 20), ("9804", "D2", 46),
]] == [None, "entity", "reference", None, "user"]
assert [compound_reference(row, {("A", 1), ("B", 2)}) for row in [
    ("A", 1), ("A", 2), (None, 1), (None, None),
]] == [True, False, False, True]

# 2.3–2.6 and questions 4–5.
r = {("a1", "b1", "c1"), ("a1", "b2", "c2"), ("a2", "b2", "c1")}
s = {("a1", "b2", "c2"), ("a1", "b3", "c2"), ("a2", "b2", "c1")}
assert r | s == r | {("a1", "b3", "c2")}
assert r - s == {("a1", "b1", "c1")}
assert s - r == {("a1", "b3", "c2")}
assert r & s == r - (r - s) == {("a1", "b2", "c2"), ("a2", "b2", "c1")}
product_rows = cross(r, s)
assert len(product_rows) == 9 and {len(row) for row in product_rows} == {6}
assert project(product_rows, 0, 1, 2) == r and project(product_rows, 3, 4, 5) == s
r4, s4 = {(1, 2), (1, 3)}, {(1, 2), (2, 3)}
assert (r4 | s4, r4 - s4, s4 - r4, r4 & s4) == (
    {(1, 2), (1, 3), (2, 3)}, {(1, 3)}, {(2, 3)}, {(1, 2)},
)

sc_mini = {("9801", 1, 95), ("9801", 2, 90), ("9802", 1, 88), ("9802", 3, 92), ("9803", 2, 80)}
assert {row for row in sc_mini if row[1] == 2} == {("9801", 2, 90), ("9803", 2, 80)}
top_mini = {row for row in sc_mini if row[2] >= 90}
assert len(top_mini) == 3 and project(top_mini, 0) == {("9801",), ("9802",)}
assert sc_mini - slips == {("9802", 3, 92), ("9803", 2, 80)}
assert project({row for row in project(sc_mini, 0, 2) if row[1] >= 90}, 0) == project(top_mini, 0)

def same_course_or_same_student(rows):
    first = {r for r in rows if r[1] == 1}
    high = {r for r in rows if r[2] >= 90}
    return project(first & high, 0), project(first, 0) & project(high, 0)


assert same_course_or_same_student(sc_mini) == ({("9801",)}, {("9801",), ("9802",)})
changed = sc_mini - {("9802", 1, 88)} | {("9802", 1, 90)}
assert same_course_or_same_student(changed) == ({("9801",), ("9802",)},) * 2
r_join = {("a1", "b1", 5), ("a1", "b2", 6), ("a2", "b3", 8), ("a2", "b4", 12)}
s_join = {("b1", 3), ("b2", 7), ("b3", 10), ("b3", 2), ("b5", 2)}
assert join(r_join, s_join, lambda a, b: a[2] < b[1]) == {
    ("a1", "b1", 5, "b2", 7), ("a1", "b1", 5, "b3", 10),
    ("a1", "b2", 6, "b2", 7), ("a1", "b2", 6, "b3", 10),
    ("a2", "b3", 8, "b3", 10),
}
equi = join(r_join, s_join, lambda a, b: a[1] == b[0])
assert equi == {
    ("a1", "b1", 5, "b1", 3), ("a1", "b2", 6, "b2", 7),
    ("a2", "b3", 8, "b3", 10), ("a2", "b3", 8, "b3", 2),
}
natural = project(equi, 0, 1, 2, 4)
assert natural == {("a1", "b1", 5, 3), ("a1", "b2", 6, 7), ("a2", "b3", 8, 10), ("a2", "b3", 8, 2)}
assert (len(cross(r_join, s_join)), len(equi), len(natural)) == (20, 4, 4)
assert [{len(row) for row in rows} for rows in (cross(r_join, s_join), equi, natural)] == [{5}, {5}, {4}]

assert len(project(natural, 0, 1, 2)) == 3
student_row, chief_row = ("9801", "胡伟", "D1"), ("D1", "林老师")
assert not join({student_row}, {chief_row}, lambda a, b: a[2] == b[0] and a[1] == b[1])
assert join({student_row}, {chief_row}, lambda a, b: a[2] == b[0]) == {student_row + chief_row}

# 2.7 and question 7.
r_div = {
    ("a1", "b1", "c2"), ("a1", "b2", "c3"), ("a1", "b2", "c1"),
    ("a2", "b3", "c7"), ("a2", "b2", "c3"), ("a3", "b4", "c6"), ("a4", "b6", "c6"),
}
required = {("b1", "c2"), ("b2", "c1"), ("b2", "c3")}
assert divide(r_div, (0,), (1, 2), required) == {("a1",)}
candidate_pairs = cross(project(r_div, 0), required)
missing = candidate_pairs - r_div
assert len(candidate_pairs) == 12 and len(missing) == 8
assert {pair for pair in missing if pair[0] == "a2"} == {
    ("a2", "b1", "c2"), ("a2", "b2", "c1"),
}
assert project(r_div, 0) - project(missing, 0) == {("a1",)}
for targets in (required, {("b2", "c3")}, set()):
    candidate_set = project(r_div, 0)
    # The universal condition and the double negation use the same candidate domain.
    universal = {
        key for key in candidate_set
        if all(key + item in r_div for item in targets)
    }
    missing_exists = {
        key for key in candidate_set
        if not any(key + item not in r_div for item in targets)
    }
    assert universal == missing_exists == divide(r_div, (0,), (1, 2), targets)
assert divide(r_div, (0,), (1, 2), set()) == {("a1",), ("a2",), ("a3",), ("a4",)}
names = dict(S1="BAO", S2="GU", S3="AN", S4="LI")
courses = dict(C1="DB", C2="OS", C3="DS", C4="MIS")
enrollment = dict(S1=("C1", "C2", "C3", "C4"), S2=("C1", "C2"), S3=("C2",), S4=("C2", "C4"))
classes = {(student, names[student], c, courses[c]) for student, taking in enrollment.items() for c in taking}
for requirements, expected in (
    (("C2",), set(names.items())),
    (("C2", "C4"), {("S1", "BAO"), ("S4", "LI")}),
    (("C1", "C2", "C4"), {("S1", "BAO")}),
):
    assert divide(classes, (0, 1), (2, 3), {(c, courses[c]) for c in requirements}) == expected

with_grades = {("x", "b1", 90), ("x", "b2", 88), ("y", "b1", 80), ("y", "b2", 80), ("z", "b2", 92)}
assert divide(project(with_grades, 0, 1), (0,), (1,), {("b1",), ("b2",)}) == {("x",), ("y",)}
assert divide(with_grades, (0, 2), (1,), {("b1",), ("b2",)}) == {("y", 80)}

# All 32 states in the coverage grid. Quantify over explicitly chosen people.
selected = project(classes, 0, 2)
for choose in product((False, True), repeat=4):
    wanted = {(c,) for c, on in zip(courses, choose) if on}
    for domain in (project(selected, 0), project(selected, 0) | {("S5",)}):
        missing = cross(domain, wanted) - selected
        result = domain - project(missing, 0)
        assert result == {(s,) for s, in domain if all(c in enrollment.get(s, ()) for c, in wanted)}
        assert result & project(selected, 0) == divide(selected, (0,), (1,), wanted)
        assert (("S5",) in result) == (("S5",) in domain and not wanted)
required_pairs = cross(project(selected, 0), {("C2",), ("C4",)})
assert len(required_pairs) == 8
assert required_pairs - selected == {("S2", "C4"), ("S3", "C4")}
assert selected - required_pairs == {("S1", "C1"), ("S1", "C3"), ("S2", "C1")}

# Q15: weakening the requirement may add nobody.
q15 = {("S1", "C1"), ("S1", "C2"), ("S2", "C2"), ("S3", "C3")}
for rows in [q15, q15 - {("S2", "C2")}]:
    before = divide(rows, (0,), (1,), {("C1",), ("C2",)})
    after = divide(rows, (0,), (1,), {("C2",)})
    assert before == {("S1",)} and before <= after
    assert after == ({("S1",), ("S2",)} if rows == q15 else before)

# 2.8–2.10 and questions 6, 8–9.
students = {("95001", "李勇", "男", 20), ("95002", "刘晨", "女", 19), ("95003", "王敏", "女", 18), ("95004", "张立", "男", 19)}
course_rows = {
    ("C1", "数据库", "张清玫"), ("C2", "数学", "刘逸"), ("C3", "信息系统", "丁宝康"),
    ("C4", "操作系统", "孙钟秀"), ("C5", "数据结构", "殷人昆"), ("C6", "数据处理", "王珊"),
    ("C7", "PASCAL语言", "施伯乐"),
}
sc = {("95001", "C1", 92), ("95001", "C2", 85), ("95001", "C3", 88), ("95002", "C2", 90), ("95002", "C3", 80)}
enrolled = join(students, sc, lambda student, course: student[0] == course[0])
joined_three = join(enrolled, course_rows, lambda record, course: record[5] == course[0])
assert project(joined_three, 0, 1, 5, 8, 6) == {
    ("95001", "李勇", "C1", "数据库", 92), ("95001", "李勇", "C2", "数学", 85),
    ("95001", "李勇", "C3", "信息系统", 88), ("95002", "刘晨", "C2", "数学", 90),
    ("95002", "刘晨", "C3", "信息系统", 80),
}
assert project({row for row in sc if row[1] == "C2"}, 0, 2) == {("95001", 85), ("95002", 90)}
expected = {("95001", "李勇"), ("95002", "刘晨")}
assert project({row for row in enrolled if row[5] == "C2"}, 0, 1) == expected
assert project({row for row in joined_three if row[8] == "数学"}, 0, 1) == expected
assert project({row for row in sc if row[1] in {"C2", "C4"}}, 0) == {("95001",), ("95002",)}
both = join(sc, sc, lambda a, b: a[0] == b[0] and a[1] == "C2" and b[1] == "C3")
assert both == {("95001", "C2", 85, "95001", "C3", 88), ("95002", "C2", 90, "95002", "C3", 80)}
assert len(cross(sc, sc)) == 25
assert divide(project(sc, 0, 1), (0,), (1,), {("C2",), ("C3",)}) == project(both, 0)
assert divide(sc, (0,), (1,), project(course_rows, 0)) == set()
assert divide(sc, (0,), (1,), {("C1",), ("C2",), ("C3",)}) == {("95001",)}
assert divide(sc, (0,), (1,), project({c for c in course_rows if c[2] == "刘逸"}, 0)) == {("95001",), ("95002",)}
c2_students = project({row for row in sc if row[1] == "C2"}, 0)
no_c2 = {row for row in students if (row[0],) not in c2_students}
assert project(no_c2, 1, 3) == {("王敏", 18), ("张立", 19)}
assert project({row for row in sc if row[1] != "C2"}, 0) == c2_students
assert project({row for row in sc if row[1] in {"C1", "C2"}}, 0) == c2_students
assert divide(project(sc, 0, 1), (0,), (1,), project({row for row in sc if row[0] == "95002"}, 1)) == c2_students
twins = {("A", "王敏", 18), ("B", "王敏", 18)}
selected = {row for row in twins if row[0] == "A"}
assert not (project(twins, 1, 2) - project(selected, 1, 2))
assert project(twins - selected, 1, 2) == {("王敏", 18)}
assert project(students, 0) - project({row for row in sc if row[2] < 60}, 0) == project(students, 0)
assert project({row for row in sc if row[2] >= 85}, 0) == c2_students
assert len({row for row in sc if row[2] >= 85}) == 4
assert c2_students & project({row for row in sc if row[1] == "C1"}, 0) == {("95001",)}
assert project({row for row in students if (row[0],) not in project(sc, 0)}, 0, 1) == {
    ("95003", "王敏"), ("95004", "张立"),
}

# 2.11–2.12 and questions 10–11.
r_outer = {("a", "b", "c"), ("b", "b", "f"), ("c", "a", "d")}
s_outer = {("b", "c", "d"), ("b", "c", "e"), ("a", "d", "b"), ("e", "f", "g")}
matched = join(r_outer, s_outer, lambda a, b: a[1:] == b[:2])
inner = project(matched, 0, 1, 2, 5)
only_left = {row + (None,) for row in r_outer - project(matched, 0, 1, 2)}
only_right = {(None,) + row for row in s_outer - project(matched, 3, 4, 5)}
assert inner == {("a", "b", "c", "d"), ("a", "b", "c", "e"), ("c", "a", "d", "b")}
assert only_left == {("b", "b", "f", None)} and only_right == {(None, "e", "f", "g")}
assert tuple(map(len, (inner, inner | only_left, inner | only_right, inner | only_left | only_right))) == (3, 4, 4, 5)
course = {(8, "数据结构", 4)}
course |= {(9, "艺术体操", 2)}
assert course == {(8, "数据结构", 4), (9, "艺术体操", 2)}
salary = [("01", "甲", "CS", 120000), ("02", "乙", "MA", 96000)]
assert [(*row, row[-1] // 12, row[-1] * 11 // 10) for row in salary] == [
    ("01", "甲", "CS", 120000, 10000, 132000), ("02", "乙", "MA", 96000, 8000, 105600),
]
employees = [(1, "甲", "CS", 22, "男", 4), (2, "乙", "CS", 26, "男", 5),
             (3, "丙", "MA", 25, "女", 7), (4, "丁", "MA", 27, "女", 6)]
dept = {key: list(group) for key, group in groupby(employees, key=lambda row: row[2])}
assert (mean(row[3] for row in employees if row[4] == "男"),
        max(row[5] for row in employees if row[4] == "女"), len(employees)) == (24, 7, 4)
assert {key: sum(row[5] for row in rows) for key, rows in dept.items()} == {"CS": 9, "MA": 13}
assert {key: mean(row[3] for row in rows) for key, rows in dept.items()} == {"CS": 24, "MA": 26}
scores = {("王红", "数学", 85), ("李华", "数学", 90), ("吕一", "数学", 75)}
comparison = join({row for row in scores if row[0] == "王红" and row[1] == "数学"}, scores,
                  lambda a, b: b[1] == "数学" and a[2] < b[2])
assert project(comparison, 3) == {("李华",)}

# 2.13–2.14 and question 12.
assert {1, 3} & {2, 3} == {3}
student_keys = [(200215121 + index,) for index in range(4)]
sc_rows = [(200215121, 1, 92), (200215121, 2, 85), (200215121, 3, 88),
           (200215122, 2, 90), (200215122, 3, 80)]
indexed = defaultdict(list)
buckets = defaultdict(list)
for row in sc_rows:
    indexed[row[0]].append(row)
for (key,) in student_keys:
    buckets[key % 2].append(key)
assert len(cross(student_keys, sc_rows)) == 20
assert project(join(student_keys, sc_rows, lambda a, b: a[0] == b[0]), 0, 2, 3) == set(sc_rows)
assert [len(indexed[key]) for (key,) in student_keys] == [3, 2, 0, 0]
assert buckets[1] == [200215121, 200215123] and buckets[0] == [200215122, 200215124]
assert [key for key in buckets[sc_rows[0][0] % 2] if key == sc_rows[0][0]] == [200215121]
left = right = 0
merge_trace = []
while left < len(student_keys) and right < len(sc_rows):
    sno, = student_keys[left]
    target, cno, _ = sc_rows[right]
    merge_trace.append((sno % 1000, target % 1000, cno, sno == target))
    if sno < target:
        left += 1
    else:
        right += 1
assert merge_trace == [
    (121, 121, 1, True), (121, 121, 2, True), (121, 121, 3, True),
    (121, 122, 2, False), (122, 122, 2, True), (122, 122, 3, True),
]
assert {row for row in sc_rows if row[0] in buckets[row[0] % 2]} == set(sc_rows)
clubs = [(200215121, "棋社"), (200215121, "合唱团")]
club_pairs = join(clubs, sc_rows, lambda a, b: a[0] == b[0])
assert len(club_pairs) == 6 and project(club_pairs, 3) == {(1,), (2,), (3,)}
assert project(club_pairs, 1, 3) == set(product(("棋社", "合唱团"), (1, 2, 3)))
# Fig. 16.1: project the course department away before the natural join.
instructors = {("I1", "林老师", "Music"), ("I2", "吴老师", "Math")}
teaches = {("I1", "M1"), ("I1", "C1"), ("I2", "C1")}
catalog = {("M1", "乐理", "Music"), ("C1", "音频编程", "CS")}
named = join(teaches, project(catalog, 0, 1), lambda t, c: t[1] == c[0])
late = join(instructors, named, lambda i, t: i[0] == t[0])
early = join({i for i in instructors if i[2] == "Music"}, named, lambda i, t: i[0] == t[0])
assert (len(named), len(late), len(early)) == (3, 3, 2)
assert {row for row in late if row[2] == "Music"} == early
assert project(early, 1, 6) == {("林老师", "乐理"), ("林老师", "音频编程")}
assert {name for _, name, dep in catalog if dep == "Music"} == {"乐理"}

students_n = 10**3
courses_n = students_n * 10
full = students_n * courses_n
assert (full, courses_n, full + full + 10, full + courses_n + 10, students_n + courses_n + 10) == (
    10**7, 10**4, 20000010, 10010010, 11010,
)
assert (100 * 150, 5 * 12) == (15000, 60)

# 2.15 and question 13. Source PDF p.120 projected relation keys.
shipments = {
    ("S1", "P1", "J1", 200), ("S1", "P1", "J3", 100), ("S1", "P1", "J4", 700), ("S1", "P2", "J2", 100),
    ("S2", "P3", "J1", 400), ("S2", "P3", "J2", 200), ("S2", "P3", "J4", 500), ("S2", "P3", "J5", 400),
    ("S2", "P5", "J1", 400), ("S2", "P5", "J2", 100), ("S3", "P1", "J1", 200), ("S3", "P3", "J1", 200),
    ("S4", "P5", "J1", 100), ("S4", "P6", "J3", 300), ("S4", "P6", "J4", 200), ("S5", "P2", "J4", 100),
    ("S5", "P3", "J1", 200), ("S5", "P6", "J2", 200), ("S5", "P6", "J4", 500),
}
suppliers = {f"S{i}" for i in range(1, 6)}
all_projects = {f"J{i}" for i in range(1, 8)}
red = {"P1", "P4", "P6"}
tianjin = {"S1", "S4"}
j1 = {row for row in shipments if row[2] == "J1"}
assert {row[0] for row in j1} == suppliers
assert {row[0] for row in j1 if row[1] == "P1"} == {"S1", "S3"}
assert {row[0] for row in j1 if row[1] in red} == {"S1", "S3"}
assert all_projects - {row[2] for row in shipments if row[0] in tianjin and row[1] in red} == {"J2", "J5", "J6", "J7"}
assert {(a, b, c) for a, b, c, _ in shipments if a in tianjin and b in red} == {
    ("S1", "P1", "J1"), ("S1", "P1", "J3"), ("S1", "P1", "J4"),
    ("S4", "P6", "J3"), ("S4", "P6", "J4"),
}
assert any(row[1] == "P3" for row in j1)
assert suppliers - {row[0] for row in shipments if row[2] == "J2"} == {"S3", "S4"}

# Q14. Projecting before subtraction changes which difference is tested.
current = {("9801", 1)}
assert enrolled_pairs - current == {("9801", 2), ("9802", 1)}
assert project(enrolled_pairs - current, 0) == {("9801",), ("9802",)}
assert project(enrolled_pairs, 0) - project(current, 0) == {("9802",)}
print("Chapter 2 relational model: examples and all calculable practice results passed.")
