"""Verify authorization traces, SQLite view results, and the release limits."""

from pathlib import Path
import re

import sqlite3
from fractions import Fraction
from typing import NamedTuple


def mac(clearance, classification):
    levels = {"公开": 0, "秘密": 1, "机密": 2, "绝密": 3}
    subject, target = levels[clearance], levels[classification]
    return subject >= target, subject <= target


class Grant(NamedTuple):
    authority: str
    recipient: str
    privilege: str
    can_grant: bool


def supported(grants, roots):
    """An edge must be supported by a path with the matching grant option."""
    active = set()
    delegators = set(roots)
    while True:
        additions = {
            grant for grant in grants - active
            if (grant.authority, grant.privilege) in delegators
        }
        if not additions:
            return active, delegators
        active.update(additions)
        delegators.update(
            (grant.recipient, grant.privilege) for grant in additions if grant.can_grant
        )


def verify_access():
    # Example 4.1 and Q2.
    assert [mac("机密", level) for level in ("公开", "机密", "绝密")] == [
        (True, False), (True, True), (False, True),
    ]
    assert [mac("秘密", level) for level in ("公开", "机密")] == [
        (True, False), (False, True),
    ]

    # Authorization and mandatory conditions both have to allow the same request.
    assigned = {("公开", "读"), ("公开", "写"), ("机密", "读"), ("绝密", "写")}
    allowed = {(target, action)
               for target, action in assigned
               if mac("机密", target)[("读", "写").index(action)]}
    assert allowed == {("公开", "读"), ("机密", "读"), ("绝密", "写")}
    assert not mac("机密", "绝密")[0]
    # Example 4.2/Q3: U6 can insert but cannot pass INSERT to someone else.
    grants = {Grant("DBA", "U5", "INSERT", True), Grant("U5", "U6", "INSERT", False)}
    active, onward = supported(grants, {("DBA", "INSERT")})
    assert active == grants
    assert ("U5", "INSERT") in onward and ("U6", "INSERT") not in onward
    # A nested right survives if the second source also allows delegation.
    roots = {("DBA", "INSERT"), ("UB", "INSERT")}
    for can_grant in (False, True):
        alternate = Grant("UB", "U5", "INSERT", can_grant)
        all_grants = grants | {alternate}
        assert supported(all_grants, roots)[0] == all_grants
        remaining = {g for g in all_grants if g.authority != "DBA"}
        active, onward = supported(remaining, roots)
        assert (("U5", "INSERT") in onward) == can_grant
        assert {g.recipient for g in active} == ({"U5", "U6"} if can_grant else {"U5"})

    # Example 4.3/Q4 and the role status trace in example 4.4/Q5.
    root_update = Grant("UA", "U1", "UPDATE", True)
    update = {
        root_update, Grant("U1", "U2", "UPDATE", True), Grant("U2", "U3", "UPDATE", False),
    }
    select = {Grant("UB", "U2", "SELECT", True), Grant("U2", "U3", "SELECT", False)}
    roots = {("UA", "UPDATE"), ("UB", "SELECT")}
    assert supported(update | select, roots)[0] == update | select
    assert supported((update | select) - {root_update}, roots)[0] == select
    alternate = Grant("UB", "U2", "UPDATE", True)
    assert supported(
        (update | select | {alternate}) - {root_update}, roots | {("UB", "UPDATE")},
    )[0] == select | {alternate, Grant("U2", "U3", "UPDATE", False)}
    # Only paths from the original grantor can support a delegation cycle.
    first = Grant("DBA", "甲", "SELECT", True)
    second = Grant("甲", "乙", "SELECT", True)
    back = Grant("乙", "甲", "SELECT", True)
    independent = Grant("DBA", "乙", "SELECT", True)
    for grants, reachable in (
        ({first}, {"甲"}), ({first, second}, {"甲", "乙"}),
        ({first, second, back}, {"甲", "乙"}), ({second, back}, set()),
        ({second, independent}, {"乙"}),
    ):
        active, _ = supported(grants, {("DBA", "SELECT")})
        assert {g.recipient for g in active} == reachable

    permission_set = {"SELECT", "INSERT"}
    members = {"U1", "U2", "U3"}
    permission_set.update({"UPDATE", "DELETE"})
    members.remove("U3")
    permission_set.remove("INSERT")
    effective = {user: set(permission_set) if user in members else set()
                 for user in ("U1", "U2", "U3")}
    assert effective == {
        "U1": {"SELECT", "UPDATE", "DELETE"}, "U2": {"SELECT", "UPDATE", "DELETE"},
        "U3": set(),
    }


    # 4.4a. Check all combinations of the three proposed changes.
    initial = {"SELECT", "INSERT", "UPDATE", "DELETE"}
    valid = []
    for actions in range(8):
        shared = initial - ({"INSERT"} if actions & 2 else set())
        direct = {"SELECT", "INSERT"} - ({"INSERT"} if actions & 4 else set())
        u3 = direct if actions & 1 else shared | direct
        if shared == initial and u3 == {"SELECT"}:
            valid.append(actions)
    assert valid == [1 | 4]
