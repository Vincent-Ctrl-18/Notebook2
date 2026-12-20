"""Execute the SQL queries from the written upper chapter in SQLite."""

from pathlib import Path
import re
import sqlite3
import sys


STUDENTS = [
    ("200101", "王迎", "女", 20, "信息院", "湖北"),
    ("202601", "王萧虎", "男", 18, "信息院", "湖北"),
    ("200103", "刘凡", "女", 22, "计算机", "河北"),
    ("200104", "欧阳明", "男", 21, "数学", "湖南"),
    ("200105", "欧阳小明", "女", 21, "计算机", "湖北"),
    ("200106", "王洁", "女", 19, "数学", "河北"),
    ("200107", "张宁", "男", 23, "信息院", "湖北"),
]
COURSES = [
    ("001", "数学", None, 6), ("002", "英语", None, 4), ("003", "高级语言", "001", 4),
    ("004", "数据结构", "003", 4), ("005", "数据库", "004", 3), ("006", "操作系统", "004", 3),
    ("008", "考查课", None, 1), ("2", "专题课", None, 2),
]
GRADES = {
    "200101": {"001": 90, "005": 92, "008": 55},
    "202601": {"001": 88, "002": 95, "003": 90, "004": 94, "005": 96, "006": 92, "008": 58, "2": 95},
    "200103": {"001": 58, "005": 78},
    "200104": {"003": 90, "005": 90, "2": 92},
    "200105": {"005": None},
    "200106": {"005": 85},
}
SLIDE_51 = [
    ("000101", "c1", 90), ("000101", "c2", 85), ("000101", "c3", 80),
    ("010101", "c1", 85), ("010101", "c2", 75), ("020101", "c3", 80),
]
SLIDE_62 = [
    ("200215121", "李勇", "男", 20, "CS"),
    ("200215122", "刘晨", "女", 19, "CS"),
    ("200215123", "王敏", "女", 18, "MA"),
    ("200515125", "张立", "男", 19, "IS"),
]
SLIDE_63 = [
    ("200215121", "1", 92), ("200215121", "2", 85), ("200215121", "3", 88),
    ("200215122", "2", 90), ("200215122", "3", 80),
]

SQL_BLOCKS = re.compile(
    r"^(?P<indent> *)\x60{3}sql \{ #sql-(?P<name>\w+) \}\n"
    r"(?P<body>.*?)^(?P=indent)\x60{3}\s*$",
    flags=re.M | re.S,
)


def read_checked_sql(path):
    raw = path.read_text(encoding="utf-8")
    sequences = [(match["name"], match["body"].strip()) for match in SQL_BLOCKS.finditer(raw)]
    assert len(sequences) == len(dict(sequences))
    assert len(sequences) == len(re.findall(r"^ *\x60{3}sql(?: .*)?$", raw, re.M))
    return dict(sequences)


def rows(database, sql, parameters=()):
    return database.execute(sql, parameters).fetchall()


def rejected(database, sql, message):
    try:
        database.execute(sql)
    except sqlite3.IntegrityError as error:
        assert message in str(error), str(error)
    else:
        raise AssertionError("Expected a constraint failure")


