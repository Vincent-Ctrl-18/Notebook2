"""Execute the examples and practice answers in SQL chapter 3, lower part."""

import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def connection():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    return db


def query(db, statement, parameters=()):
    return db.execute(statement, parameters).fetchall()


def rejects(db, statement, expected_error):
    try:
        db.execute(statement)
    except expected_error:
        return
    raise AssertionError(f"Unexpectedly accepted: {statement}")


def student_book(*, cascade=False):
    db = connection()
    rule = "ON DELETE CASCADE" if cascade else ""
    db.executescript(f"""
        CREATE TABLE Student (
            sno TEXT PRIMARY KEY, sname TEXT NOT NULL, age INTEGER, sex TEXT,
            dept TEXT DEFAULT '待定'
        );
        CREATE TABLE Course (cno TEXT PRIMARY KEY, cname TEXT NOT NULL);
        CREATE TABLE SC (
            sno TEXT NOT NULL REFERENCES Student(sno),
            cno TEXT NOT NULL REFERENCES Course(cno) {rule},
            grade REAL,
            PRIMARY KEY (sno,cno)
        );
        CREATE TABLE st1_grade (gno TEXT PRIMARY KEY, name TEXT, avg REAL);
    """)
    db.executemany("INSERT INTO Student VALUES(?,?,?,?,?)", [
        ("200101", "左彼", 20, "男", "信息系"),
        ("200102", "周敏", 19, "女", "信息系"),
        ("200103", "李青", 21, "男", "数学系"),
        ("200104", "王宁", 22, "女", "信息院"),
    ])
    db.executemany("INSERT INTO Course VALUES(?,?)", [
        ("001", "数据库"), ("008", "逻辑"), ("1", "程序设计"), ("009", "数据实训")
    ])
    db.executemany("INSERT INTO SC VALUES(?,?,?)", [
        ("200101", "001", 83), ("200101", "008", 70), ("200101", "1", 89),
        ("200102", "001", 95), ("200102", "008", 90), ("200102", "1", 94),
        ("200103", "008", 80), ("200103", "1", 92), ("200104", "008", 80), ("200104", "1", 88),
    ])
    db.commit()
    return db


INSERT_GROUPS = """
    INSERT INTO st1_grade (gno, name, avg)
    SELECT s.sno, s.sname, AVG(sc.grade)
    FROM Student AS s JOIN SC AS sc ON sc.sno = s.sno
    GROUP BY s.sno, s.sname
    HAVING AVG(sc.grade) >= ?
"""

# Examples 3.14–3.16 and questions 1–4.
with closing(student_book()) as db:
    db.execute("INSERT INTO Student (sname, sno) VALUES ('陈一', '200511')")
    assert query(db, "SELECT sno,sname,age,sex,dept FROM Student WHERE sno='200511'") == [
        ("200511", "陈一", None, None, "待定"),
    ]
    db.execute("INSERT INTO Student (sname,sno,dept) VALUES ('陈二','200512',NULL)")
    assert query(db, "SELECT dept FROM Student WHERE sno='200512'") == [(None,)]

with closing(student_book()) as db:
    assert query(db, "SELECT sno,cno FROM SC WHERE sno='200101' ORDER BY cno") == [
        ("200101", "001"), ("200101", "008"), ("200101", "1"),
    ]
    assert query(db, "SELECT sno,cno FROM SC WHERE cno='001' ORDER BY sno") == [
        ("200101", "001"), ("200102", "001"),
    ]
    assert query(db, "SELECT * FROM SC WHERE sno='200101' AND cno='001'") == [("200101", "001", 83)]
    assert query(db, """
        SELECT sno, cno, grade AS 旧成绩, grade * 1.05 AS 新成绩
        FROM SC
        WHERE cno = '008'
          AND grade < (SELECT AVG(grade) FROM SC WHERE cno = '008')
    """) == [("200101", "008", 70, 73.5)]
    assert query(db, "SELECT grade FROM SC WHERE sno='200101' AND cno='008'") == [(70,)]
    db.execute("DELETE FROM SC WHERE sno='200101' AND cno='001'")
    assert query(db, "SELECT sname FROM Student WHERE sno='200101'") == [("左彼",)]
    assert query(db, "SELECT cname FROM Course WHERE cno='001'") == [("数据库",)]

