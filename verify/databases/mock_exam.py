"""Check the database mock exam's rubrics, SQL and computed solutions."""

from contextlib import closing
from itertools import permutations
from pathlib import Path
import re
import sqlite3

from ch03_sql_queries import create_fixture, read_checked_sql, rejected, rows
from ch06_relational_design_theory import (
    closure, fds, highest_nf, is_minimal, keys, lossless, minimal_cover, preserves, project, synthesize,
)
from ch08_recovery import classify, recover
from ch09_concurrency import Locks, precedence, replay, schedule, serial_order


ROOT = Path(__file__).resolve().parents[2]


def check_scoring(path):
    text = path.read_text(encoding="utf-8")
    questions = list(re.finditer(r"^### (\d+)\..*?（(\d+) 分）$", text, re.M))
    assert [int(q[1]) for q in questions] == list(range(1, 18))
    totals = [int(q[2]) for q in questions]
    assert (sum(totals[:8]), sum(totals[8:12]), sum(totals[12:])) == (16, 20, 64)
    assert sum(totals) == 100
    ends = [question.start() for question in questions[1:]] + [len(text)]
    for question, end in zip(questions, ends, strict=True):
        body = text[question.end() : end]
        assert body.count('??? success "解答与评分"') == 1
        assert sum(map(int, re.findall(r"^    - (\d+) 分 · ", body, re.M))) == int(question[2]), question[1]


def check_question_13_data(path, db):
    question = path.read_text(encoding="utf-8").split("### 13.", 1)[1].split('??? success', 1)[0]
    credit_rows = re.findall(r"^\| (\d+) \| ([\d、]+) \|$", question, re.M)
    credits = sorted((cno, int(credit)) for credit, codes in credit_rows for cno in codes.split("、"))
    assert credits == rows(db, "SELECT cno,credit FROM Course ORDER BY cno")

    students = re.findall(r"^\| (\d{6}) \| ([^|]+?) \| ([\d、—]+) \| (\d+|NULL|—) \|$", question, re.M)
    assert [(sno, dept) for sno, dept, _, _ in students] == rows(db, "SELECT sno,dept FROM Student ORDER BY sno")
    for sno, _, codes, grade in students:
        selected = [] if codes == "—" else codes.split("、")
        assert [(cno,) for cno in sorted(selected)] == rows(db, "SELECT cno FROM SC WHERE sno=? ORDER BY cno", (sno,))
        grade_row = [] if grade == "—" else [(None if grade == "NULL" else int(grade),)]
        assert grade_row == rows(db, "SELECT grade FROM SC WHERE sno=? AND cno='005'", (sno,))


def check_division(path, db, query):
    text = path.read_text(encoding="utf-8")
    answer = text.split("### 13.", 1)[1].split("### 14.", 1)[0].split('??? success', 1)[1]
    trace = re.findall(r"^    \| (\d{6}) \| ([\d、]+) \| (是|否，缺 [\d、]+) \|$", answer, re.M)
    candidates = [sno for sno, in rows(db, "SELECT DISTINCT sno FROM SC ORDER BY sno")]
    required = {cno for cno, in rows(db, "SELECT cno FROM Course WHERE credit>=4")}
    assert required == {"001", "002", "003", "004"}
    assert [sno for sno, _, _ in trace] == candidates
    covered = []
    for sno, codes, result in trace:
        image = {cno for cno, in rows(db, "SELECT cno FROM SC WHERE sno=?", (sno,))}
        assert set(codes.split("、")) == image
        missing = required - image
        if missing:
            assert result == "否，缺 " + "、".join(sorted(missing))
        else:
            assert result == "是"
            covered.append((sno,))
    assert rows(db, query) == covered == [("202601",)]
    db.execute("SAVEPOINT empty_divisor")
    db.execute("UPDATE Course SET credit=3")
    assert rows(db, query) == rows(db, "SELECT sno FROM Student ORDER BY sno")
    db.execute("ROLLBACK TO empty_divisor")
    db.execute("RELEASE empty_divisor")


