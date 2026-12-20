"""Check chapter 7 derivations, relation mappings, and worked SQL results."""

import sqlite3
from collections import Counter
from itertools import product
from math import isclose

from ch06_relational_design_theory import closure, fds, minimal_cover


def check_conceptual_model():
    # Read the order-flow example and the two participation diagrams.
    available = [5 - reserved for reserved in (0, 3)]
    assert available == [5, 2]
    assert [max(0, 12 - count) for count in available] == [7, 10]
    for lower, upper, role in [(1, 1, "1:n"), (0, 1, "1:n"), (1, 2, "m:n")]:
        legal = [count for count in range(4) if lower <= count <= upper]
        assert (0 in legal) == (lower == 0)
        assert ("m:n" if 2 in legal else "1:n") == role
        assert 3 not in legal
    double = [("S1", "T1"), ("S1", "T2"), ("S2", "T1")]
    assert len(double) == len(set(double))
    assert max(Counter(s for s, _ in double).values()) == max(Counter(t for _, t in double).values()) == 2

    # The p.50–51 integration in Q3 and the p.37 checks in Q4.
    fields = set()
    counts = []
    for view in [
        {"学号", "姓名", "性别", "平均成绩"},
        {"学号", "姓名", "出生日期", "所在系", "年级"},
        {"学号", "姓名", "政治面貌"},
    ]:
        fields.update(view)
        counts.append(len(fields))
    assert counts == [4, 7, 8]
    assert not 1 <= 0 <= 6 and not 0 <= 41 <= 40
    # The p.52 F−Fm example, with Z=part, M=material and P=price.
    dependencies = fds("Z>M", "M>P", "Z>P")
    minimal = minimal_cover(dependencies)
    assert minimal == fds("Z>M", "M>P")
    assert closure("Z", minimal) == frozenset("ZMP")

    # p.37: include students/courses with no match when checking lower bounds.
    original = [("S1", "C1"), ("S1", "C2"), ("S2", "C1")]
    for pairs, student_counts, course_counts, valid in (
        (original, [2, 1], [2, 1, 0], True),
        (original[:-1], [2, 0], [1, 1, 0], False),
    ):
        students = Counter(student for student, _ in pairs)
        courses = Counter(course for _, course in pairs)
        actual = [students[s] for s in ("S1", "S2")]
        assert actual == student_counts and all(1 <= n <= 6 for n in actual) == valid
        actual = [courses[c] for c in ("C1", "C2", "C3")]
        assert actual == course_counts and all(0 <= n <= 40 for n in actual)
    assert sorted(original, key=lambda pair: pair[1]) == [original[0], original[2], original[1]]

    # Advisor participation: both variants allow one advisor to have many students.
    advisors = [("S1", "T1"), ("S2", "T1")]
    by_student = Counter(student for student, _ in advisors)
    by_teacher = Counter(teacher for _, teacher in advisors)
    assert by_teacher["T1"] == 2 and by_teacher["T2"] == 0
    for lower, expected in [(1, ["S3"]), (0, [])]:
        assert [s for s in ("S1", "S2", "S3") if not lower <= by_student[s] <= 1] == expected


def material_usage(factors):
    amounts = [count * per_part for count, per_part in factors]
    return amounts, sum(amounts)