with closing(student_book()) as db:
    db.execute("""
        INSERT INTO Student (sno, sname, age, sex, dept)
        VALUES ('200510', '王雪', 20, '女', '英语系')
    """)
    assert query(db, "SELECT * FROM Student WHERE sno='200510'") == [("200510", "王雪", 20, "女", "英语系")]
    assert query(db, "SELECT COUNT(*) FROM Student") == [(5,)]
    db.execute(INSERT_GROUPS, (90,))
    assert query(db, "SELECT * FROM st1_grade ORDER BY gno") == [("200102", "周敏", 93)]
    db.execute("INSERT INTO Student (sno,sname) VALUES ('200511','陈一')")
    assert query(db, "SELECT age,sex,dept FROM Student WHERE sno='200511'") == [(None, None, "待定")]
    rejects(db, "INSERT INTO Student(sno) VALUES ('200512')", sqlite3.IntegrityError)

with closing(student_book()) as db:
    db.execute(INSERT_GROUPS, (85,))
    assert query(db, "SELECT * FROM st1_grade ORDER BY gno") == [("200102", "周敏", 93), ("200103", "李青", 86)]

with closing(student_book()) as db:
    modified = db.execute("""
        UPDATE SC SET grade = 0
        WHERE cno = '001' AND sno = (SELECT sno FROM Student WHERE sname = '左彼')
    """)
    assert modified.rowcount == 1 and query(db, "SELECT grade FROM SC WHERE sno='200101' AND cno='001'") == [(0,)]
    assert query(db, "SELECT AVG(grade) FROM SC WHERE cno='008'") == [(80,)]
    modified = db.execute("""
        UPDATE SC SET grade = grade * 1.05
        WHERE cno='008' AND grade < (SELECT AVG(grade) FROM SC WHERE cno='008')
    """)
    assert modified.rowcount == 1
    assert query(db, "SELECT sno,grade FROM SC WHERE cno='008' ORDER BY sno") == [
        ("200101", 73.5), ("200102", 90), ("200103", 80), ("200104", 80),
    ]
    assert query(db, "SELECT grade FROM SC WHERE sno='200101' AND cno='1'") == [(89,)]

# 3.15a. The second execution reads the updated average.
with closing(student_book()) as db:
    adjust = """UPDATE SC SET grade=grade*1.05
                WHERE cno='008' AND grade < (SELECT AVG(grade) FROM SC WHERE cno='008')"""
    for mean, size, values in [
        (80, 1, [73.5, 90, 80, 80]),
        (80.875, 3, [77.175, 90, 84, 84]),
    ]:
        assert query(db, "SELECT AVG(grade) FROM SC WHERE cno='008'") == [(mean,)]
        assert db.execute(adjust).rowcount == size
        scores = query(db, "SELECT grade FROM SC WHERE cno='008' ORDER BY sno")
        assert all(math.isclose(r[0], expected) for r, expected in zip(scores, values, strict=True))
with closing(student_book()) as db:
    modified = db.execute("""
        UPDATE SC SET grade = grade * 1.05
        WHERE cno='008' AND grade <= (SELECT AVG(grade) FROM SC WHERE cno='008')
    """)
    assert modified.rowcount == 3
    assert query(db, "SELECT sno,grade FROM SC WHERE cno='008' ORDER BY sno") == [
        ("200101", 73.5), ("200102", 90), ("200103", 84), ("200104", 84),
    ]

