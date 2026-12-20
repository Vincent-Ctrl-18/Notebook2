"""Execute the integrity and trigger examples in independent SQLite databases."""

from bisect import bisect_right
from contextlib import closing
import sqlite3


def db_open():
    db = sqlite3.connect(":memory:")
    db.executescript("PRAGMA foreign_keys=ON; PRAGMA recursive_triggers=ON;")
    return db


def rows(db, statement, params=()):
    return db.execute(statement, params).fetchall()


def fails(db, statement, params=()):
    try:
        db.execute(statement, params)
    except sqlite3.IntegrityError:
        return
    raise AssertionError(f"Write accepted unexpectedly: {statement}")


# 5.0 and 5.1: distinguish a duplicate pair, a bad reference and an out-of-range mark.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE Student(Sno TEXT PRIMARY KEY);
        CREATE TABLE Course(Cno TEXT PRIMARY KEY);
        CREATE TABLE SC(Sno TEXT NOT NULL REFERENCES Student(Sno), Cno TEXT NOT NULL REFERENCES Course(Cno),
                        Grade INT NOT NULL CHECK (Grade BETWEEN 0 AND 100), PRIMARY KEY(Sno,Cno));
        INSERT INTO Student VALUES ('230001'),('230002');
        INSERT INTO Course VALUES ('1'),('2');
        INSERT INTO SC VALUES ('230001','1',90);
    """)
    for new_pair, error in [(("1", 95), "UNIQUE"), (("9", 95), "FOREIGN KEY"), (("2", 120), "CHECK")]:
        try:
            db.execute("INSERT INTO SC VALUES ('230001',?,?)", new_pair)
        except sqlite3.IntegrityError as failure:
            assert error in str(failure)
        else:
            raise AssertionError(f"Expected {error}")
    db.execute("INSERT INTO SC VALUES ('230001','2',95)")
    assert rows(db, "SELECT COUNT(*) FROM SC") == [(2,)]
    db.execute("INSERT INTO SC VALUES ('230002','1',95)")
    db.execute("UPDATE SC SET Grade=80 WHERE Sno='230001' AND Cno='1'")
    assert rows(db, "SELECT Grade FROM SC WHERE Sno='230001' AND Cno='1'") == [(80,)]
    db.executescript("""
        CREATE TABLE TooStrict(Sno TEXT UNIQUE, Cno TEXT UNIQUE);
        INSERT INTO TooStrict VALUES('230001','1');
    """)
    fails(db, "INSERT INTO TooStrict VALUES('230001','2')")
    fails(db, "INSERT INTO TooStrict VALUES('230002','1')")

# Example 5.1 and Q2–Q3: primary key checks and the p.15 B+ tree.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE Student(Sno CHAR(9) PRIMARY KEY NOT NULL, Sname CHAR(20) NOT NULL);
        CREATE TABLE Student2(Sno CHAR(9) NOT NULL, Sname CHAR(20) NOT NULL, PRIMARY KEY(Sno));
        CREATE TABLE SC(Sno CHAR(9) NOT NULL, Cno CHAR(4) NOT NULL,
                        Grade SMALLINT, PRIMARY KEY(Sno,Cno));
        INSERT INTO SC VALUES('230001','1',90),('230001','2',80);
    """)
    fails(db, "INSERT INTO SC VALUES('230001','1',99)")
    fails(db, "INSERT INTO SC VALUES(NULL,'1',90)")
    fails(db, "UPDATE SC SET Cno='1' WHERE Cno='2'")
    db.execute("UPDATE SC SET Grade=95 WHERE Cno='1'")
    assert rows(db, "SELECT Cno,Grade FROM SC ORDER BY Cno") == [("1", 95), ("2", 80)]

bplus = (
    (51,),
    (
        ((12, 30), (((3, 7), ()), ((15, 20, 25), ()), ((30, 41), ()))),
        ((66, 78), (((51, 54, 65), ()), ((68, 69, 71, 76), ()), ((79, 84, 93), ()))),
    ),
)
def locate(tree, key):
    path = []
    keys, children = tree
    while children:
        path.append(keys)
        keys, children = children[bisect_right(keys, key)]
    return (*path, keys), key in keys