def create_fixture(sql):
    database = sqlite3.connect(":memory:")
    database.execute("PRAGMA foreign_keys=ON")
    database.executescript(sql.pop("ddl"))
    database.executescript(sql.pop("add_drop"))
    assert "addr" not in {column[1] for column in rows(database, "PRAGMA table_info(Student)")}
    database.execute("ALTER TABLE Student ADD COLUMN place CHAR(20)")
    database.executemany("INSERT INTO Student VALUES (?,?,?,?,?,?)", STUDENTS)
    database.executemany("INSERT INTO Course VALUES (?,?,?,?)", COURSES)
    selections = [(sno, cno, grade) for sno, subjects in GRADES.items() for cno, grade in subjects.items()]
    database.executemany("INSERT INTO SC VALUES (?,?,?)", selections)
    database.executescript(sql.pop("index"))
    assert {index[1] for index in rows(database, "PRAGMA index_list(SC)")} >= {"uq_idx1"}
    rejected(database, "CREATE UNIQUE INDEX uq_idx2 ON SC(sno)", "UNIQUE")
    assert "idx_stu_dept_age" not in {index[1] for index in rows(database, "PRAGMA index_list(Student)")}
    rejected(database, "INSERT INTO Student VALUES('x','例','?',20,'系','地')", "CHECK")
    rejected(database, "INSERT INTO SC VALUES('200101','001',60)", "UNIQUE")
    rejected(database, "INSERT INTO SC VALUES('200101','999',60)", "FOREIGN KEY")
    rejected(database, "INSERT INTO SC VALUES('200101','003',110)", "CHECK")
    return database