DELETE_FEW = """
    DELETE FROM Course WHERE cno IN (
        SELECT cno FROM SC GROUP BY cno HAVING COUNT(*) < 10
    )
"""
with closing(student_book()) as db:
    assert query(db, "SELECT cno,COUNT(*) FROM SC GROUP BY cno ORDER BY cno") == [
        ("001", 2), ("008", 4), ("1", 4),
    ]
    assert query(db, """
        SELECT c.cno FROM Course AS c LEFT JOIN SC AS sc ON sc.cno = c.cno
        GROUP BY c.cno HAVING COUNT(sc.sno) < 10 ORDER BY c.cno
    """) == [("001",), ("008",), ("009",), ("1",)]
    rejects(db, DELETE_FEW, sqlite3.IntegrityError)
    assert query(db, "SELECT COUNT(*) FROM Course") == [(4,)]
    modified = db.execute("DELETE FROM Course WHERE NOT EXISTS (SELECT 1 FROM SC WHERE SC.cno = Course.cno)")
    assert modified.rowcount == 1
    assert query(db, "SELECT cno FROM Course ORDER BY cno") == [("001",), ("008",), ("1",)]

with closing(student_book(cascade=True)) as db:
    assert query(db, """
        SELECT COUNT(*),COUNT(sc.sno) FROM Course c LEFT JOIN SC sc ON sc.cno=c.cno
        WHERE c.cno='009' GROUP BY c.cno
    """) == [(1, 0)]
    assert db.execute("""
        DELETE FROM Course WHERE cno IN (
            SELECT c.cno FROM Course AS c LEFT JOIN SC AS sc ON sc.cno = c.cno
            GROUP BY c.cno HAVING COUNT(sc.sno) < 10
        )
    """).rowcount == 4
    assert query(db, "SELECT * FROM Course") == query(db, "SELECT * FROM SC") == []

with closing(student_book(cascade=True)) as db:
    assert db.execute(DELETE_FEW).rowcount == 3
    assert query(db, "SELECT cno FROM Course") == [("009",)]
    assert query(db, "SELECT * FROM SC") == []
    db.execute("DELETE FROM Course")
    assert query(db, "SELECT COUNT(*) FROM Course") == [(0,)]
    db.execute("DROP TABLE Course")
    rejects(db, "SELECT * FROM Course", sqlite3.OperationalError)

# Grade correction, missing mark or withdrawal. Q12 and Q13.
for action, expected in [
    ("", (3, 3, 242 / 3)),
    ("UPDATE SC SET grade=0", (3, 3, 53)),
    ("UPDATE SC SET grade=NULL", (3, 2, 79.5)),
    ("DELETE FROM SC", (2, 2, 79.5)),
]:
    with closing(student_book()) as db:
        condition = " WHERE sno='200101' AND cno='001'"
        if action:
            db.execute(action + condition)
        assert query(db, "SELECT COUNT(*),COUNT(grade),AVG(grade) FROM SC WHERE sno='200101'") == [expected]
        fetched = db.execute("SELECT sno,grade FROM SC" + condition)
        if expected[:2] == (3, 2):
            assert [fetched.fetchone(), fetched.fetchone()] == [("200101", None), None]
        if expected[:2] == (2, 2):
            assert fetched.fetchone() is None

# Q14: a second insert would conflict with the existing primary key.
with closing(student_book()) as db:
    db.execute(INSERT_GROUPS, (90,))
    db.execute("CREATE VIEW StudentMean(sno, gavg) AS SELECT sno,AVG(grade) FROM SC GROUP BY sno")
    db.execute("UPDATE SC SET grade=88 WHERE sno='200103' AND cno='008'")
    assert query(db, "SELECT * FROM StudentMean WHERE gavg>=90 ORDER BY sno") == [
        ("200102", 93), ("200103", 90)
    ]
    assert query(db, "SELECT gno FROM st1_grade") == [("200102",)]
    rejects(db, INSERT_GROUPS.replace("?", "90"), sqlite3.IntegrityError)
    assert sum((97, 92, 96)) == sum((95, 96, 94)) == 285