def check_clustered_reads():
    records = list(product(["S1", "S2"], ["C1", "C2"]))
    block_count = []
    for key in (0, 1):
        layout = sorted(records, key=lambda record: record[key])
        blocks = [{i // 2 for i, item in enumerate(layout) if item[column] == value}
                  for column, value in [(1, "C1"), (0, "S1")]]
        block_count.append(tuple(map(len, blocks)))
    assert block_count == [(2, 1), (1, 2)]
    for c, s, expected in [(7, 3, [17, 13]), (3, 7, [13, 17])]:
        assert [c * a + s * b for a, b in block_count] == expected
def check_mapping_examples():
    # Example 7.3 and Q6.
    assert material_usage([(2, 5), (3, 4)]) == ([10, 12], 22)
    assert material_usage([(3, 4), (1, 5)]) == ([12, 5], 17)
    # Q7: the join of binary projections adds a tuple not in the ternary relation.
    truth = {("T1", "C1", "B1"), ("T1", "C2", "B2"), ("T2", "C1", "B2")}
    tc = {(teacher, course) for teacher, course, _ in truth}
    tb = {(teacher, book) for teacher, _, book in truth}
    cb = {(course, book) for _, course, book in truth}
    rejoined = {
        (teacher, course, book)
        for teacher, course, book in product(*[sorted(set(column)) for column in zip(*truth)])
        if (teacher, course) in tc and (teacher, book) in tb and (course, book) in cb
    }
    assert rejoined - truth == {("T1", "C1", "B2")}


def rejects(db, sql, parameters=()):
    try:
        with db:
            db.execute(sql, parameters)
    except sqlite3.IntegrityError:
        return
    raise AssertionError("expected a constraint violation")


def check_identifiers():
    # Physical constraints distinguish one-to-one, one-to-many and many-to-many.
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE Teacher (id TEXT PRIMARY KEY);
            CREATE TABLE Class (id TEXT PRIMARY KEY, head TEXT NOT NULL UNIQUE REFERENCES Teacher);
            CREATE TABLE Student (id TEXT PRIMARY KEY, class TEXT NOT NULL REFERENCES Class);
            CREATE TABLE Course (id TEXT PRIMARY KEY);
            CREATE TABLE SC (s TEXT REFERENCES Student, c TEXT REFERENCES Course, grade INTEGER,
                             PRIMARY KEY(s,c));
            INSERT INTO Teacher VALUES('T1');
            INSERT INTO Class VALUES('B1','T1');
            INSERT INTO Student VALUES('S1','B1'),('S2','B1');
            INSERT INTO Course VALUES('C1'),('C2'),('C3');
            INSERT INTO SC VALUES('S1','C1',80),('S1','C2',90),('S2','C1',75);
            CREATE TABLE EnrollmentHistory(s TEXT, c TEXT, term TEXT, PRIMARY KEY(s,c,term));
            INSERT INTO EnrollmentHistory VALUES('S1','C1','秋'),('S1','C1','春');
            CREATE TABLE Assignment (c TEXT REFERENCES Course, number INTEGER, due TEXT,
                                     PRIMARY KEY(c,number));
            CREATE TABLE Mark (s TEXT, c TEXT, number INTEGER, grade INTEGER,
                               PRIMARY KEY(s,c,number), FOREIGN KEY(s,c) REFERENCES SC,
                               FOREIGN KEY(c,number) REFERENCES Assignment);
            INSERT INTO Assignment VALUES('C1',1,'d1'),('C1',2,'d2');
            CREATE TABLE Department(id TEXT PRIMARY KEY, manager INTEGER UNIQUE NOT NULL
                                    REFERENCES Employee DEFERRABLE INITIALLY DEFERRED);
            CREATE TABLE Employee(id INTEGER PRIMARY KEY, dept TEXT NOT NULL REFERENCES Department);
            BEGIN;
            INSERT INTO Department VALUES('D1',101);
            INSERT INTO Employee VALUES(101,'D1'),(102,'D1');
            COMMIT;
        """)
        assert db.execute("SELECT id FROM Student WHERE class='B1' ORDER BY id").fetchall() == [
            ("S1",), ("S2",)
        ]
        with db:
            db.execute("INSERT INTO Teacher VALUES ('T2')")
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        idle = "SELECT id FROM Teacher EXCEPT SELECT head FROM Class"
        assert db.execute(idle).fetchall() == [("T2",)]
        rejects(db, "INSERT INTO Student VALUES('S3','B9')")
        rejects(db, "INSERT INTO Class VALUES('B2','T1')")
        rejects(db, "INSERT INTO Class VALUES('B2',NULL)")
        rejects(db, "INSERT INTO Class VALUES('B2','T9')")
        rejects(db, "INSERT INTO SC VALUES('S1','C1',90)")
        assert db.execute("SELECT grade FROM SC WHERE s='S1' ORDER BY c").fetchall() == [(80,), (90,)]
        assert db.execute("SELECT grade FROM SC WHERE c='C1' ORDER BY s").fetchall() == [(80,), (75,)]
        assert db.execute("SELECT grade FROM SC WHERE s='S1' AND c='C1'").fetchall() == [(80,)]
        assert db.execute("SELECT count(*) FROM EnrollmentHistory WHERE s='S1' AND c='C1'").fetchone() == (2,)
        rejects(db, "INSERT INTO EnrollmentHistory VALUES('S1','C1','秋')")
        assert db.execute("SELECT due FROM Assignment WHERE number=1").fetchall() == [("d1",)]
        with db:
            db.execute("INSERT INTO Mark VALUES('S1','C1',1,85),('S1','C1',2,92)")
        assert db.execute("SELECT grade FROM Mark WHERE s='S1' AND c='C1' ORDER BY number").fetchall() == [
            (85,), (92,)
        ]
        rejects(db, "INSERT INTO Mark VALUES('S1','C1',2,95)")
        rejects(db, "INSERT INTO Mark VALUES('S1','C1',3,95)")
        assert db.execute("""SELECT e.id, d.manager FROM Employee e
                             JOIN Department d ON e.dept=d.id ORDER BY e.id""").fetchall() == [
            (101, 101), (102, 101)
        ]
        rejects(db, "INSERT INTO Department VALUES('D2',101)")
    db.close()


def check_sql_and_constraints():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE Account (ANO TEXT PRIMARY KEY, CustName TEXT);
            CREATE TABLE Deposit (ANO TEXT REFERENCES Account, Mount INTEGER, Date TEXT);
            INSERT INTO Account VALUES('A1','李斌');
            INSERT INTO Deposit VALUES('A1',100,'d1'),('A1',-30,'d2');

            CREATE TABLE Student (SNO TEXT PRIMARY KEY, SName TEXT);
            CREATE TABLE Course (CNO TEXT PRIMARY KEY, CName TEXT, Credit INTEGER);
            CREATE TABLE SC (SNO TEXT REFERENCES Student, CNO TEXT REFERENCES Course,
                             Grade INTEGER, PRIMARY KEY(SNO,CNO));
            INSERT INTO Student VALUES('S1','李斌');
            INSERT INTO Course VALUES('C1','数据库',2), ('C2','编译原理',4);
            INSERT INTO SC VALUES('S1','C1',80),('S1','C2',90);

            CREATE TABLE Employee (id INTEGER PRIMARY KEY);
            CREATE TABLE Relative (employee INTEGER REFERENCES Employee, name TEXT,
                                   relation TEXT, PRIMARY KEY(employee,name));
            INSERT INTO Employee VALUES(101),(102);
            INSERT INTO Relative VALUES(101,'小李','家属'),(102,'小李','家属');

            CREATE TABLE Dept (
              name TEXT PRIMARY KEY, leader TEXT NOT NULL,
              FOREIGN KEY (name,leader) REFERENCES Doctor(dept,id) DEFERRABLE INITIALLY DEFERRED
            );
            CREATE TABLE Doctor (id TEXT PRIMARY KEY, dept TEXT NOT NULL REFERENCES Dept,
                                 UNIQUE(dept,id));
            CREATE TABLE Patient (
              id TEXT PRIMARY KEY, main TEXT NOT NULL,
              FOREIGN KEY (id,main) REFERENCES Care(patient,doctor) DEFERRABLE INITIALLY DEFERRED
            );
            CREATE TABLE Care (patient TEXT NOT NULL REFERENCES Patient,
                               doctor TEXT NOT NULL REFERENCES Doctor, PRIMARY KEY(patient,doctor));
        """)
        # Example 7.6 and Q10.
        balance = """SELECT SUM(Mount) FROM Account JOIN Deposit USING(ANO)
                     WHERE CustName='李斌'"""
        assert db.execute(balance).fetchone() == (70,)
        db.execute("INSERT INTO Deposit VALUES('A1',10,'d3')")
        assert db.execute(balance).fetchone() == (80,)
        weighted = db.execute("""
            SELECT SUM(Grade*Credit), SUM(Credit), 1.0*SUM(Grade*Credit)/SUM(Credit)
            FROM Student JOIN SC USING(SNO) JOIN Course USING(CNO) GROUP BY SNO,SName
        """).fetchone()
        assert weighted[:2] == (520, 6) and isclose(weighted[2], 86 + 2 / 3)
        assert db.execute("""SELECT Grade*Credit, Credit FROM SC JOIN Course USING(CNO)
                             WHERE CNO='C1'""").fetchone() == (160, 2)
        original = db.execute("""
            SELECT SName, Course.CName, Grade
            FROM Student JOIN SC USING(SNO) JOIN Course USING(CNO)
            WHERE SName='李斌' AND Course.CName='数据库'
        """).fetchall()
        db.execute("ALTER TABLE SC ADD COLUMN CName TEXT")
        db.execute("UPDATE SC SET CName=(SELECT CName FROM Course WHERE Course.CNO=SC.CNO)")
        optimized = db.execute("""
            SELECT SName, SC.CName, Grade FROM Student JOIN SC USING(SNO)
            WHERE SName='李斌' AND SC.CName='数据库'
        """).fetchall()
        assert optimized == original == [("李斌", "数据库", 80)]
        assert 40000 * 20 == 800000 and 40000 * 20 * 20 == 16000000
        db.commit()

        # p.65 and Q5: weak rows vary by owner, not within the same owner.
        assert db.execute("SELECT employee,name FROM Relative ORDER BY employee").fetchall() == [
            (101, "小李"), (102, "小李"),
        ]
        rejects(db, "INSERT INTO Relative VALUES(101,'小李','另一位')")
        rejects(db, "INSERT INTO Relative VALUES(103,'某人','家属')")

        # Example 7.9 and Q12: director is a member of the same department;
        # the designated main doctor also occurs in this patient's care relation.
        with db:
            db.execute("INSERT INTO Dept VALUES('D1','a'),('D2','c')")
            db.execute("INSERT INTO Doctor VALUES('a','D1'),('b','D1'),('c','D2')")
            db.execute("INSERT INTO Patient VALUES('p','a')")
            db.execute("INSERT INTO Care VALUES('p','a'),('p','b')")
        rejects(db, "UPDATE Dept SET leader='c' WHERE name='D1'")
        rejects(db, "UPDATE Patient SET main='c' WHERE id='p'")
        with db:
            db.execute("UPDATE Patient SET main='b' WHERE id='p'")
        assert db.execute("SELECT main FROM Patient WHERE id='p'").fetchone() == ("b",)
    finally:
        db.close()


if __name__ == "__main__":
    check_conceptual_model()
    check_clustered_reads()
    check_mapping_examples()
    check_identifiers()
    check_sql_and_constraints()
    print("DB-07: integration, keys, material totals, and SQLite design checks passed")
