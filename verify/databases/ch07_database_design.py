"""Check chapter 7 derivations, relation mappings, and worked SQL results."""

import sqlite3
from itertools import product
from math import isclose

from ch06_relational_design_theory import closure, fds, minimal_cover


def check_conceptual_model():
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


def material_usage(factors):
    amounts = [count * per_part for count, per_part in factors]
    return amounts, sum(amounts)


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
    check_mapping_examples()
    check_sql_and_constraints()
    print("DB-07: integration, keys, material totals, and SQLite design checks passed")