# Examples 3.17–3.18 and questions 5–7.
with closing(student_book()) as db:
    db.execute(INSERT_GROUPS, (90,))
    db.execute("CREATE VIEW StudentMean(sno, gavg) AS SELECT sno,AVG(grade) FROM SC GROUP BY sno")
    through_view = "SELECT sno,gavg FROM StudentMean WHERE sno='200102'"
    through_table = "SELECT gno,avg FROM st1_grade WHERE gno='200102'"
    assert query(db, through_view) == query(db, through_table) == [("200102", 93)]
    db.execute("UPDATE SC SET grade=96 WHERE sno='200102' AND cno='008'")
    assert query(db, through_view) == [("200102", 95)]
    assert query(db, through_table) == [("200102", 93)]

with closing(student_book()) as db:
    db.executescript("""
        CREATE TABLE st1 (sno TEXT PRIMARY KEY, sname TEXT);
        CREATE TABLE st2 (sno TEXT PRIMARY KEY, sex TEXT, age INTEGER, dept TEXT, degree TEXT);
        INSERT INTO st1 VALUES ('200101','左彼');
        INSERT INTO st2 VALUES ('200101','男',20,'信息系','学士');
        CREATE VIEW st_view AS
        SELECT st1.sno, st1.sname, st2.sex, st2.age, st2.dept, st2.degree
        FROM st1 JOIN st2 ON st1.sno = st2.sno;
        CREATE VIEW IS_S1(sno, sname, grade) AS
        SELECT s.sno, s.sname, sc.grade
        FROM Student AS s JOIN SC AS sc ON s.sno = sc.sno
        WHERE s.dept = '信息系' AND sc.cno = '1';
        CREATE VIEW IS_S2 AS
        SELECT sno, sname, grade FROM IS_S1 WHERE grade >= 90;
        CREATE VIEW BT_S(sno, sname, sbirth) AS
        SELECT sno, sname, 2026 - age FROM Student;
        CREATE VIEW S_G(sno, gavg) AS
        SELECT sno, AVG(grade) FROM SC GROUP BY sno;
        CREATE VIEW D_Student AS
        SELECT sno, sname, age FROM Student WHERE dept='信息院';
    """)
    assert query(db, "SELECT sno,sname,sex,age,dept,degree FROM st_view") == [
        ("200101", "左彼", "男", 20, "信息系", "学士"),
    ]
    assert query(db, "SELECT * FROM IS_S1 ORDER BY sno") == [("200101", "左彼", 89), ("200102", "周敏", 94)]
    assert query(db, "SELECT * FROM IS_S2") == [("200102", "周敏", 94)]
    assert query(db, "SELECT sbirth FROM BT_S ORDER BY sno") == [(2006,), (2007,), (2005,), (2004,)]
    actual = [avg for _, avg in query(db, "SELECT sno,gavg FROM S_G ORDER BY sno")]
    assert len(actual) == 4 and all(math.isclose(found, expected)
                                    for found, expected in zip(actual, (242 / 3, 93, 86, 84), strict=True))
    assert query(db, "SELECT * FROM D_Student") == [("200104", "王宁", 22)]
    db.execute("INSERT INTO Student (sno,sname,age) VALUES ('200511','陈一',20)")
    assert query(db, "SELECT * FROM Student WHERE sno='200511'") == [("200511", "陈一", 20, None, "待定")]
    assert query(db, "SELECT * FROM D_Student WHERE sno='200511'") == []
    assert query(db, "SELECT sno,gavg FROM S_G WHERE gavg>=90") == query(
        db, "SELECT sno,AVG(grade) AS gavg FROM SC GROUP BY sno HAVING AVG(grade)>=90"
    ) == [("200102", 93)]
    rejects(db, "SELECT sno,AVG(grade) FROM SC WHERE AVG(grade)>=90 GROUP BY sno", sqlite3.OperationalError)
    for cno, grade in (("008", 88), ("1", 100)):
        db.execute("SAVEPOINT try_correction")
        db.execute("UPDATE SC SET grade=? WHERE sno='200103' AND cno=?", (grade, cno))
        assert query(db, "SELECT SUM(grade) FROM SC WHERE sno='200103'") == [(180,)]
        assert query(db, "SELECT gavg FROM S_G WHERE sno='200103'") == [(90,)]
        db.execute("ROLLBACK TO try_correction")
        db.execute("RELEASE try_correction")
    assert query(db, "SELECT sno,gavg FROM S_G WHERE gavg > 84 ORDER BY sno") == [
        ("200102", 93), ("200103", 86),
    ]
    rejects(db, "UPDATE BT_S SET sbirth=2010 WHERE sno='200101'", sqlite3.OperationalError)
    rejects(db, "UPDATE S_G SET gavg=100 WHERE sno='200101'", sqlite3.OperationalError)
    for grade, dept, expected in [(89, "信息系", [("周敏", 89)]), (94, "数学系", [])]:
        db.execute("UPDATE SC SET grade=? WHERE sno='200102' AND cno='1'", (grade,))
        db.execute("UPDATE Student SET dept=? WHERE sno='200102'", (dept,))
        assert query(db, "SELECT grade FROM SC WHERE sno='200102' AND cno='1'") == [(grade,)]
        assert query(db, "SELECT sname,grade FROM IS_S1 WHERE sno='200102'") == expected
        assert query(db, "SELECT sname,grade FROM IS_S2 WHERE sno='200102'") == []
    db.execute("DROP VIEW IS_S2")
    db.execute("DROP VIEW IS_S1")
    assert query(db, "SELECT COUNT(*) FROM SC") == [(10,)]