def check_main_queries(database, sql):
    expected = {
        "first_roster": [("200101", "王迎"), ("200107", "张宁"), ("202601", "王萧虎")],
        "first_scores": [("001", 90), ("005", 92)],
        "count_selections": [(18, 17, 6)],
        "by_student": [
            ("200101", 3, 3, 79), ("200103", 2, 2, 68), ("200104", 3, 3, 272 / 3),
            ("200105", 1, 0, None), ("200106", 1, 1, 85), ("202601", 8, 8, 708 / 8),
        ],
        "course_counts": [
            ("001", 3, 3), ("002", 1, 1), ("003", 2, 2), ("004", 1, 1),
            ("005", 6, 5), ("006", 1, 1), ("008", 2, 2), ("2", 2, 2),
        ],
        "four_courses": [("202601",)],
        "three_high": [("200104", 3), ("202601", 6)],
        "keep_roster": [
            ("王迎", "001", 90), ("王迎", "005", 92), ("刘凡", None, None),
            ("欧阳明", "003", 90), ("欧阳明", "005", 90), ("欧阳明", "2", 92),
            ("欧阳小明", None, None), ("王洁", None, None), ("张宁", None, None),
            ("王萧虎", "002", 95), ("王萧虎", "003", 90), ("王萧虎", "004", 94),
            ("王萧虎", "005", 96), ("王萧虎", "006", 92), ("王萧虎", "2", 95),
        ],
        "topic_class": [("欧阳明",), ("王萧虎",)],
        "place_scores": [
            ("王迎", "001", 90), ("王迎", "005", 92),
            ("王萧虎", "002", 95), ("王萧虎", "003", 90), ("王萧虎", "004", 94),
            ("王萧虎", "005", 96), ("王萧虎", "006", 92), ("王萧虎", "2", 95),
        ],
        "younger_than_some": [("刘凡", 22), ("欧阳明", 21), ("欧阳小明", 21), ("王洁", 19)],
        "projection": [("王萧虎", "202601", "信息院")],
        "birth": [("王萧虎", 2008)],
        "failed": [("200101",), ("200103",), ("202601",)],
        "join_three": [
            ("200101", "王迎", "数学", 90), ("200101", "王迎", "数据库", 92), ("200101", "王迎", "考查课", 55)
        ],
        "indirect_prereq": [("003", None), ("004", "001"), ("005", "003"), ("006", "003")],
        "older_than_wang": [
            ("200103", "刘凡", 22), ("200104", "欧阳明", 21),
            ("200105", "欧阳小明", 21), ("200107", "张宁", 23),
        ],
        "all_passing": [
            ("202601", "王萧虎", 650 / 7), ("200101", "王迎", 91), ("200104", "欧阳明", 272 / 3),
            ("200106", "王洁", 85),
        ],
        "nested_in": [
            ("200101", 92), ("200103", 78), ("200104", 90), ("200105", None), ("200106", 85), ("202601", 96)
        ],
        "top_average": [("200104", 272 / 3)],
        "not_enrolled": [("200107", "张宁")],
        "covers_peer": [("200101", "王迎"), ("202601", "王萧虎")],
        "courses_except": [("200101",), ("200103",)],
        "missing_peer": [("008",)],
        "derived_avg": [("200101", "001", 90, 79), ("200101", "005", 92, 79)],
    }
    for name, expected_result in expected.items():
        assert rows(database, sql[name]) == expected_result, name

    # Trace the same input through different projections and groupings.
    missing = sql["missing_peer"]
    assert rows(database, missing.replace("z.cno = y.cno", "z.cno = y.cno AND z.grade>=60")) == [
        ("001",), ("008",)
    ]
    assert rows(database, missing.replace("y.sno = '200101'", "y.sno = '200101' AND y.grade>=60")) == []
    for expression, empty in (("1", True), ("NULL", True), ("COUNT(*)", False)):
        test = f"SELECT NOT EXISTS (SELECT {expression} FROM SC WHERE sno='200107')"
        assert rows(database, test) == [(empty,)]
    at_least_90 = sql["first_scores"].replace("cno, grade", "sno").split("ORDER BY")[0]
    assert rows(database, at_least_90) == [("200101",)] * 2
    assert rows(database, at_least_90.replace("SELECT sno", "SELECT DISTINCT sno")) == [("200101",)]
    assert rows(database, at_least_90.replace("SELECT sno", "SELECT DISTINCT sno,cno") + " ORDER BY cno") == [
        ("200101", "001"), ("200101", "005"),
    ]
    assert rows(database, "SELECT COUNT(sno),COUNT(grade) FROM SC") == [(18, 17)]
    assert rows(database, "SELECT sno,COUNT(*) FROM SC WHERE grade>=90 GROUP BY sno ORDER BY sno") == [
        ("200101", 2), ("200104", 3), ("202601", 6)
    ]
    assert rows(database, "SELECT sno,cno,grade FROM SC WHERE grade<60 ORDER BY sno") == [
        ("200101", "008", 55), ("200103", "001", 58), ("202601", "008", 58),
    ]
    assert rows(database, "SELECT COUNT(*) FROM SC WHERE sno='200105' AND (grade<60 OR grade>=60)") == [(0,)]
    assert rows(database, "SELECT COUNT(*) FROM SC WHERE sno='200105' AND grade=NULL") == [(0,)]
    assert rows(database, "SELECT COUNT(*) FROM Student WHERE sname NOT LIKE '刘%' OR sname NOT LIKE '王%'") == [(7,)]
    assert rows(database, "SELECT COUNT(*) FROM Student WHERE sname NOT LIKE '刘%' AND sname NOT LIKE '王%'") == [(3,)]

    for predicate, truth, negated in (
        ("cno='005' OR grade>=90", 1, 0),
        ("cno='001' AND grade>=90", 0, 1),
        ("cno='005' AND grade>=90", None, None),
    ):
        status = f"SELECT ({predicate}), NOT ({predicate}) FROM SC WHERE sno='200105' AND cno='005'"
        assert rows(database, status) == [(truth, negated)]
    assert ("欧阳小明", "005", None) in rows(database, sql["or_null"])
    # Left join pads missing matches before applying WHERE.
    joined = sql["keep_roster"]
    filtered = joined.replace("AND sc.grade", "WHERE sc.grade")
    assert rows(database, filtered) == [r for r in expected["keep_roster"] if r[1] is not None]
    all_scores = joined.replace("AND sc.grade >= 90", "")
    assert ("欧阳小明", "005", None) in rows(database, all_scores)
    assert ("张宁", None, None) in rows(database, all_scores)
    cross = all_scores.replace("ON s.sno = sc.sno", "ON 1=1")
    assert len([r for r in rows(database, cross) if r[0] == "张宁"]) == 18
    assert not any(r[0] == "张宁" for r in rows(database, cross.replace("ON 1=1", "ON 1=1 WHERE s.sno=sc.sno")))
    wrong_min = sql["all_passing"].replace("sc.cno<>'008'", "sc.cno<>'008' AND sc.grade>=60")
    assert ("200103", "刘凡", 78) in rows(database, wrong_min)
    assert rows(database, "SELECT age,22<age FROM Student WHERE dept='信息院' ORDER BY sno") == [
        (20, 0), (23, 1), (18, 0),
    ]
    assert rows(database, "SELECT EXISTS(SELECT grade FROM SC WHERE sno='200105')") == [(1,)]
    assert rows(database, """WITH scores(g) AS (VALUES (90),(NULL))
                            SELECT 85 NOT IN (90,NULL),NOT EXISTS(SELECT 1 FROM scores WHERE g=85)""") == [(None, 1)]
    assert len(rows(database, sql["covers_peer"].replace("z.sno=x.sno", "z.sno=y.sno"))) == 7
    assert rows(database, """SELECT s.sname,sc.cno FROM Student s JOIN SC sc ON s.sno=sc.sno
                              WHERE s.sno IN ('202601','200103','200107') AND sc.cno IN ('001','005','008')
                              ORDER BY s.sno,sc.cno""") == [
        ("刘凡", "001"), ("刘凡", "005"), ("王萧虎", "001"), ("王萧虎", "005"), ("王萧虎", "008")
    ]
    for op, ids in {
        "UNION": ["200101", "200103", "202601"],
        "UNION ALL": ["200101", "200103", "202601", "202601"],
        "INTERSECT": ["202601"], "EXCEPT": ["200101", "200103"],
    }.items():
        sql_sets = f"SELECT sno FROM SC WHERE cno='001' {op} SELECT sno FROM SC WHERE cno='002' ORDER BY sno"
        assert rows(database, sql_sets) == [(sno,) for sno in ids]
    assert rows(database, """SELECT sno,cno FROM SC WHERE cno='001'
                              INTERSECT SELECT sno,cno FROM SC WHERE cno='002'""") == []

    # Example 3.11: inspect the innermost predicate for one rejected candidate.
    assert rows(database, """
        SELECT y.cno, NOT EXISTS (
            SELECT 1 FROM SC AS z WHERE z.sno='200103' AND z.cno=y.cno
        )
        FROM SC AS y WHERE y.sno='200101'
        ORDER BY y.cno
    """) == [("001", 0), ("005", 0), ("008", 1)]
    assert rows(database, sql["covers_peer"].replace("'200101'", "'200107'")) == sorted(
        (sno, name) for sno, name, *_ in STUDENTS
    )
    all_courses = sql.pop("covers_peer").replace("FROM SC AS y\n", "FROM Course AS y\n")
    all_courses = all_courses.replace("y.sno='200101'\n              AND NOT EXISTS", "NOT EXISTS")
    # The indentation belongs to the Markdown fence, so normalize before adapting the inner WHERE.
    all_courses = re.sub(r"y\.sno='200101'\s+AND NOT EXISTS", "NOT EXISTS", all_courses)
    assert rows(database, all_courses) == [("202601", "王萧虎")]
    for name in expected.keys() - {"covers_peer", "keep_roster"}:
        sql.pop(name)

    assert rows(database, "SELECT sname FROM Student WHERE sname LIKE '欧阳_'") == [("欧阳明",)]
    assert rows(database, "SELECT sname FROM Student WHERE sname LIKE '_阳%' ORDER BY sno") == [
        ("欧阳明",), ("欧阳小明",)
    ]
    assert rows(database, "SELECT sname FROM Student WHERE sname LIKE '欧阳%' ORDER BY sno") == [
        ("欧阳明",), ("欧阳小明",)
    ]
    database.execute(sql.pop("literal_course"))
    assert rows(database, r"SELECT cname FROM Course WHERE cname LIKE '数据\_%原_' ESCAPE '\'") == [("数据_库原理",)]
    database.execute("DELETE FROM Course WHERE cno='TEST'")
    assert rows(database, "SELECT sname FROM Student WHERE sex='男' ORDER BY age ASC,sno DESC") == [
        ("王萧虎",), ("欧阳明",), ("张宁",)
    ]
    assert rows(database, "SELECT cno FROM Course WHERE cno='2'") == [("2",)]
    assert rows(database, "SELECT credit*18 FROM Course WHERE cno='005'") == [(54,)]
    assert rows(database, "SELECT COUNT(*),AVG(age) FROM Student WHERE sex='女'") == [(4, 20.5)]
    assert rows(database, "SELECT COUNT(DISTINCT sno) FROM SC") == [(6,)]
    assert rows(database, "SELECT MAX(grade),MIN(grade),SUM(grade) FROM SC WHERE cno='001' AND grade>=60") == [
        (90, 88, 178)
    ]
    assert rows(database, "SELECT sno,COUNT(*) FROM SC GROUP BY sno HAVING COUNT(*)>=4") == [("202601", 8)]
    assert rows(database, "SELECT sno,COUNT(*) FROM SC WHERE grade>=90 GROUP BY sno HAVING COUNT(*)>=3 ORDER BY sno") == [
        ("200104", 3), ("202601", 6)
    ]
    assert rows(database, """SELECT s1.sname FROM Student s1, Student s2
                WHERE s1.age>s2.age AND s2.sname='王迎' ORDER BY s1.sno""") == [
        ("刘凡",), ("欧阳明",), ("欧阳小明",), ("张宁",)
    ]
    assert rows(database, """SELECT sname FROM Student s JOIN SC ON s.sno=SC.sno
                WHERE cno='2' AND grade>90 ORDER BY s.sno DESC""") == [("王萧虎",), ("欧阳明",)]
    assert rows(database, """SELECT COUNT(*) FROM Student s JOIN SC ON s.sno=SC.sno
                WHERE place IN ('湖北','河北') AND grade>=90""") == [(8,)]
    assert rows(database, """SELECT sname FROM Student s WHERE dept<>'信息院'
             AND EXISTS (SELECT 1 FROM Student i WHERE i.dept='信息院' AND s.age<i.age) ORDER BY sno""") == [
        ("刘凡",), ("欧阳明",), ("欧阳小明",), ("王洁",)
    ]
    average_age = sum(row[3] for row in STUDENTS) / len(STUDENTS)
    assert rows(database, "SELECT AVG(age) FROM Student") == [(average_age,)]
    assert rows(database, "SELECT sno FROM SC WHERE sno='200105' AND cno='005' AND grade IS NULL") == [("200105",)]
    assert rows(database, """SELECT NOT EXISTS(SELECT 1 FROM SC WHERE sno='200105' AND cno='005')""") == [(0,)]
    database.execute("DELETE FROM Course WHERE cno='2'")
    assert rows(database, "SELECT COUNT(*) FROM SC WHERE cno='2'") == [(0,)]