assert locate(bplus, 25) == (((51,), (12, 30), (15, 20, 25)), True)
assert locate(bplus, 35) == (((51,), (12, 30), (30, 41)), False)
assert locate(bplus, 30) == (((51,), (12, 30), (30, 41)), True)

assert locate(bplus, 86) == (((51,), (66, 78), (79, 84, 93)), False)
leaves = [leaf[0] for branch in bplus[1] for leaf in branch[1]]
assert [key for keys in leaves for key in keys if 20 <= key <= 41] == [20, 25, 30, 41]

# A course and a term that separately exist may not form an offered pair.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE CL(Cno TEXT,Semester TEXT,PRIMARY KEY(Cno,Semester));
        INSERT INTO CL VALUES ('1','F2026'),('2','F2027');
        CREATE TABLE Selection(Cno TEXT NOT NULL,Semester TEXT NOT NULL,
                               FOREIGN KEY(Cno,Semester) REFERENCES CL(Cno,Semester));
    """)
    for term in ["F2026", "F2027"]:
        assert rows(db, "SELECT 1 FROM CL WHERE Cno='1'") == [(1,)]
        assert rows(db, "SELECT 1 FROM CL WHERE Semester=?", (term,)) == [(1,)]
    db.execute("INSERT INTO Selection VALUES('1','F2026')")
    fails(db, "INSERT INTO Selection VALUES('1','F2027')")
    assert rows(db, "SELECT * FROM Selection") == [("1", "F2026")]
# Examples 5.2–5.3 and Q4–Q6.
def sc_database(policy):
    db = db_open()
    db.executescript(f"""
        CREATE TABLE Student(Sno TEXT PRIMARY KEY NOT NULL);
        CREATE TABLE Course(Cno TEXT PRIMARY KEY NOT NULL);
        CREATE TABLE SC(
            Sno TEXT NOT NULL, Cno TEXT NOT NULL, Grade INTEGER,
            PRIMARY KEY(Sno,Cno),
            FOREIGN KEY(Sno) REFERENCES Student(Sno) ON DELETE {policy} ON UPDATE {policy},
            FOREIGN KEY(Cno) REFERENCES Course(Cno) ON DELETE NO ACTION ON UPDATE CASCADE
        );
        INSERT INTO Student VALUES('230001'),('230002');
        INSERT INTO Course VALUES('1'),('2'),('3'),('4');
        INSERT INTO SC VALUES('230001','1',90),('230001','2',80),('230001','3',75),('230001','4',86);
    """)
    return db


for policy in ("NO ACTION", "RESTRICT", "SET NULL"):
    with closing(sc_database(policy)) as db:
        fails(db, "DELETE FROM Student WHERE Sno='230001'")
        fails(db, "UPDATE Student SET Sno='230123' WHERE Sno='230001'")
        assert rows(db, "SELECT Sno FROM Student ORDER BY Sno") == [("230001",), ("230002",)]
        assert rows(db, "SELECT COUNT(*) FROM SC WHERE Sno='230001'") == [(4,)]

with closing(sc_database("CASCADE")) as db:
    fails(db, "UPDATE Student SET Sno='230002' WHERE Sno='230001'")
    assert rows(db, "SELECT COUNT(*) FROM SC WHERE Sno='230001'") == [(4,)]
    db.execute("UPDATE Student SET Sno='230123' WHERE Sno='230001'")
    assert rows(db, "SELECT * FROM SC ORDER BY Cno") == [
        ("230123", "1", 90), ("230123", "2", 80), ("230123", "3", 75), ("230123", "4", 86),
    ]
    fails(db, "DELETE FROM Course WHERE Cno='1'")
    db.execute("UPDATE Course SET Cno='5' WHERE Cno='1'")
    assert rows(db, "SELECT Sno,Grade FROM SC WHERE Cno='5'") == [("230123", 90)]
    fails(db, "UPDATE SC SET Sno='x' WHERE Cno='5'")

with closing(sc_database("CASCADE")) as db:
    fails(db, "INSERT INTO SC VALUES('23001','1',90)")
    with db:
        db.execute("INSERT INTO Student VALUES('23001')")
        db.execute("INSERT INTO SC VALUES('23001','1',90)")
    assert rows(db, "SELECT Cno FROM SC WHERE Sno='23001'") == [("1",)]

with closing(sc_database("CASCADE")) as db:
    db.execute("DELETE FROM Student WHERE Sno='230001'")
    assert rows(db, "SELECT * FROM SC") == []
    assert rows(db, "SELECT * FROM Student") == [("230002",)]

for action, exists, expected in (
    ("SET NULL", True, None), ("SET DEFAULT", True, 13), ("SET DEFAULT", False, 12),
):
    with closing(db_open()) as db:
        db.executescript(f"""
            CREATE TABLE Major(id INT PRIMARY KEY);
            CREATE TABLE Stu(id TEXT PRIMARY KEY, dno INT DEFAULT 13 REFERENCES Major(id) ON DELETE {action});
            INSERT INTO Major VALUES(12);
            INSERT INTO Stu VALUES('s1',12),('s2',12);
        """)
        if exists:
            db.executescript("INSERT INTO Major VALUES(13); INSERT INTO Stu VALUES('s3',13);")
            db.execute("DELETE FROM Major WHERE id=12")
            assert rows(db, "SELECT dno FROM Stu WHERE id='s3'") == [(13,)]
        else:
            fails(db, "DELETE FROM Major WHERE id=12")
        assert rows(db, "SELECT dno FROM Stu WHERE id IN ('s1','s2') ORDER BY id") == [(expected,), (expected,)]

# The twelve policy/action pairs in the figure. Each starts in a fresh database.
for strategy in ("RESTRICT", "CASCADE", "SET NULL"):
    for operation, statement in {
        "rename": "UPDATE Student SET Sno='230123' WHERE Sno='230001'",
        "duplicate": "UPDATE Student SET Sno='230002' WHERE Sno='230001'",
        "delete": "DELETE FROM Student WHERE Sno='230001'",
        "unused": "DELETE FROM Student WHERE Sno='230002'",
    }.items():
        with closing(sc_database(strategy)) as db:
            if operation == "unused":
                db.execute(statement)
                expected = {"230001"}
            elif operation == "duplicate" or strategy != "CASCADE":
                fails(db, statement)
                expected = {"230001", "230002"}
            elif operation == "delete":
                db.execute(statement)
                expected = {"230002"}
            else:
                db.execute(statement)
                expected = {"230123", "230002"}
            assert {r[0] for r in rows(db, "SELECT Sno FROM Student")} == expected
            owner = "230123" if "230123" in expected else "230001"
            assert rows(db, "SELECT * FROM SC ORDER BY Cno") == [
                (owner, str(i), grade) for i, grade in enumerate([90, 80, 75, 86], 1) if owner in expected
            ]
            assert len(rows(db, "SELECT * FROM Course")) == 4

# Textbook comparison: one blocked dependency must not leave a partial delete.
for policy, remain in (("CASCADE", (0, 0, 0)), ("NO ACTION", (1, 1, 2))):
    with closing(db_open()) as db:
        db.executescript(f"""
            CREATE TABLE Major(id INT PRIMARY KEY);
            CREATE TABLE Student(sno TEXT PRIMARY KEY, major INT REFERENCES Major(id) ON DELETE CASCADE);
            CREATE TABLE SC(sno TEXT REFERENCES Student(sno) ON DELETE {policy}, cno INT);
            INSERT INTO Major VALUES(12);
            INSERT INTO Student VALUES('甲',12);
            INSERT INTO SC VALUES('甲',1),('甲',2);
        """)
        if policy == "CASCADE":
            db.execute("DELETE FROM Major WHERE id=12")
        else:
            fails(db, "DELETE FROM Major WHERE id=12")
        assert tuple(rows(db, f"SELECT COUNT(*) FROM {table}")[0][0] for table in ("Major","Student","SC")) == remain

# Examples 5.4–5.5 and Q7–Q8.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE DEPT(Deptno NUMERIC(2) PRIMARY KEY,Dname CHAR(9) UNIQUE,Location CHAR(10));
        INSERT INTO DEPT VALUES(10,'信息系','北区');
        CREATE TABLE Grade1(Grade INT NOT NULL CHECK(Grade BETWEEN 0 AND 100));
        CREATE TABLE Grade2(Grade INT CHECK(Grade BETWEEN 0 AND 100));
        CREATE TABLE NameCheck(Sno INT PRIMARY KEY, Sname TEXT NOT NULL, Ssex TEXT CHECK(Ssex IN ('男','女')),
                              CHECK(Ssex='女' OR Sname NOT LIKE 'Ms.%'));
        INSERT INTO Grade1 VALUES(0),(100);
        INSERT INTO Grade2 VALUES(NULL),(100);
        INSERT INTO NameCheck VALUES(1,'Ms.李','女'),(2,'Mr.赵','男'),(3,'Ms.陈',NULL);
        CREATE TABLE Student(
            Sno NUMERIC(6) NOT NULL CONSTRAINT C1 CHECK(Sno BETWEEN 90000 AND 99999),
            Sname CHAR(20) CONSTRAINT C2 NOT NULL,
            Sage NUMERIC(3) CONSTRAINT C3 CHECK(Sage<30),
            Ssex CHAR(2) CONSTRAINT C4 CHECK(Ssex IN ('男','女')),
            CONSTRAINT StudentKey PRIMARY KEY(Sno)
        );
        CREATE TABLE Teacher(
            Eno NUMERIC(4) PRIMARY KEY,Ename CHAR(10),Job CHAR(8),
            Sal NUMERIC(7,2),Deduct NUMERIC(7,2),Deptno NUMERIC(2),
            CONSTRAINT EMPFKey FOREIGN KEY(Deptno) REFERENCES DEPT(Deptno),
            CONSTRAINT C1 CHECK(Sal+Deduct>=3000)
        );
        INSERT INTO Teacher(Eno,Sal,Deduct,Deptno) VALUES(1,2600,400,10);
        CREATE TABLE StudentNew(
            Sno INT PRIMARY KEY CONSTRAINT C1 CHECK(Sno BETWEEN 900000 AND 999999),
            Sage INT CONSTRAINT C3 CHECK(Sage<40)
        );
        INSERT INTO StudentNew VALUES(900000,35),(900001,39);
    """)
    assert rows(db, "SELECT Grade FROM Grade1 ORDER BY Grade") == [(0,), (100,)]
    fails(db, "INSERT INTO DEPT VALUES(11,'信息系','南区')")
    fails(db, "INSERT INTO Grade1 VALUES(NULL)")
    fails(db, "INSERT INTO Grade1 VALUES(101)")
    fails(db, "INSERT INTO Grade2 VALUES(101)")
    db.execute("INSERT INTO Grade2 VALUES(0)")
    assert rows(db, "SELECT Grade FROM Grade2 WHERE Grade BETWEEN 0 AND 100 ORDER BY Grade") == [(0,), (100,)]
    assert rows(db, "SELECT Grade BETWEEN 0 AND 100 FROM Grade2 WHERE Grade IS NULL") == [(None,)]
    fails(db, "INSERT INTO NameCheck VALUES(4,'Ms.张','男')")
    assert rows(db, "SELECT Sname,Ssex FROM NameCheck ORDER BY Sno") == [
        ("Ms.李", "女"), ("Mr.赵", "男"), ("Ms.陈", None),
    ]
    fails(db, "INSERT INTO Teacher(Eno,Sal,Deduct,Deptno) VALUES(2,2600,399,10)")
    fails(db, "INSERT INTO Teacher(Eno,Sal,Deduct,Deptno) VALUES(2,2600,400,99)")
    fails(db, "INSERT INTO StudentNew VALUES(900002,40)")
    fails(db, "INSERT INTO StudentNew VALUES(899999,20)")
    fails(db, "INSERT INTO StudentNew VALUES(999999,40)")
    db.execute("INSERT INTO StudentNew VALUES(999999,39)")
    db.execute("INSERT INTO Student VALUES(90000,'甲',29,'女')")
    fails(db, "INSERT INTO Student VALUES(90000,'乙',28,'男')")
    db.execute("INSERT INTO StudentNew VALUES(900003,29)")
    fails(db, "INSERT INTO StudentNew SELECT Sno,Sage FROM Student")