# Example 3.19, p.156–160 query snippets and questions 8–9.
with closing(connection()) as db:
    db.execute("CREATE TABLE SC(Sno TEXT, Cno TEXT, Semester TEXT, Grade TEXT)")
    db.executemany("INSERT INTO SC VALUES(?,?,?,?)", [
        ("1111111111", "CS315", "F2022", "A"), ("1111111111", "CS315", "F2023", "B"),
        ("1111111111", "CS306", "F2023", "A"), ("2222222222", "CS315", "F2023", "B"),
        ("5555555555", "CS315", "F2024", "B"), ("6666666666", "CS305", "F2025", "A"),
    ])
    chapter = Path(__file__).resolve().parents[2] / "docs/databases/ch03b-sql-updates-views.md"
    yobo_block = re.search(
        r"^ +\x60{3}sql \{ #sql-yobo \}\n(.+?)^ +\x60{3}$", chapter.read_text(encoding="utf8"), re.S | re.M,
    )
    assert yobo_block, "Missing YOBO query in the chapter"
    yobo = yobo_block[1]
    result = db.execute(yobo, {"HCno": "CS315", "HSemester": "F2023"})
    assert [result.fetchone(), result.fetchone(), result.fetchone()] == [
        ("1111111111", "B"), ("2222222222", "B"), None
    ]
    result.close()
    result = db.execute(yobo, {"HCno": "CS315", "HSemester": "F2024"})
    assert [result.fetchone(), result.fetchone()] == [("5555555555", "B"), None]

    result.close()
    result = db.execute(yobo, {"HCno": "CS315", "HSemester": "F2025"})
    assert result.fetchone() is None
    result.close()

    empty_class = " FROM SC WHERE Cno='CS315' AND Semester='F2025'"
    aggregate = db.execute("SELECT COUNT(*)" + empty_class)
    assert (aggregate.fetchone(), aggregate.fetchone()) == ((0,), None)
    grouped = db.execute("SELECT Cno, COUNT(*)" + empty_class + " GROUP BY Cno")
    assert grouped.fetchone() is None
with closing(student_book()) as db:
    assert query(db, "SELECT sno,cno,grade FROM SC WHERE sno=:st_no ORDER BY cno", {"st_no": "200102"}) == [
        ("200102", "001", 95), ("200102", "008", 90), ("200102", "1", 94)
    ]
    dynamic = "SELECT sno,grade FROM SC WHERE cno=:course ORDER BY sno"
    assert query(db, dynamic, {"course": "008"}) == [
        ("200101", 70), ("200102", 90), ("200103", 80), ("200104", 80),
    ]
    assert query(db, """
        SELECT sno,grade FROM SC WHERE cno=:course AND grade>=:minimum ORDER BY sno
    """, {"course": "008", "minimum": 90}) == [("200102", 90)]