def check_sql(path):
    # Use the same schema, constraints, and rows as the chapter's live examples.
    chapter_sql = read_checked_sql(ROOT / "docs/databases/ch03-sql.md")
    queries = read_checked_sql(path)
    assert set(queries) == {"assistant_view", "dept_counts", "all_credits", "improve_grades"}
    with closing(create_fixture(chapter_sql)) as db:
        check_question_13_data(path, db)
        assert rows(db, "SELECT COUNT(*),COUNT(grade) FROM SC WHERE cno='005'") == [(6, 5)]
        assert rows(db, """SELECT sno FROM SC WHERE cno='005'
                           EXCEPT SELECT sno FROM SC WHERE cno='006' ORDER BY sno""") == [
            ("200101",), ("200103",), ("200104",), ("200105",), ("200106",),
        ]
        assert rows(db, queries["dept_counts"]) == [("信息院", 3, 2, 2), ("数学", 2, 2, 2), ("计算机", 2, 2, 1)]
        db.execute(queries["assistant_view"])
        columns = [column[1].lower() for column in rows(db, "PRAGMA table_info(AssistantStudents)")]
        assert columns == ["sno", "sname"]
        assert rows(db, "SELECT * FROM AssistantStudents ORDER BY sno") == rows(
            db, "SELECT sno,sname FROM Student WHERE dept='计算机' ORDER BY sno"
        )
        check_division(path, db, queries["all_credits"])
        assert db.execute(queries["improve_grades"]).rowcount == 2
        assert rows(db, "SELECT sno,grade FROM SC WHERE cno='005' ORDER BY sno") == [
            ("200101", 92), ("200103", 83), ("200104", 90), ("200105", None), ("200106", 90), ("202601", 96),
        ]