# Example 5.6 and Q9.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE TestDomain(emp_id INTEGER CHECK(emp_id BETWEEN 100 AND 999),emp_name VARCHAR(10));
        INSERT INTO TestDomain VALUES(100,'甲'),(999,'乙');
        CREATE TABLE Course(Cno TEXT PRIMARY KEY,Cname TEXT);
        INSERT INTO Course VALUES('001','数据库'),('008','逻辑'),('009','综合');
        CREATE TABLE SC(Sno INT,Cno TEXT,TERM TEXT,Grade INT,PRIMARY KEY(Sno,Cno,TERM));
    """)
    fails(db, "INSERT INTO TestDomain VALUES(99,'甲')")
    fails(db, "INSERT INTO TestDomain VALUES(1000,'甲')")
    for cno, term, count in (("001", "F2024", 60), ("008", "F2023", 40), ("008", "F2024", 30)):
        db.executemany("INSERT INTO SC VALUES(?,?,?,85)", [(sno, cno, term) for sno in range(1, count+1)])
    by_course = "SELECT Cno,COUNT(*) FROM SC GROUP BY Cno HAVING COUNT(*)>60 ORDER BY Cno"
    by_term = "SELECT Cno,TERM,COUNT(*) FROM SC GROUP BY Cno,TERM HAVING COUNT(*)>60 ORDER BY Cno,TERM"
    db_students = "SELECT COUNT(*) FROM Course JOIN SC ON Course.Cno=SC.Cno WHERE Course.Cname='数据库'"
    assert rows(db, db_students) == [(60,)]
    assert rows(db, by_course) == [("008", 70)]
    assert rows(db, by_term) == []
    db.execute("INSERT INTO SC VALUES(61,'001','F2024',90)")
    assert rows(db, db_students) == [(61,)]
    assert rows(db, by_course) == [("001", 61), ("008", 70)]
    assert rows(db, by_term) == [("001", "F2024", 61)]
    for term, count in (("F2023", 55), ("F2024", 15)):
        db.executemany("INSERT INTO SC VALUES(?,'009',?,85)", [(sno, term) for sno in range(1, count+1)])
    assert rows(db, "SELECT TERM,COUNT(*) FROM SC WHERE Cno='009' GROUP BY TERM ORDER BY TERM") == [
        ("F2023", 55), ("F2024", 15),
    ]
    assert ("009", 70) in rows(db, by_course)

# Example 5.7 and Q11.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE CL(cno TEXT,semester TEXT,"limit" INT,PRIMARY KEY(cno,semester));
        CREATE TABLE TS(
            sno TEXT NOT NULL,cno TEXT NOT NULL,semester TEXT NOT NULL,grade INT,
            PRIMARY KEY(sno,cno,semester),FOREIGN KEY(cno,semester) REFERENCES CL(cno,semester)
        );
        INSERT INTO CL VALUES('1','F2026',2),('1','F2027',1);
        INSERT INTO TS VALUES('s1','1','F2026',90);
        CREATE TRIGGER CountCheck BEFORE INSERT ON TS FOR EACH ROW
        WHEN (SELECT COUNT(sno) FROM TS WHERE cno=NEW.cno AND semester=NEW.semester)
          >= (SELECT "limit" FROM CL WHERE cno=NEW.cno AND semester=NEW.semester)
        BEGIN SELECT RAISE(ABORT,'capacity reached'); END;
    """)
    fails(db, "INSERT INTO TS VALUES('s2','1','F2026',88),('s3','1','F2026',87)")
    assert rows(db, "SELECT COUNT(*) FROM TS") == [(1,)]
    db.execute("INSERT INTO TS VALUES('s2','1','F2026',88)")
    fails(db, "INSERT INTO TS VALUES('s3','1','F2026',87)")
    db.execute("INSERT INTO TS VALUES('s3','1','F2027',87)")
    assert rows(db, "SELECT semester,COUNT(*) FROM TS GROUP BY semester ORDER BY semester") == [
        ("F2026", 2), ("F2027", 1),
    ]
    # An INSERT trigger cannot detect a transfer by UPDATE.
    fails(db, "INSERT INTO TS VALUES('s3','1','F2026',87)")
    db.execute("UPDATE TS SET semester='F2026' WHERE sno='s3'")
    assert rows(db, "SELECT COUNT(*) FROM TS WHERE cno='1' AND semester='F2026'") == [(3,)]

    # 5.7a. Reuse the actual trigger; change only timing and the comparison.
    trigger = db.execute("SELECT sql FROM sqlite_master WHERE name='CountCheck'").fetchone()[0]
    db.execute("DELETE FROM TS WHERE sno<>'s1'")
    for timing, comparison, admits_second in [("BEFORE", ">=", True), ("AFTER", ">=", False), ("AFTER", ">", True)]:
        db.execute("DROP TRIGGER CountCheck")
        db.execute(trigger.replace("BEFORE INSERT", timing + " INSERT").replace(">=", comparison))
        new = "INSERT INTO TS VALUES(?,'1','F2026',88)"
        if admits_second:
            db.execute(new, ("s2",))
            fails(db, new, ("s3",))
        else:
            fails(db, new, ("s2",))
        assert rows(db, "SELECT sno FROM TS ORDER BY sno") == ([("s1",), ("s2",)] if admits_second else [("s1",)])
        db.execute("DELETE FROM TS WHERE sno='s2'")