def spj_book():
    db = connection()
    db.executescript("""
        CREATE TABLE S (SNO TEXT PRIMARY KEY, SNAME TEXT, STATUS INTEGER, CITY TEXT);
        CREATE TABLE P (PNO TEXT PRIMARY KEY, PNAME TEXT, COLOR TEXT, WEIGHT INTEGER);
        CREATE TABLE J (JNO TEXT PRIMARY KEY, JNAME TEXT, CITY TEXT);
        CREATE TABLE SPJ (
            SNO TEXT NOT NULL REFERENCES S(SNO),
            PNO TEXT NOT NULL REFERENCES P(PNO),
            JNO TEXT NOT NULL REFERENCES J(JNO),
            QTY INTEGER, PRIMARY KEY(SNO,PNO,JNO)
        );
    """)
    db.executemany("INSERT INTO S VALUES(?,?,?,?)", [
        ("S1", "精益", 20, "天津"), ("S2", "盛锡", 10, "北京"), ("S3", "东方红", 30, "北京"),
        ("S4", "丰泰盛", 20, "天津"), ("S5", "为民", 30, "上海"),
    ])
    db.executemany("INSERT INTO P VALUES(?,?,?,?)", [
        ("P1", "螺母", "红", 12), ("P2", "螺栓", "绿", 17), ("P3", "螺丝刀", "蓝", 14),
        ("P4", "螺丝刀", "红", 14), ("P5", "凸轮", "蓝", 40), ("P6", "齿轮", "红", 30),
    ])
    db.executemany("INSERT INTO J VALUES(?,?,?)", [
        ("J1", "三建", "北京"), ("J2", "一汽", "长春"), ("J3", "弹簧厂", "天津"),
        ("J4", "造船厂", "天津"), ("J5", "机车厂", "唐山"), ("J6", "无线电厂", "常州"),
        ("J7", "半导体厂", "南京"),
    ])
    db.executemany("INSERT INTO SPJ VALUES(?,?,?,?)", [
        ("S1", "P1", "J1", 200), ("S1", "P1", "J3", 100), ("S1", "P1", "J4", 700), ("S1", "P2", "J2", 100),
        ("S2", "P3", "J1", 400), ("S2", "P3", "J2", 200), ("S2", "P3", "J4", 500), ("S2", "P3", "J5", 400),
        ("S2", "P5", "J1", 400), ("S2", "P5", "J2", 100), ("S3", "P1", "J1", 200), ("S3", "P3", "J1", 200),
        ("S4", "P5", "J1", 100), ("S4", "P6", "J3", 300), ("S4", "P6", "J4", 200), ("S5", "P2", "J4", 100),
        ("S5", "P3", "J1", 200), ("S5", "P6", "J2", 200), ("S5", "P6", "J4", 500),
    ])
    db.commit()
    return db