def check_integrity():
    for mode in ("RESTRICT", "CASCADE", "SET NULL"):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript(f"""
                PRAGMA foreign_keys=ON;
                CREATE TABLE Student(Sno TEXT PRIMARY KEY);
                CREATE TABLE SC(
                    Sno TEXT NOT NULL REFERENCES Student(Sno) ON DELETE {mode},
                    Cno TEXT NOT NULL,
                    Grade INTEGER,
                    PRIMARY KEY(Sno,Cno)
                );
                INSERT INTO Student VALUES('s1'),('s2');
                INSERT INTO SC VALUES('s1','c1',90),('s2','c1',NULL);
            """)
            delete = "DELETE FROM Student WHERE Sno='s1'"
            if mode == "CASCADE":
                db.execute(delete)
                assert rows(db, "SELECT Sno FROM SC") == [("s2",)]
            else:
                rejected(db, delete, "FOREIGN KEY" if mode == "RESTRICT" else "NOT NULL")
                assert rows(db, "SELECT Sno FROM SC ORDER BY Sno") == [("s1",), ("s2",)]

    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE Department(Dno TEXT PRIMARY KEY, Dname TEXT);
            CREATE TABLE Course(Cno TEXT PRIMARY KEY, Cname TEXT, Dno TEXT NOT NULL REFERENCES Department(Dno));
            CREATE TABLE Student(Sno TEXT PRIMARY KEY, Name TEXT);
            CREATE TABLE Enrollment(
                Sno TEXT NOT NULL REFERENCES Student(Sno), Cno TEXT NOT NULL REFERENCES Course(Cno),
                Grade INTEGER, PRIMARY KEY(Sno,Cno)
            );
            INSERT INTO Department VALUES('d','示例系');
            INSERT INTO Course VALUES('c1','第一课','d'),('c2','第二课','d');
            INSERT INTO Student VALUES('s1','甲'),('s2','乙');
            INSERT INTO Enrollment VALUES('s1','c1',NULL),('s1','c2',90),('s2','c1',92);
        """)
        rejected(db, "INSERT INTO Course VALUES('c3','第三课',NULL)", "NOT NULL")
        rejected(db, "INSERT INTO Enrollment VALUES('s1','c1',92)", "UNIQUE")
        rejected(db, "INSERT INTO Enrollment VALUES('s3','c1',92)", "FOREIGN KEY")
        rejected(db, "INSERT INTO Enrollment VALUES('s2','c3',92)", "FOREIGN KEY")
        assert rows(db, "SELECT Grade FROM Enrollment WHERE Sno='s1' AND Cno='c1'") == [(None,)]


def check_decomposition():
    universe = "ABCDEG"
    dependencies = fds("A>B", "B>C", "CD>E", "A>C")
    left = set().union(*(lhs for lhs, _ in dependencies))
    right = set().union(*(rhs for _, rhs in dependencies))
    assert (left - right, right - left, left & right, set(universe) - (left | right)) == (
        set("AD"), {"E"}, set("BC"), {"G"},
    )
    assert closure("A", dependencies) == set("ABC") and closure("AD", dependencies) == set("ABCDE")
    candidate = (left - right) | (set(universe) - (left | right))
    assert closure(candidate, dependencies) == set(universe)
    assert closure("C", dependencies) == {"C"} and closure("D", dependencies) == {"D"}
    assert keys(universe, dependencies) == {frozenset(candidate)} == {frozenset("ADG")}
    assert highest_nf(universe, dependencies) == "1NF"
    answer_cover = minimal_cover(dependencies)
    assert answer_cover == fds("A>B", "B>C", "CD>E") and is_minimal(answer_cover)
    parts = synthesize(universe, dependencies, frozenset(candidate))
    assert parts == set(map(frozenset, ("AB", "BC", "CDE", "ADG")))
    assert lossless(universe, parts, dependencies) and preserves(parts, dependencies)
    assert all(highest_nf(part, project(part, dependencies)) == "BCNF" for part in parts)


def check_recovery():
    events = [
        ("begin", "1"), ("write", "1", "A", 12), ("commit", "1"),
        ("begin", "2"), ("write", "2", "B", 21), ("write", "2", "B", 24),
        ("begin", "3"), ("write", "3", "C", 11), ("commit", "3"),
    ]
    undo, redo = classify(events)[-1]
    assert undo == {"2"} and redo == {"1", "3"}
    initial = {"A": 10, "B": 20, "C": 8}
    _, _, expected, _ = recover(initial, events)
    after_crash = {"A": 10, "B": 24, "C": 8}
    snapshot = initial.copy()
    journal = []
    for lsn, (operation, tid, *args) in enumerate(events, 1):
        if operation == "write":
            item, value = args
            journal.append((lsn, tid, item, snapshot[item], value))
            snapshot[item] = value
    trace, order = [tuple(after_crash.values())], []
    for phase, transitions, allowed in (("UNDO", reversed(journal), undo), ("REDO", journal, redo)):
        for lsn, tid, item, old, new in transitions:
            if tid in allowed:
                after_crash[item] = old if phase == "UNDO" else new
                trace.append(tuple(after_crash.values()))
                order.append(lsn)
    assert order == [6, 5, 2, 8]
    assert trace == [(10, 24, 8), (10, 21, 8), (10, 20, 8), (12, 20, 8), (12, 20, 11)]
    assert after_crash == expected


def check_schedules():
    operations = schedule("r1A r2B w1A r3A w2B w3B")
    actions = {
        ("1", "A"): lambda local: local["A"] + 1,
        ("2", "B"): lambda local: 2 * local["B"],
        ("3", "B"): lambda local: local["A"] + 1,
    }
    final, reads, states = replay({"A": 4, "B": 10}, operations, actions)
    assert reads == [("1", "A", 4), ("2", "B", 10), ("3", "A", 5)]
    assert states[-2] == {"A": 5, "B": 20} and final == {"A": 5, "B": 6}
    edges = precedence(operations)
    assert edges == {("1", "3"), ("2", "3")}
    orders = {order for order in permutations("123") if all(order.index(a) < order.index(b) for a, b in edges)}
    assert orders == {tuple("123"), tuple("213")}
    locks = Locks()
    assert not locks.request("1", "A", "S") and not locks.request("2", "B", "S")
    assert locks.request("1", "B", "X") == {"2"} and locks.request("2", "A", "X") == {"1"}
    assert locks.wait_edges() == {("1", "2"), ("2", "1")}
    assert serial_order("12", locks.wait_edges()) is None


if __name__ == "__main__":
    path = ROOT / "docs/databases/mock-exam.md"
    if not path.exists():
        path = ROOT / "work/drafts/databases/mock-exam.md"
    check_scoring(path)
    check_sql(path)
    check_integrity()
    check_decomposition()
    check_recovery()
    check_schedules()
    print("DB mock checks passed: 17 questions, 100 points, executed SQL, recovery and schedules")