def check_slide_queries(sql):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE SC(sno TEXT,cno TEXT,grade INTEGER)")
        db.executemany("INSERT INTO SC VALUES (?,?,?)", SLIDE_51)
        assert rows(db, sql.pop("slide51")) == [("000101", 85), ("010101", 80), ("020101", 80)]
        assert rows(db, "SELECT cno,AVG(grade) FROM SC GROUP BY cno ORDER BY cno") == [
            ("c1", 87.5), ("c2", 80), ("c3", 80)
        ]
        assert rows(db, "SELECT sno FROM SC GROUP BY sno HAVING AVG(grade)>88") == []
        assert rows(db, sql.pop("one_high_full_avg")) == [("000101", 85)]
        for key, first in (("cno", "c1"), ("sno", "000101")):
            assert rows(db, f"SELECT {key},AVG(grade) FROM SC WHERE grade>88 GROUP BY {key}") == [(first, 90)]
            assert not rows(db, f"SELECT {key},AVG(grade) FROM SC GROUP BY {key} HAVING AVG(grade)>88")
        db.execute("DELETE FROM SC")
        db.executemany("INSERT INTO SC VALUES (?,?,?)", SLIDE_63)
        db.execute("CREATE TABLE Student(sno TEXT,sname TEXT,sex TEXT,age INTEGER,dept TEXT)")
        db.executemany("INSERT INTO Student VALUES (?,?,?,?,?)", SLIDE_62)
        result = rows(db, sql.pop("left_join"))
        assert result == [
            ("李勇", "1", 92), ("李勇", "2", 85), ("李勇", "3", 88), ("刘晨", "2", 90), ("刘晨", "3", 80),
            ("王敏", None, None), ("张立", None, None)
        ]
        natural = db.execute("SELECT * FROM Student NATURAL JOIN SC")
        assert len(natural.description) == 7 and len(natural.fetchall()) == 5
        inner = db.execute("SELECT * FROM Student JOIN SC ON Student.sno=SC.sno")
        assert len(inner.description) == 8 and len(inner.fetchall()) == 5
        # Same outer tuple, three different populations in the subquery.
        for where, means, names in (
            ("WHERE y.sno=x.sno", [265 / 3, 265 / 3], [("200215121", "1"), ("200215122", "2")]),
            ("WHERE y.cno=x.cno", [87.5, 84], [("200215121", "1"), ("200215121", "3"), ("200215122", "2")]),
            ("", [87, 87], [("200215121", "1"), ("200215121", "3"), ("200215122", "2")]),
        ):
            assert rows(db, f"""SELECT (SELECT AVG(y.grade) FROM SC y {where})
                                FROM SC x WHERE x.sno='200215121' AND x.cno IN ('2','3')
                                ORDER BY x.cno""") == [(avg,) for avg in means]
            assert rows(db, sql["personal_average"].replace("WHERE y.sno=x.sno", where)) == names
        db.execute("SAVEPOINT compare_means")
        db.execute("UPDATE SC SET grade=88 WHERE sno='200215122' AND cno='3'")
        assert rows(db, "SELECT SUM(grade),AVG(grade) FROM SC") == [(443, 88.6)]
        assert rows(db, "SELECT AVG(grade) FROM SC WHERE cno='3'") == [(88,)]
        for clause, allowed in [("WHERE y.cno=x.cno", True), ("", False)]:
            picked = rows(db, sql["personal_average"].replace("WHERE y.sno=x.sno", clause))
            assert (("200215121", "3") in picked) == allowed
        db.execute("ROLLBACK TO compare_means")
        db.execute("RELEASE compare_means")
        assert rows(db, sql.pop("personal_average")) == [("200215121", "1"), ("200215122", "2")]
        assert rows(db, sql.pop("same_department")) == [("200215121", "李勇")]
        on_filter = "SELECT COUNT(*) FROM Student s LEFT JOIN SC ON s.sno=SC.sno AND grade>=90"
        where_filter = "SELECT COUNT(*) FROM Student s LEFT JOIN SC ON s.sno=SC.sno WHERE grade>=90"
        assert rows(db, on_filter) == [(4,)] and rows(db, where_filter) == [(2,)]
        # A student whose only marks are low distinguishes the two queries.
        or_null = sql.pop("or_null")
        on_grade = sql.pop("keep_roster")
        before = [("李勇", "1", 92), ("刘晨", "2", 90), ("王敏", None, None), ("张立", None, None)]
        assert rows(db, on_grade) == rows(db, or_null) == before
        assert db.execute("UPDATE SC SET grade=89 WHERE sno='200215122' AND cno='2'").rowcount == 1
        assert rows(db, "SELECT cno,grade FROM SC WHERE sno='200215122' ORDER BY cno") == [("2", 89), ("3", 80)]
        assert rows(db, on_grade) == [before[0], ("刘晨", None, None), *before[2:]]
        assert rows(db, or_null) == [before[0], *before[2:]]
        assert rows(db, on_filter) == [(4,)] and rows(db, where_filter) == [(1,)]
        db.executescript("""
            CREATE TABLE R(w,x,y);
            CREATE TABLE S(x,y,z);
            INSERT INTO R VALUES ('a','b','c'),('b','b','f'),('c','a','d');
            INSERT INTO S VALUES ('b','c','d'),('b','c','e'),('a','d','b'),('e','f','g');
        """)
        full = rows(db, "SELECT * FROM R FULL OUTER JOIN S USING(x,y)")
        matches = {("a", "b", "c", "d"), ("a", "b", "c", "e"), ("c", "a", "d", "b")}
        assert set(full) == matches | {("b", "b", "f", None), (None, "e", "f", "g")}

        db.execute("""CREATE TABLE Flight(airline,"from","to",depart,arrive)""")
        seed = [("A", "B"), ("B", "C"), ("C", "D"), ("A", "C")]
        db.executemany('INSERT INTO Flight("from","to") VALUES (?,?)', seed)
        reach = sql.pop("reach")
        results = set(rows(db, reach))
        assert results == set(seed) | {("A", "D"), ("B", "D")}
        db.execute('INSERT INTO Flight("from","to") VALUES ("D","E")')
        assert set(rows(db, reach)) - results == {("D", "E"), ("A", "E"), ("B", "E"), ("C", "E")}