# Example 5.8.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE Teacher(Eno TEXT PRIMARY KEY,Job TEXT,Sal INT);
        CREATE TRIGGER Teacher_Sal_Insert AFTER INSERT ON Teacher
        WHEN NEW.Job='教授' AND NEW.Sal<4000
        BEGIN UPDATE Teacher SET Sal=4000 WHERE Eno=NEW.Eno; END;
        CREATE TRIGGER Teacher_Sal_Update AFTER UPDATE OF Job,Sal ON Teacher
        WHEN NEW.Job='教授' AND NEW.Sal<4000
        BEGIN UPDATE Teacher SET Sal=4000 WHERE Eno=NEW.Eno; END;
        INSERT INTO Teacher VALUES('t1','教授',3500),('t2','讲师',3500);
    """)
    assert rows(db, "SELECT Sal FROM Teacher ORDER BY Eno") == [(4000,), (3500,)]
    db.execute("UPDATE Teacher SET Sal=3900 WHERE Eno='t1'")
    assert rows(db, "SELECT Sal FROM Teacher WHERE Eno='t1'") == [(4000,)]
    db.execute("DROP TRIGGER Teacher_Sal_Update")

# Example 5.9 and Q10, Q12.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE SC(Sno TEXT,Cno TEXT,Grade INT,PRIMARY KEY(Sno,Cno));
        INSERT INTO SC VALUES('s1','1',80);
        CREATE TRIGGER Trig_grade AFTER UPDATE OF Grade ON SC
        FOR EACH ROW WHEN OLD.Grade>NEW.Grade
        BEGIN UPDATE SC SET Grade=OLD.Grade WHERE Sno=NEW.Sno AND Cno=NEW.Cno; END;
        UPDATE SC SET Grade=75;
    """)
    assert rows(db, "SELECT Grade FROM SC") == [(80,)]