def verify_illustrations():
    grants = {Grant("DBA", u, "read", True) for u in ("U1", "U2", "U3")}
    grants |= {Grant("U1", "U4", "read", False), Grant("U1", "U5", "read", False),
               Grant("U2", "U5", "read", False)}
    remaining, _ = supported(grants - {Grant("DBA", "U1", "read", True)}, {("DBA", "read")})
    assert {grant.recipient for grant in remaining} == {"U2", "U3", "U5"}
    assert remaining == {
        Grant("DBA", "U2", "read", True), Grant("DBA", "U3", "read", True),
        Grant("U2", "U5", "read", False),
    }
    mgr = {"create", "select", "session"}
    emp = {"select", "session", "insert", "update"}
    members = {"M1": mgr | emp, "M2": mgr | emp, "E1": emp, "E2": emp}
    assert [len(group) for group in members.values()] == [5, 5, 4, 4]
    assert "update" not in mgr and all("update" in group for group in members.values())
    # Q13. Changing membership and editing a privilege set affect different people.
    a, b = {"create", "select"}, {"select", "update"}
    manager = [a, b]
    assert set.union(*manager) == {"create", "select", "update"}
    manager.remove(b)
    assert set.union(*manager) == {"create", "select"}
    a.remove("select")
    assert set.union(*manager) == {"create"} and b == {"select", "update"}

    source = Path(__file__).resolve().parents[2] / "docs/databases/ch04-security.md"
    definitions = re.search(r"CREATE VIEW Teaching AS.*?FROM Profile;", source.read_text(encoding="utf8"), re.S)
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            CREATE TABLE Profile(sno TEXT PRIMARY KEY, sname, sex, birth, address, enlistment, allowance);
            CREATE TABLE Marks(sno TEXT PRIMARY KEY, politics, english, dbgrade);
            INSERT INTO Profile(sno,sname,sex) VALUES ('S1','林青','女'),('S2','陈立','男');
            INSERT INTO Marks VALUES ('S2',80,82,88),('S1',91,93,95);
        """)
        db.executescript(definitions[0])
        assert list(db.execute("SELECT * FROM Teaching ORDER BY sno")) == [
            ("S1", "林青", "女", 91, 93, 95), ("S2", "陈立", "男", 80, 82, 88)]
        assert [r[1] for r in db.execute("PRAGMA table_info(Finance)")] == [
            "sno", "sname", "sex", "enlistment", "allowance"]
        # Q14 and the difference between row and column visibility.
        def visible():
            return tuple([row[0] for row in db.execute(f"SELECT sno FROM {view} ORDER BY sno")]
                         for view in ("Finance", "Teaching"))

        db.execute("DELETE FROM Marks WHERE sno='S2'")
        assert visible() == (["S1", "S2"], ["S1"])
        db.execute("INSERT INTO Profile(sno) VALUES ('S3')")
        assert visible() == (["S1", "S2", "S3"], ["S1"])
        db.execute("INSERT INTO Marks VALUES ('S2',80,82,88)")
        assert visible() == (["S1", "S2", "S3"], ["S1", "S2"])
        db.executescript("DROP VIEW Teaching; DROP VIEW Finance;")
        db.executescript(definitions[0].replace("JOIN Marks", "LEFT JOIN Marks"))
        assert list(db.execute("SELECT sno FROM Teaching WHERE dbgrade IS NULL")) == [("S3",)]

def verify_views():
    # Example 4.5 retains the column name sex from p.37.
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript("""
            CREATE TABLE Student (sno TEXT PRIMARY KEY, sex TEXT, dept TEXT);
            INSERT INTO Student VALUES ('S1','男','CS'), ('S2','女','CS'), ('S3','男','IS');
            CREATE VIEW student_male AS SELECT * FROM Student WHERE sex = '男';
            CREATE VIEW CS_Student AS SELECT sno FROM Student WHERE dept = 'CS';
        """)
        assert conn.execute("SELECT sno FROM student_male ORDER BY sno").fetchall() == [
            ("S1",), ("S3",),
        ]
        assert sorted(conn.execute("SELECT sno FROM CS_Student")) == sorted(
            conn.execute("SELECT sno FROM Student WHERE dept = 'CS'")
        ) == [("S1",), ("S2",)]

        # Example 4.8 uses SQLite's bound test identity in place of CURRENT_USER.
        conn.executescript("""
            CREATE TABLE 职工 (
                职工号 INTEGER PRIMARY KEY, 姓名 TEXT, 年龄 INTEGER,
                职务 TEXT, 工资 INTEGER, 部门号 TEXT
            );
            INSERT INTO 职工 VALUES
                (1, '甲', 30, '职工', 20, 'D1'),
                (2, '乙', 40, '职工', 50, 'D1'),
                (3, '丙', 33, '职工', 40, 'D2'),
                (4, '丁', 44, '职工', 60, 'D2');
            CREATE TABLE 账号职工 (登录名 TEXT PRIMARY KEY, 职工号 INTEGER);
            INSERT INTO 账号职工 VALUES ('U1', 1), ('U2', 2);
            CREATE VIEW 部门工资统计 AS
            SELECT 部门号, MAX(工资) AS 最高工资, MIN(工资) AS 最低工资, AVG(工资) AS 平均工资
            FROM 职工 GROUP BY 部门号;
        """)
        own_row_filter = """
            SELECT e.*
            FROM 职工 AS e JOIN 账号职工 AS a ON e.职工号 = a.职工号
            WHERE a.登录名 = ?
        """
        assert conn.execute(own_row_filter, ("U1",)).fetchall() == [
            (1, "甲", 30, "职工", 20, "D1"),
        ]
        assert conn.execute(own_row_filter, ("U2",)).fetchall() == [
            (2, "乙", 40, "职工", 50, "D1"),
        ]
        assert conn.execute(own_row_filter, ("UNKNOWN",)).fetchall() == []
        assert conn.execute("SELECT * FROM 部门工资统计 ORDER BY 部门号").fetchall() == [
            ("D1", 50, 20, 35.0), ("D2", 60, 40, 50.0),
        ]
    finally:
        conn.close()


def release_flags(minimum, max_overlap, group_size, overlap, queries):
    reference = 1 + Fraction(minimum - 2, max_overlap)
    return reference, (group_size >= minimum, overlap <= max_overlap, queries <= reference)


def verify_release_checks():
    # The overlapping salary groups expose Y-(X-Z) for exactly one person.
    common, z, other = [20, 50, 40, 60], 10, 30
    x, y = sum(common) + z, sum(common) + other
    assert y - (x - z) == other
    group, second = set(range(1, 9)), set(range(5, 13))
    assert group & second == {5, 6, 7, 8}
    assert release_flags(8, 3, len(second), len(group & second), 2) == (3, (True, False, True))
    # Example 4.6 and Q9. The flags correspond to three defensive screens.
    assert release_flags(8, 3, 7, 3, 3) == (3, (False, True, True))
    assert release_flags(8, 3, 8, 4, 3) == (3, (True, False, True))
    assert release_flags(8, 3, 8, 3, 4) == (3, (True, True, False))
    assert release_flags(11, 3, 11, 5, 1) == (4, (True, False, True))


if __name__ == "__main__":
    verify_access()
    verify_illustrations()

    verify_views()
    verify_release_checks()
    print("DB-04: MAC and authorization traces, SQLite views, and release checks passed")