def check_self_test_values():
    assert 7 - 2 == 5  # NUMERIC(7,2) reserves two of seven digits for the fractional part.
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE Grade(score)")
        db.executemany("INSERT INTO Grade VALUES (?)", [(90,), (None,), (90,)])
        assert rows(db, "SELECT COUNT(*),COUNT(score),COUNT(DISTINCT score),AVG(score) FROM Grade") == [(3, 2, 1, 90)]
        db.executescript("CREATE TABLE Ages(age); INSERT INTO Ages VALUES(18),(20),(NULL)")
        universal = "SELECT 23 WHERE NOT EXISTS (SELECT 1 FROM Ages WHERE age IS NULL OR 23<=age)"
        assert rows(db, universal) == []
        db.execute("DELETE FROM Ages")
        assert rows(db, universal) == [(23,)]
        db.executescript("CREATE TABLE L(n); INSERT INTO L VALUES(1),(1); CREATE TABLE R(n); INSERT INTO R VALUES(1),(2)")
        expected_sets = {"UNION": [(1,), (2,)], "UNION ALL": [(1,), (1,), (1,), (2,)],
                         "INTERSECT": [(1,)], "EXCEPT": []}
        for operation, expected in expected_sets.items():
            assert rows(db, f"SELECT n FROM L {operation} SELECT n FROM R ORDER BY n") == expected


def check_join_figure():
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            CREATE TABLE L(n);
            CREATE TABLE R(n);
            INSERT INTO L VALUES (1), (2);
            INSERT INTO R VALUES (2), (3);
        """)
        expected = {
            "INNER": {(2, 2)},
            "LEFT": {(1, None), (2, 2)},
            "RIGHT": {(2, 2), (None, 3)},
            "FULL": {(1, None), (2, 2), (None, 3)},
        }
        for join_type, output in expected.items():
            assert set(rows(db, f"SELECT L.n,R.n FROM L {join_type} JOIN R ON L.n=R.n")) == output


def main():
    root = Path(__file__).resolve().parents[2]
    page = Path(sys.argv[1]) if len(sys.argv) == 2 else root / "docs/databases/ch03-sql.md"
    sql = read_checked_sql(page)
    check_join_figure()
    checked = len(sql)
    with create_fixture(sql) as database:
        check_main_queries(database, sql)
    check_slide_queries(sql)
    check_self_test_values()
    assert not sql, sql.keys()
    print(f"DB-03 upper: executed all {checked} SQL blocks plus examples and self-test boundary queries")


if __name__ == "__main__":
    main()