# p.164 tasks 1–7, plus Q10.
with closing(spj_book()) as db:
    assert query(db, """
        SELECT S.CITY,SPJ.SNO,PNAME,QTY FROM SPJ JOIN S USING(SNO) JOIN P USING(PNO)
        WHERE JNO='J1' AND ((SNO='S1' AND PNO='P1') OR (SNO='S2' AND PNO='P3')) ORDER BY SNO
    """) == [("天津", "S1", "螺母", 200), ("北京", "S2", "螺丝刀", 400)]
    mistaken = query(db, "SELECT DISTINCT JNO FROM SPJ JOIN S USING(SNO) WHERE S.CITY<>'天津'")
    assert ("J1",) in mistaken and ("J6",) not in mistaken
    assert query(db, "SELECT SNAME,CITY FROM S ORDER BY SNO") == [
        ("精益", "天津"), ("盛锡", "北京"), ("东方红", "北京"), ("丰泰盛", "天津"), ("为民", "上海"),
    ]
    assert query(db, "SELECT PNAME,COLOR,WEIGHT FROM P ORDER BY PNO") == [
        ("螺母", "红", 12), ("螺栓", "绿", 17), ("螺丝刀", "蓝", 14), ("螺丝刀", "红", 14),
        ("凸轮", "蓝", 40), ("齿轮", "红", 30),
    ]
    assert query(db, "SELECT DISTINCT JNO FROM SPJ WHERE SNO='S1' ORDER BY JNO") == [
        ("J1",), ("J2",), ("J3",), ("J4",),
    ]
    assert query(db, """
        SELECT p.PNAME, SUM(spj.QTY) AS qty
        FROM SPJ AS spj JOIN P AS p ON spj.PNO = p.PNO
        WHERE spj.JNO = 'J2' GROUP BY p.PNO, p.PNAME ORDER BY p.PNO
    """) == [("螺栓", 100), ("螺丝刀", 200), ("凸轮", 100), ("齿轮", 200)]
    assert query(db, """
        SELECT DISTINCT spj.PNO FROM SPJ AS spj JOIN S AS s ON spj.SNO=s.SNO
        WHERE s.CITY='上海' ORDER BY spj.PNO
    """) == [("P2",), ("P3",), ("P6",)]
    assert query(db, """
        SELECT j.JNAME FROM J AS j WHERE EXISTS (
            SELECT 1 FROM SPJ AS spj JOIN S AS s ON spj.SNO=s.SNO
            WHERE spj.JNO=j.JNO AND s.CITY='上海'
        ) ORDER BY j.JNO
    """) == [("三建",), ("一汽",), ("造船厂",)]
    assert query(db, """
        SELECT j.JNO FROM J AS j WHERE NOT EXISTS (
            SELECT 1 FROM SPJ AS spj JOIN S AS s ON spj.SNO=s.SNO
            WHERE spj.JNO=j.JNO AND s.CITY='天津'
        ) ORDER BY j.JNO
    """) == [("J5",), ("J6",), ("J7",)]
    assert query(db, """
        SELECT PNO,SUM(QTY) AS total FROM SPJ WHERE JNO='J1'
        GROUP BY PNO ORDER BY PNO
    """) == [("P1", 400), ("P3", 800), ("P5", 500)]

# p.164 tasks 8–11 use separate copies of the source tables.
with closing(spj_book()) as db:
    assert db.execute("UPDATE P SET COLOR='蓝' WHERE COLOR='红'").rowcount == 3
    assert query(db, "SELECT COLOR FROM P ORDER BY PNO") == [
        ("蓝",), ("绿",), ("蓝",), ("蓝",), ("蓝",), ("蓝",),
    ]

with closing(spj_book()) as db:
    assert db.execute("""
        UPDATE SPJ SET SNO='S3'
        WHERE SNO='S5' AND JNO='J2' AND PNO='P6'
    """).rowcount == 1
    assert query(db, "SELECT * FROM SPJ WHERE PNO='P6' AND JNO='J2'") == [("S3", "P6", "J2", 200)]
    assert query(db, "SELECT QTY FROM SPJ WHERE SNO='S5' AND PNO='P6' AND JNO='J4'") == [(500,)]

INSERT_SHIPMENT = "INSERT INTO SPJ(SNO,JNO,PNO,QTY) VALUES ('S2','J6','P4',200)"

with closing(spj_book()) as db:
    db.execute("BEGIN")
    assert db.execute("DELETE FROM SPJ WHERE SNO='S2'").rowcount == 6
    assert db.execute("DELETE FROM S WHERE SNO='S2'").rowcount == 1
    db.commit()
    assert query(db, "SELECT COUNT(*) FROM SPJ") == [(13,)]
    assert query(db, "SELECT COUNT(*) FROM S") == [(4,)]
    rejects(db, INSERT_SHIPMENT, sqlite3.IntegrityError)

with closing(spj_book()) as db:
    assert db.execute(INSERT_SHIPMENT).rowcount == 1
    assert query(db, "SELECT * FROM SPJ WHERE SNO='S2' AND JNO='J6'") == [("S2", "P4", "J6", 200)]
    assert query(db, "SELECT COUNT(*) FROM SPJ") == [(20,)]

print("Chapter 3 lower: all SQLite exercises and the eleven SPJ tasks passed.")