with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE SC(Sno TEXT,Cno TEXT,Grade INT,PRIMARY KEY(Sno,Cno));
        CREATE TABLE SC_U(Sno TEXT,Cno TEXT,OldGrade INT,NewGrade INT);
        CREATE TRIGGER SC_T AFTER UPDATE OF Grade ON SC
        FOR EACH ROW WHEN 10*NEW.Grade>=11*OLD.Grade
        BEGIN INSERT INTO SC_U VALUES(OLD.Sno,OLD.Cno,OLD.Grade,NEW.Grade); END;
    """)
    for index, (old, new) in enumerate(((80,87),(80,88),(80,95),(90,98),(90,99),(90,100),(0,0)), 1):
        db.execute("INSERT INTO SC VALUES(?,'1',?)", (str(index), old))
        db.execute("UPDATE SC SET Grade=? WHERE Sno=?", (new, str(index)))
    assert rows(db, "SELECT Sno,OldGrade,NewGrade FROM SC_U ORDER BY Sno") == [
        ("2", 80, 88), ("3", 80, 95), ("5", 90, 99), ("6", 90, 100), ("7", 0, 0),
    ]
    db.executescript("""
        CREATE TABLE Hit(n INT);
        CREATE TRIGGER EachRow AFTER UPDATE OF Grade ON SC
        FOR EACH ROW BEGIN INSERT INTO Hit VALUES(1); END;
        UPDATE SC SET Grade=Grade WHERE Sno IN ('1','2','3','4','5');
        UPDATE SC SET Grade=Grade WHERE Sno='no such row';
    """)
    assert rows(db, "SELECT COUNT(*) FROM Hit") == [(5,)]
    db.execute("DELETE FROM Hit")
    db.execute("DELETE FROM SC_U")
    db.executemany("INSERT INTO SC VALUES(?,'2',?)", [("甲", 70), ("乙", 80), ("丙", 90)])
    assert db.execute("UPDATE SC SET Grade=Grade+8 WHERE Cno='2'").rowcount == 3
    assert rows(db, "SELECT COUNT(*) FROM Hit") == [(3,)]
    assert rows(db, "SELECT Sno,Grade FROM SC WHERE Cno='2' ORDER BY Grade") == [("甲",78),("乙",88),("丙",98)]
    assert rows(db, "SELECT Sno,OldGrade,NewGrade FROM SC_U ORDER BY OldGrade") == [("甲",70,78),("乙",80,88)]

# Q15. Log every invocation as well as the rows that meet the condition.
with closing(sc_database("RESTRICT")) as db:
    db.executescript("""
        CREATE TABLE Calls(course, previous, current_value);
        CREATE TABLE Crossed(course);
        CREATE TABLE LargeChange(course);
        CREATE TRIGGER Adjust AFTER UPDATE ON SC BEGIN
          INSERT INTO Calls VALUES(OLD.Cno,OLD.Grade,NEW.Grade);
          INSERT INTO Crossed SELECT OLD.Cno WHERE OLD.Grade < 80 AND NEW.Grade >= 80;
          INSERT INTO LargeChange SELECT OLD.Cno WHERE NEW.Grade - OLD.Grade > 5;
        END;
        UPDATE SC SET Grade=Grade+5 WHERE Grade<85;
    """)
    assert rows(db, "SELECT Grade FROM SC ORDER BY Cno") == [(90,), (85,), (80,), (86,)]
    assert rows(db, "SELECT * FROM Calls ORDER BY course") == [("2", 80, 85), ("3", 75, 80)]
    assert rows(db, "SELECT * FROM Crossed") == [("3",)]
    assert not rows(db, "SELECT * FROM LargeChange")

# Example 5.10 and Q13.
with closing(db_open()) as db:
    db.executescript("""
        CREATE TABLE DEPT(dno INT PRIMARY KEY,dname TEXT);
        CREATE TABLE EMP(eno TEXT PRIMARY KEY,ename TEXT,esex TEXT,salary INT,dno INT REFERENCES DEPT(dno));
        INSERT INTO DEPT VALUES(10,'信息部');
        INSERT INTO EMP VALUES('11111111','甲','女',5000,10),('22222222','乙','男',6000,10);
        CREATE VIEW WorksIn(eno,dname) AS
        SELECT e.eno,d.dname FROM EMP AS e JOIN DEPT AS d ON e.dno=d.dno;
        CREATE TRIGGER WorksInTrigi INSTEAD OF DELETE ON WorksIn
        FOR EACH ROW BEGIN UPDATE EMP SET dno=NULL WHERE eno=OLD.eno; END;
    """)
    assert rows(db, "SELECT * FROM WorksIn ORDER BY eno") == [("11111111", "信息部"), ("22222222", "信息部")]
    db.execute("DELETE FROM WorksIn WHERE eno='11111111'")
    assert rows(db, "SELECT eno,dno FROM EMP ORDER BY eno") == [("11111111", None), ("22222222", 10)]
    assert rows(db, "SELECT * FROM DEPT") == [(10, "信息部")]
    assert rows(db, "SELECT * FROM WorksIn") == [("22222222", "信息部")]

print("Chapter 5 integrity: keys, constraints, counterexamples, triggers and view replacement passed.")
