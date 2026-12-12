# 第3章 关系数据库标准语言 SQL（上）

<div class="chapter-meta">建议学时：5 h｜重要度：★★★★★（推断）</div>

## 本章导航

- **掌握**基本表和索引的定义，单表查询、连接、分组、子查询及集合查询。本篇重点是从题意选出需要的表、筛选范围和输出列。
- **理解（推断）**模式、数据类型、连接的执行方式、派生表和递归。前置知识是[第2章 关系模型](ch02-relational-model.md)的选择、投影、连接、除与集合运算。
- **下篇**[数据更新、视图与嵌入式 SQL](ch03b-sql-updates-views.md)。本页例题的可执行语句和边界结果均在 SQLite 复跑。这里用到的其他方言注明仅语法核对。

```mermaid
flowchart LR
    A["定义表与索引"] --> B["筛选与分组"] --> C["连接多张表"] --> D["子查询"]
```

## 3.1 SQL 概述

**结构化查询语言**（Structured Query Language，SQL）让使用者描述要什么结果，数据库管理系统选择访问和执行办法。比如“找出平均分超过 88 的人”可以写选择、分组及条件，系统决定是否使用索引以及用什么方式连接表。本节按标准化进程引入 SQL，强调高度**非过程化**（Nonprocedural）、面向集合（Set-oriented）、统一数据定义、操作与控制，并能在终端交互或嵌入程序使用。

| 主要功能 | 本节的核心动词 | 发生什么 |
|---|---|---|
| 定义（Data Definition Language，DDL） | `CREATE`、`ALTER`、`DROP` | 创建、修改、删除数据库对象 |
| 操作（Data Manipulation Language，DML） | `SELECT`、`INSERT`、`UPDATE`、`DELETE` | 读数据，增加、修改或删除行 |
| 控制（Data Control Language，DCL） | `GRANT`、`REVOKE` | 授予、收回使用权限 |

模式中记录基本表（Base Table）的结构，外模式通常通过视图（View）定制给不同用户。内模式描述怎样存储、索引和访问。基本表是逻辑上独立存在的关系，由存储文件在物理层承载。视图由一个查询定义，本节称虚表，查询时表现为表。文件及索引位于实现一侧，用户通常不需要知道每行的存储地址。

| 类型组 | 什么时候用 |
|---|---|
| `CHAR(n)`、`VARCHAR(n)` | 固定或可变长度字符。学号等可能含前导零，适合字符类型 |
| `SMALLINT`、`INTEGER`、`DECIMAL(p,s)`、`REAL` 等 | 整数、定点或近似数值。固定精度概念与字符串长度分开 |
| `BIT(n)`、`BIT VARYING(n)` | 位串及其长度 |
| `DATE`、`TIME`、`TIMESTAMP` | 日期、时间和时间戳 |
| `BOOLEAN`、`BLOB`、`CLOB` | 布尔、大二进制对象、大字符对象 |
| 域（Domain） | 为有名称的一类值集中声明数据类型和约束 |

!!! tip "考点（推断）"

    给出一句任务常要求选出 DDL/DML/DCL 动词。区分对表结构的更改和对同一结构中数据行的更改。

<p class="src">📄 课件 ch3 p.2–10</p>

## 3.2 数据定义

### 模式和基本表

模式（Schema）给数据库对象划定命名范围。本例的 `CREATE SCHEMA Teaching_db AUTHORIZATION Hang` 指明模式名与属主。`DROP SCHEMA ... CASCADE` 会连同内容级联删除，`RESTRICT` 遇仍有下属对象则拒绝。表有列名、数据类型和约束（Constraint）。每个字段的限制可以就地写，涉及多列的组合通常写在列声明后面。外码（Foreign Key）声明另一张表或本表中可引用的目标主键。主键（Primary Key）对应行的标识，多个列一起作为主键时，每个分量单独可以重复。

!!! example "例题 3.1｜定义学生、课程与选课表"

    定义学生、课程、选课三张表，按以下输入写 DDL。

    | 表 | 列及类型 | 约束 |
    | --- | --- | --- |
    | Student | 学号 sno CHAR(5)、姓名 sname CHAR(8)、性别 sex CHAR(2)、年龄 age SMALLINT、院系 dept CHAR(20) | 学号是主键，姓名非空，性别只能取男或女 |
    | Course | 课程号 cno CHAR(4)、课程名 cname CHAR(10)、先修课 pcno CHAR(4)、学分 credit SMALLINT | 课程号是主键，课程名非空；先修课引用本表课程号，允许为空 |
    | SC | 学号 sno CHAR(5)、课程号 cno CHAR(4)、成绩 grade SMALLINT | 前两列组成主键，各自引用相应的主表。删除课程时级联删除选课记录。成绩非空时必须在 0–100 范围内 |

    先说明 Course 的先修课为什么允许为空，再判断一名学生能否同时选两门课、能否重复选同一门课。

    ??? success "解答"

        `Course.pcno` 参照 `Course.cno`，允许 NULL 表示没有先修课。SC 的主键为 `(sno,cno)`，学生可以拥有多个不同课程记录，同一学生和课程的组合只能出现一次。成绩为空表示尚无成绩，非空时范围 0–100。

        ```sql
        -- check: ddl
        CREATE TABLE Student (
            sno CHAR(5),
            sname CHAR(8) NOT NULL,
            sex CHAR(2),
            age SMALLINT,
            dept CHAR(20),
            PRIMARY KEY(sno),
            CHECK (sex IN ('男','女'))
        );
        CREATE TABLE Course (
            cno CHAR(4),
            cname CHAR(10) NOT NULL,
            pcno CHAR(4),
            credit SMALLINT,
            PRIMARY KEY(cno),
            FOREIGN KEY(pcno) REFERENCES Course(cno)
        );
        CREATE TABLE SC (
            sno CHAR(5),
            cno CHAR(4),
            grade SMALLINT,
            PRIMARY KEY(sno,cno),
            FOREIGN KEY(sno) REFERENCES Student(sno),
            FOREIGN KEY(cno) REFERENCES Course(cno) ON DELETE CASCADE,
            CHECK ((grade IS NULL) OR (grade BETWEEN 0 AND 100))
        );
        ```

        上面的 `CHECK` 条件用括号括起，课程的级联动作接在引用 `Course` 的外码约束后。SQLite 测试启用 `PRAGMA foreign_keys=ON`。本例的查询使用六位学号，这些查询数据与上面的五位学号 DDL 示例分开。SQLite 的 `CHAR(n)` 本身不强制长度，普通表中的非整数主键还有 NULL 兼容行为。实际要强制这些要求应明确写长度约束及 `NOT NULL`，闭卷先按题目明确的类型和约束判断。

### 变更与依赖

| 操作 | 常用写法或例子 | 要看清什么 |
|---|---|---|
| 删除表 | `DROP TABLE Student CASCADE` | 级联时依赖的 `IS_Student` 视图一并删除。`RESTRICT` 遇依赖时拒绝 |
| 增列 | `ALTER TABLE Student ADD (place CHAR(20), addr CHAR(20))` | 扩充两列，从源表定义改变 |
| 删列 | `ALTER TABLE Student DROP addr` | 受限删除要求没有引用，级联规则按系统 |
| 改类型 | `ALTER TABLE Student MODIFY place CHAR(8)` | 原数据能否转成新类型 |
| 补加/删除主键 | `ADD PRIMARY KEY(...)`、`DROP PRIMARY KEY` | 先检查重复、NULL 和参照依赖 |
| 创建域 | `CREATE DOMAIN GradeValue AS SMALLINT CHECK (VALUE BETWEEN 0 AND 100)` | 把常用的值约束集中为一个可以重复引用的域 |

这些模式、级联表删除、批量 ADD、MODIFY、独立改主键和 DOMAIN 语法仅作语法核对。SQLite 可用下面的小操作练习加减列。要改列类型或表级主键时通常新建带目标定义的表，复制并校验数据，按依赖更新，再切换对象。

```sql
-- check: add_drop
ALTER TABLE Student ADD COLUMN addr CHAR(20);
ALTER TABLE Student DROP COLUMN addr;
```

### 索引

**索引**（Index）提供从列值到记录的额外存取路径（Access Path）。B+ 树可以按键找记录，也支持范围查询和按键顺序读，哈希（Hash）适合精确匹配某个键。多一份索引能缩小查询的扫描范围，也会在每次写入时增加维护工作。

**唯一索引**（Unique Index）要求不含 NULL 的索引键不重复。带 NULL 的键如何判重，取决于 DBMS 和索引选项。**聚簇索引**（Clustered Index）按索引键组织记录，同一张表通常只有一种这样的组织顺序。课件的 `CREATE CLUSTERED INDEX clu_stu ON Student(SNO ASC)` 是方言写法，仅作语法核对。无论有没有索引，查询要保证输出顺序都须加 `ORDER BY`。

!!! example "例题 3.2｜单列索引与组合唯一索引"

    本节给 SC 的 `(SNO,CNO)` 和仅 `SNO` 尝试建唯一索引。两者各可能得到什么？给出 Student 的普通复合索引例。

    ??? success "解答"

        当前 SC 的复合主键已经保证组合唯一，建第一个索引可以成功但功能重叠。已存在一名学生的多门课时，仅学号的唯一索引会因重复失败。下面语句在练习库单独执行，先创建再清理成功创建的索引。

        ```sql
        -- check: index
        CREATE UNIQUE INDEX uq_idx1 ON SC(sno ASC,cno DESC);
        CREATE INDEX idx_stu_dept_age ON Student(dept,age DESC);
        DROP INDEX idx_stu_dept_age;
        ```

!!! warning "易错点"

    主键约束描述逻辑完整性，索引描述访问路径。唯一组合也允许每个分量单独重复。建了索引并不能替代符合题意的查询和排序语句。

如果一个学号可选多门课，重复学生号本身很正常。索引加上 UNIQUE 时，要问的是整个索引列组合是否允许重复。

!!! tip "考点（推断）"

    先写三表各自的主键与引用图，再填 DDL。看到“一个学生选多门、一个课程被多人选”要想到连接表使用复合主键。

<p class="src">📄 课件 ch3 p.11–33</p>

## 3.3 数据查询

### 一个查询块解决三件事

`SELECT` 写输出什么列，`FROM` 写数据来自哪张表，`WHERE` 写保留哪些行。关系代数的选择和投影，可以分别体会为保留行和保留输出属性。SQL 默认会保留重复行。要明确去重时用 `DISTINCT`。标量表达式可以把原列算成新列，以 `AS` 写可读别名。

本页有一份共用查询数据。课程号 001、002、003、004、005、006 依次是数学、英语、高级语言、数据结构、数据库、操作系统。另有 008（考查课）和 `2`（专题课）。除题面单独给出数据外，查询都使用下面这份表。

| 学号 | 姓名 | 性别与年龄 | 院系与籍贯 | 已选课号及成绩 |
|---|---|---|---|---|
| 200101 | 王迎 | 女，20 | 信息院，湖北 | 001:90、005:92、008:55 |
| 202601 | 王萧虎 | 男，18 | 信息院，湖北 | 001:88、002:95、003:90、004:94、005:96、006:92、008:58、2:95 |
| 200103 | 刘凡 | 女，22 | 计算机，河北 | 001:58、005:78 |
| 200104 | 欧阳明 | 男，21 | 数学，湖南 | 003:90、005:90、2:92 |
| 200105 | 欧阳小明 | 女，21 | 计算机，湖北 | 005:NULL |
| 200106 | 王洁 | 女，19 | 数学，河北 | 005:85 |
| 200107 | 张宁 | 男，23 | 信息院，湖北 | 无 |

!!! example "例题 3.3｜列运算、去重与排序"

    用上方共用练习库。选出王萧虎（学号 202601）的姓名、学号、院系列，再选出他的姓名和按 2026 − 年龄计算的出生年。另查至少有一门课不及格的去重学号，按学号升序输出。

    ??? success "解答"

        ```sql
        -- check: projection
        SELECT sname, sno, dept FROM Student WHERE sno='202601';
        ```

        得到（王萧虎，202601，信息院）。查询全体时可省略 `WHERE`。

        ```sql
        -- check: birth
        SELECT sname, 2026-age AS Birth FROM Student WHERE sno='202601';
        ```

        `AS Birth` 给结果列命名。王萧虎的年龄是 18，按题中表达式计算得 `Birth=2008`。

        ```sql
        -- check: failed
        SELECT DISTINCT sno FROM SC WHERE grade<60 ORDER BY sno;
        ```

        在练习库得到 200101、200103、202601。去掉 ORDER BY 时行序由执行决定，SELECT 结果没有指定顺序。

| 条件 | 本节写法示例 | 判读 |
|---|---|---|
| 比较与逻辑 | `grade>=90 AND dept='信息院'`，`AND/OR/NOT` | 混用时用括号标清，比较只有结果为真才保留 |
| 区间 | `grade BETWEEN 80 AND 90` | 两端均包含，`NOT BETWEEN` 取区间外 |
| 成员资格 | `dept IN ('信息院','数学')` | 集合内任一值命中，`NOT IN` 要留意是否有 NULL |
| 字符模式 | `LIKE '欧阳_'`、`LIKE '_阳%'` | `_` 恰好一个字符，`%` 零个或更多字符 |
| 查询字面符号 | `LIKE '数据\_%原_' ESCAPE '\'` | 第一个下划线是原字符，最后的下划线仍匹配一个字符 |
| 排序 | `ORDER BY age ASC, sno DESC` | 先按年龄升序，年龄相同按学号降序，ASC 可省 |

 例用 `sname LIKE '刘%' OR sname LIKE '王%'` 取两类。要找两类之外的人时，写 `sname NOT LIKE '刘%' AND sname NOT LIKE '王%'`。如果原文仅说“不姓刘或不姓王”，按 OR 的字面逻辑所有非 NULL 姓名都通过，作答时根据题意写清是否取并集的补集。

!!! example "例题 3.4｜姓名匹配、转义与排序"

    这道题临时增加下面这门课。请分别找出姓欧阳且全名为三个字的学生、姓名第二字为“阳”的学生，以及匹配模式 `数据\_%原_`（转义符为反斜杠）的课名。最后把男生按年龄升序排列，同龄时按学号降序。

    ```sql
    -- check: literal_course
    INSERT INTO Course (cno, cname, pcno, credit)
    VALUES ('TEST', '数据_库原理', NULL, 1);
    ```

    ??? success "解答"

        | 条件 | 结果 |
        |---|---|
        | `sname LIKE '欧阳_'` | 欧阳明 |
        | `sname LIKE '_阳%'` | 欧阳明、欧阳小明 |
        | `cname LIKE '数据\_%原_' ESCAPE '\'` | 数据_库原理。转义后的下划线匹配课名中的下划线，末尾的下划线匹配“理” |
        | `sex='男' ORDER BY age ASC,sno DESC` | 王萧虎、欧阳明、张宁 |

        三字约束来自末尾唯一的 `_`，不是 `%`。在多个排序键中，第二键只在第一键相同才比较。

### 聚集与分组

选课表里，一个学生选了三门课就有三行。如果想看每个学生的平均分，先用 `GROUP BY sno` 把同一学号的记录收拢，再对每组求 `AVG(grade)`。这样一个学生只输出一行。把一批行算成一个值的函数叫**聚集函数**（aggregate function）。

决定是否数空成绩时，先想在数什么。`COUNT(*)` 数选课记录，即使有的课还没登记成绩也照数。`COUNT(grade)` 只数已登记的成绩，`COUNT(DISTINCT grade)` 还会把相同成绩合并。`SUM`、`AVG`、`MIN`、`MAX` 都忽略 NULL，没有任何可用值时通常返回 NULL。

`credit*18 AS course_time` 是另一种计算。它根据**当前一行**的学分得到学时，如 3 学分换算为 54 学时，课程表仍是一门课一行。

!!! example "例题 3.5｜分组、均分与 HAVING"

    用下表分别算学生均分，筛出均分大于 88 的组。再单独写出“至少选 4 门”和“至少 3 门达到 90 分”的 SQL 条件。

    | 学号 | c1 | c2 | c3 |
    | --- | ---: | ---: | ---: |
    | 000101 | 90 | 85 | 80 |
    | 010101 | 85 | 75 | 未选 |
    | 020101 | 未选 | 未选 | 80 |

    ??? success "解答"

        | 一组 | 输入的成绩 | 组内均分 | 是否通过 >88 |
        |---|---|---:|---|
        | 000101 | 90、85、80 | 85 | 否 |
        | 010101 | 85、75 | 80 | 否 |
        | 020101 | 80 | 80 | 否 |

        ```sql
        -- check: slide51
        SELECT sno, AVG(grade) AS 平均成绩 FROM SC GROUP BY sno ORDER BY sno;
        ```

        看学号 000101 这一组，虽然有一门 90 分，三门平均却只有 85。条件“均分大于 88”要等每组算完均分才能判断，所以用 `HAVING AVG(grade)>88`。三组都未达到要求。

        如果只要求“至少 4 门”，就把该生的全部选课构成一组，用 `HAVING COUNT(*)>=4` 检查，练习库中只有 202601 通过。改为“至少 3 门达到 90 分”时，低分课程无需进入计数，因此先用 `WHERE grade>=90` 筛行，再在分组后用 `HAVING COUNT(*)>=3` 筛人。这样保留 200104 的 3 门和 202601 的 6 门。

        | 步骤 | 以本节高分题为例 |
        |---:|---|
        | 1 | WHERE 先取 `grade>=90` 的行 |
        | 2 | GROUP BY 按 sno 分组 |
        | 3 | 计算每组 COUNT(*) |
        | 4 | HAVING 去掉小于 3 的组 |
        | 5 | SELECT 输出学号及计数 |

筛选“湖北籍男生”时，只有同时符合籍贯与性别的行才能进组，因此这两个条件写在 `WHERE`。若随后还想保留“至少有 30 人的年龄组”，要等以 `age` 分组并计数后再写 `HAVING COUNT(*) >= 30`。若误写 `> 30`，恰好 30 人的组会被漏掉。

先问“哪一行有资格参与计算”，得到 `WHERE`。再问“组算完后，哪一组符合要求”，得到 `HAVING`。按高分选课计数时只计算高分行；要求课程均分达到 90 时，则要先让低分也参加均值计算。

### 将两份信息接起来

想做一张包含学生姓名和课程名的成绩单，三部分信息分别在 Student、Course 和 SC。写 SQL 时可以从 SC 的一行出发，先用学号在 Student 找姓名，再用课号在 Course 找课程名。这种按条件拼接行的操作叫**连接**（join）。

如果条件是 `s.sno=sc.sno`，就是等值连接。`s.sno` 指 Student 的学号，`sc.sno` 指 SC 的学号，表别名可以消除同名列的歧义。若条件用大于、小于或区间，则属于非等值连接。

连接条件决定哪些行要配到一起，执行计划决定数据库怎样找到这些行。它可以让每条左行试遍右表（nested-loop join），也可以把两边按键排序后扫描同值段（sort-merge join），或者逐个用外部键查内表索引（index join）。

<figure class="lesson-visual study-jump-target" id="db03-joins-venn">
  <img src="../assets/figs/db03-joins-venn.svg" alt="对同样的左右表比较内连接和三种外连接，展示三种可能的输出行">
  <figcaption>图 3.1　内连接只输出由两条匹配记录拼成的一行 (2, 2)。左外、右外和全外连接将相应侧找不到配对的行也留下，在另一侧的列填 NULL。</figcaption>
</figure>

**自然连接**（Natural Join）用所有同名列作等值条件，并将左右重复的配对列合成一列。若给成绩表也加上一列 `dept`，自然连接就会同时要求学号与院系都相同。需要只按学号配对时，应显式写 `ON s.sno=sc.sno` 或 `USING(sno)`。

**外连接**（Outer Join）先按配对条件找行。指定保留的一侧没有匹配时，也会出一行，另一侧的列补 `NULL`。因此要做“全班达标成绩单”时，可以把成绩要求写进左连接的 `ON`。一名学生如果每门课都低于 90 分，仍会保留一行该学生，右侧成绩为空。若条件写在 `WHERE`，筛选发生在补空之后，空值比较得未知，这名学生就消失了。

!!! example "例题 3.6｜等值连接与左表补空"

    Student 含且仅含李勇、刘晨、王敏、张立四名学生。选课表 SC 中，李勇三门成绩为 1 号课 92 分、2 号课 85 分、3 号课 88 分，刘晨两门成绩为 2 号课 90 分、3 号课 80 分，另两名学生无选课。两表唯一同名列是学号 sno。

    先按学号作等值内连接，再做自然连接与左外连接，分别给出行数并说明是否出现王敏和张立。

    ??? success "解答"

        | 方法 | 行数 | 未选课学生 | 同名列 |
        |---|---:|---|---|
        | INNER JOIN ON `s.sno=sc.sno`，选两表全部列 | 5 | 均不返回 | 两个 sno 都保留 |
        | NATURAL JOIN，在这两表只共有 sno | 5 | 均不返回 | 合并一列 sno |
        | LEFT OUTER JOIN，Student 放左边 | 7 | 各有一行，cno、grade 均为 NULL | 选列时可只保留左学号 |

        用李勇的学号 `200215121` 到 SC 查，会匹配三条选课。按下面查询的排序，这三条结果都重复李勇的姓名，右边分别显示三门课。换成左外连接时，王敏在 SC 中一次都没匹配，于是保留一行王敏，右边列填 `NULL`。张立同理，所以行数是三条李勇、两条刘晨、各一条王敏和张立。

        ```sql
        -- check: left_join
        SELECT s.sname, sc.cno, sc.grade
        FROM Student AS s LEFT OUTER JOIN SC AS sc ON s.sno=sc.sno
        ORDER BY s.sno,sc.cno;
        ```

!!! example "例题 3.7｜三表成绩与间接先修"

    使用本页开头的练习库。查学号 200101 的学号、姓名、课程名和成绩，然后列每门有直接先修课的课程及其间接先修课号（无间接先修则显示 NULL）。最后查比王迎年龄大的学生。

    ??? success "解答"

        ```sql
        -- check: join_three
        SELECT s.sno,s.sname,c.cname,sc.grade
        FROM Student AS s JOIN SC AS sc ON s.sno=sc.sno
        JOIN Course AS c ON c.cno=sc.cno
        WHERE s.sno='200101'
        ORDER BY c.cno;
        ```

        先用学号找该人选课行，再用课程号取课程名。得到数学 90、数据库 92、考查课 55。

        ```sql
        -- check: indirect_prereq
        SELECT d1.cno,d2.pcno
        FROM Course AS d1 JOIN Course AS d2 ON d1.pcno=d2.cno
        ORDER BY d1.cno;
        ```

        d1 用其先修号找到 d2，再拿 d2 的 pcno。004→003→001，005、006 都经 004 到 003。003 经 001 后已无更前的课，输出 NULL，若题目只要存在间接先修课的课号则再筛掉 NULL。

        #### 比王迎年龄大的学生

        同一张 `Student` 表承担两个角色。`ref` 以唯一学号取出王迎的记录，`candidate` 逐行与这个参考年龄比较。

        ```sql
        -- check: older_than_wang
        SELECT candidate.sno, candidate.sname, candidate.age
        FROM Student AS candidate JOIN Student AS ref ON candidate.age > ref.age
        WHERE ref.sno = '200101'
        ORDER BY candidate.sno;
        ```

        王迎 20 岁，查询返回刘凡（22）、欧阳明（21）、欧阳小明（21）、张宁（23）。两个角色之间用大于作连接条件，因此这是非等值自身连接。

先根据学号和课号拼出完整的成绩行，然后才能同时按学生和课程条件筛选。若题目要求筛的是人，先分清条件作用于单条选课还是整组记录。

!!! example "例题 3.8｜组合筛选与及格条件"

    比较三种综合过滤。a. 选课号 `'2'` 且成绩 >90。b. 湖北或河北的学生查出 >=90 的各门选课。c. 在统计时去掉 008，求其余所选课都及格的学生及平均分，按均分倒序。

    ??? success "解答"

        a. 按学号连接 Student 与 SC，WHERE 加 `sc.cno='2' AND sc.grade>90`，得到王萧虎和欧阳明。本例特意区分 `'2'` 与 `'002'`。b. 加 `s.place IN ('湖北','河北') AND sc.grade>=90`，返回符合的单项记录。

        ```sql
        -- check: all_passing
        SELECT s.sno,s.sname,AVG(sc.grade) AS avg_g
        FROM Student AS s JOIN SC AS sc ON s.sno=sc.sno
        WHERE sc.cno<>'008'
        GROUP BY s.sno,s.sname
        HAVING MIN(sc.grade)>=60
        ORDER BY avg_g DESC,s.sno;
        ```

        本页练习数据依次为王萧虎 $650/7$、王迎 91、欧阳明 $272/3$、王洁 85。被排除的 008 行不参与 MIN 或 AVG。若题目规定没登记的 NULL 成绩也不能算通过，再加 `COUNT(*)=COUNT(sc.grade)`，防止忽略 NULL 后误判。没有其余课程的学生在此内连接题中也不出现。

### 嵌套查询与 NULL

先查询课程号再找选课记录，自然可拆成两层。外层称父查询（Outer Query），括号内称子查询（Subquery）。若内层无须知道外层当前行，是不**相关子查询**（Uncorrelated Subquery）。若要读取当前行的学号、课程号等，是相关子查询（Correlated Subquery）。手算时每换一条外层候选行，就按它提供的值解释内层查询。执行器实际可改写计划。

!!! example "例题 3.9｜IN 和相关均分子查询"

    第一问用本节练习库，课程“数据库”编号为 001。选了它的三人 200101、202601、200103 分别得 90、88、58 分。用 `IN` 子查询从课程名查到学号和成绩。

    第二问换一组数据。李勇的 1、2、3 号课分别得 92、85、88 分，刘晨的 2、3 号课分别得 90、80 分。查每个人不低于自己未舍入均分的课号，说明子查询如何区分两个人，以及为何能在比较符后使用 AVG 子查询。

    ??? success "解答"

        ```sql
        -- check: nested_in
        SELECT sno,grade
        FROM SC
        WHERE cno IN (SELECT cno FROM Course WHERE cname='数据库')
        ORDER BY sno;
        ```

        内层返回集合 {005}，外层逐行检验。含一行已选数据库但尚无成绩的 200105。

        ```sql
        -- check: personal_average
        SELECT x.sno,x.cno
        FROM SC AS x
        WHERE x.grade >= (SELECT AVG(y.grade) FROM SC AS y WHERE y.sno=x.sno)
        ORDER BY x.sno,x.cno;
        ```

        把这五条选课记录按学号归组后，保留均值的精度再作比较。

        | 外层学号 | 内层成绩 | 精确平均值 | 通过 >= 的课程 |
        |---|---|---:|---|
        | 200215121 | 92、85、88 | $265/3$ | 1 |
        | 200215122 | 90、80 | 85 | 2 |

        手算时，可以把外层的 `x` 固定为第三门课 `(200215121,3,88)`。内层的 `y.sno=x.sno` 只引用学号，所以内层要收齐这个人的 92、85、88 三条成绩，正在判断的课也在其中。算出 $265/3$ 后回到外层，仅用当前这一行的 88 分与它比较。因为 $88\times 3=264<265$，课 3 不通过。外层换成同一个人的另一门课时，比较用的成绩会变，内层平均分仍相同。

**标量子查询**（Scalar Subquery）放在一个值的位置。没有 GROUP BY 时，`AVG` 把输入行汇成一个值，因此可以出现在 >= 的右边。查询高于全体平均年龄的人时，计算全体平均年龄不需要外层学号，直接写 `WHERE age > (SELECT AVG(age) FROM Student)`。比较每个人自己的均分时，内层必须用外层学号圈定这一个人。

### 用 IN 找刘晨的同系同学

沿用例题 3.6 的四人学生名册。刘晨的学号为 200215122，李勇和刘晨同属 CS，王敏属 MA，张立属 IS。要求返回刘晨以外、与她同系的学生。先用刘晨的学号取院系，外层逐个检查是否属于内层找到的系。

```sql
-- check: same_department
SELECT s.sno, s.sname
FROM Student AS s
WHERE s.dept IN (SELECT dept FROM Student WHERE sno = '200215122')
  AND s.sno <> '200215122'
ORDER BY s.sno;
```

内层结果为 `{CS}`，外层比较后只有李勇（200215121）通过。该查询按固定学号找参照对象，内层与外层当前行无关。

| 谓词 | 条件何时为真 | 语法与 SQLite 示例 |
|---|---|---|
| `> SOME` / `> ANY` | 至少一个值满足 `>` | SQLite 用匹配比较的 `EXISTS` 改写。已知范围无 NULL 时可借最值判断 |
| `>= ALL` | 无一比较为假或未知。空集合中没有违反项 | 要求最高均分。先排除 NULL 均分，再在剩余均分中取最大值并保留并列者 |
| `= SOME` | 等于集合中的某个值 | 与 IN 等义，例如 `sno IN (SELECT sno ... WHERE grade>=90)` |
| `EXISTS` | 内层至少返回一行 | 返回列可写 1 或 *，列里的值并不参与存在性判定 |
| `NOT EXISTS` | 内层无任何行 | 常用来排除已选课程或寻找不存在的反例 |
| `IS NULL` / `IS NOT NULL` | 检查一个值缺不缺 | `grade=NULL` 得 UNKNOWN。要用 IS NULL |

标准的 `SOME/ANY/ALL` 形式仅语法核对，SQLite 可写等价筛选。在已排除未知年龄的前提下，可以用 `MAX(age)` 把“比某位信息院学生年轻”化成“比信息院最大已知年龄小”。在有 NULL 时先明确题目是否把未知值排除。对于 `WHERE x>ANY(...)`，只要有正例就返回。对于 `WHERE x>ALL(...)`，要把 NULL 引起的未知比较也视作这一行无法通过，空集合仍按全称为真处理。最高均分题常直接求已知均分的最大，表中所有均分都可比较时与本节写法等效。

!!! example "例题 3.10｜ANY、ALL 与排除选课"

    分别写查询，找其它系年龄小于信息院某人的学生，找已知均分最高的人，找未选数据库的人。

    ??? success "解答"

        信息院的最大年龄为 23。比信息院某人小的其它系学生有刘凡、欧阳明、欧阳小明、王洁。最高已知均分用派生结果逐人计算，再与最大均分比较，保留并列。

        ```sql
        -- check: top_average
        WITH Means AS (SELECT sno,AVG(grade) AS g FROM SC GROUP BY sno)
        SELECT sno,g FROM Means
        WHERE g=(SELECT MAX(g) FROM Means)
        ORDER BY sno;
        ```

        练习结果是欧阳明 200104，均分 $272/3$。均分为 NULL 的行不与最大值比较通过。

        ```sql
        -- check: not_enrolled
        SELECT s.sno,s.sname
        FROM Student AS s
        WHERE NOT EXISTS (
            SELECT 1 FROM SC AS sc WHERE sc.sno=s.sno AND sc.cno='005'
        );
        ```

        返回 200107 张宁。尚无成绩的 200105 有选课行，仍属于已选。判断“未选”看选课记录的存在性，判断“未登记成绩”看该行 grade 的 NULL。

### 双重 NOT EXISTS 检查一门不缺 { #double-not-exists }

“每一门目标课都选过”可转写成“不存在一门目标课是他没选的”。关系除法逐人检查覆盖，SQL 可以逐人查找反例。内层 `NOT EXISTS` 检查某一门目标课是否缺失，外层 `NOT EXISTS` 保留找不到缺项的学生。目标课程集合为空时，无课可构成反例，从学生表取出的每个人都通过。见[全称量词的等价变换](ch02-relational-model.md#universal-condition)。

!!! example "例题 3.11｜双重 NOT EXISTS 查询全部选课"

    写“至少选修了 200101 所选全部课程”并给出匹配的人。说明如果目标是全库课程，将哪里换掉。

    ??? success "解答"

        ```sql
        -- check: covers_peer
        SELECT x.sno,x.sname
        FROM Student AS x
        WHERE NOT EXISTS (
            SELECT 1 FROM SC AS y
            WHERE y.sno='200101'
              AND NOT EXISTS (
                  SELECT 1 FROM SC AS z WHERE z.sno=x.sno AND z.cno=y.cno
              )
        )
        ORDER BY x.sno;
        ```

        | 步 | 要查什么 | 得到什么 |
        |---:|---|---|
        | 1 | 200101 的目标课程 | 001、005、008 |
        | 2 | 对每位学生找目标课缺项 | 200101 与 202601 都无缺项 |
        | 3 | 外层只保留不存在缺项的学生 | 王迎、王萧虎 |

        从 `FROM Student X` 固定候选人，再用 `Y.sno='200101'` 固定目标课的来源。试取 `X.sno='200103'`。当 `Y.cno='001'` 或 `'005'` 时，最里层 `Z` 能找到对应选课，所以内层 `NOT EXISTS` 为假。当 `Y.cno='008'` 时，`Z` 查不到，内层条件为真，中间查询就为这门缺课产生一行。`SELECT 1` 只提供这条反例存在的证据，所以最外层 `NOT EXISTS` 为假，200103 被筛掉。

        若目标是所有课程，外层不变，把中间一层改为 `SELECT 1 FROM Course AS y WHERE NOT EXISTS (...)`，仍用最里层检查它的 cno。练习库中只有王萧虎选完整库的课程。

### 集合运算与派生表

集合查询按列**位置**合并查询结果，两侧列数应相同，类型相容。`UNION` 给并集并消除全行重复，`UNION ALL` 保留重复次数。`INTERSECT` 取共有行，`EXCEPT` 取左有右无。用几条简单 WHERE 能实现的也可用这些运算表达。例如用 `INTERSECT` 取信息院学生与 19 岁以下学生两组的交集，用 `EXCEPT` 从信息院学生中剔除较年轻的一组。若年龄允许 NULL，差集的“左查到但右没查到”会保留某些 NULL 行，与直接写 `age>19` 有区别。来源不同使任何一侧列顺序写错都可能得到不相干的比较。

!!! example "例题 3.12｜选课集合运算与派生表"

    用练习库查询“选修编号 001 或 002、且没选 003”的学生。再使用**派生表**（Derived Table）先按学生计算平均分，然后把均分拼接到这个学生每条选课记录上。

    ??? success "解答"

        ```sql
        -- check: courses_except
        SELECT sno FROM SC WHERE cno IN ('001','002')
        EXCEPT
        SELECT sno FROM SC WHERE cno='003'
        ORDER BY sno;
        ```

        左侧去重后 {200101,200103,202601}，右侧 {200104,202601}，故保留 200101 和 200103。SQLite 的复合查询直接写两个 SELECT，分支外层无需括号。

        ```sql
        -- check: derived_avg
        SELECT x.sno,x.cno,x.grade,m.g
        FROM SC AS x
        JOIN (SELECT sno,AVG(grade) AS g FROM SC GROUP BY sno) AS m
            ON x.sno=m.sno
        WHERE x.sno='200101' AND x.grade>=m.g
        ORDER BY x.cno;
        ```

        派生表暂为一个查询提供按人分组的均分，别名 m 可用于后续引用。200101 均分 79，001 的 90 和 005 的 92 达标，008 的 55 不达标。

### 递归查询与 SELECT 的完整顺序

递归查询（Recursive Query）适合“走几步才能到”的关系。把一跳的直接关系当初始行，找上一个结果还能如何延长，直到没有新关系。公用表表达式（Common Table Expression，CTE）`WITH RECURSIVE` 先定义临时命名的结果，再在主查询使用。航班有环时用 `UNION` 消除已发现的点对，本例最多可发现有限的有序城市对。`UNION ALL` 会保留每条不同推导，循环中需要额外条件才会终止。

!!! example "例题 3.13｜递归查询航班可达性"

     求 Flight 的城市可达对。练习航线 A→B、B→C、C→D、A→C。按本节的约定“先一跳，后接递归关系”的写法求全体。

    ??? success "解答"

        ```sql
        -- check: reach
        WITH RECURSIVE Reach(src,dst) AS (
            SELECT "from","to" FROM Flight
            UNION
            SELECT f."from",r.dst
            FROM Flight AS f JOIN Reach AS r ON f."to"=r.src
        )
        SELECT src,dst FROM Reach ORDER BY src,dst;
        ```

        | 扩展轮次 | 新得到的点对 |
        |---:|---|
        | 0. 直接 | A→B、A→C、B→C、C→D |
        | 1. 接一跳 | 新增 A→D、B→D，A→C 已有 |
        | 2. 再扩展 | 无新对 |

        对照公式 `Flight(a,f,t1,d,r) AND Reach(t1,t)` 与 SQL 的 `Flight.to=Reach.from`，相等的两列都是中转点 `t1`。第一轮用航班 A→C 接已知的 C→D，输出只取第一段的起点 A、后一段的终点 D。A→B 接 B→C 得到 A→C，但初始航班已有这对，`UNION` 不重复加入。

        `"from"`、`"to"` 是字段名，引用时加双引号。若出现 A→…→A 的环，A→A 是一条确实可达的路径结果。题目若排除同一城市，可以在最终 SELECT 筛掉它。

| 查询逻辑顺序 | 要写清的内容 |
|---|---|
| 1. FROM 与 JOIN/ON | 数据源、连接条件及保留的外侧 |
| 2. WHERE | 组之前的行筛选 |
| 3. GROUP BY | 哪些行归到同一组 |
| 4. HAVING | 哪些组达到条件 |
| 5. SELECT / DISTINCT | 输出列、表达式、去重 |
| 6. ORDER BY | 对结果定序 |

实际书写由 SELECT 开头。`IS NULL` 测试空值。SQL 的比较得到 UNKNOWN 时，WHERE 只保留 TRUE。比如 IN 子查询可能返回 NULL 时，`NOT IN` 可能把预期的无匹配行也排除，可以根据题意改为没有匹配行的 `NOT EXISTS`。

!!! warning "易错点"

    统计范围的行条件写 WHERE，对组的条件写 HAVING。外连接先决定补空是否应可见，再决定把条件放 ON 还是 WHERE。关键问题是题目要求“已选”或“已给分”、“全都”或“至少一个”。空值与分组能改变这些条件的结果。

!!! tip "考点（推断）"

     适合手写查询。草稿先列候选记录、确定相关键、保留层次，再写 SQL。全称题可先写中文反例，逐层翻进 NOT EXISTS。

<p class="src">📄 课件 ch3 p.34–120</p>

## 本章小结

- 定义对象用 CREATE/ALTER/DROP，查数据用 SELECT。主键约束标识，外码约束参照，索引为访问提供额外路径。
- 查询先确定表和连接，再选行、分组、过滤组、产出选择列并排序。普通输出列和聚集输出要对应清楚。
- 用 DISTINCT 去掉重复。COUNT(*) 数行，COUNT(列) 数非空，AVG 忽略 NULL。检查缺失用 IS NULL。
- 自身连接为两个角色取别名。左外连接要保左行，右侧过滤在 ON 或 WHERE 具有不同效果。
- 相关子查询从外层当前行取值。全称题用两个 NOT EXISTS 查找是否存在缺项。集合操作按列位置配对。
- 递归 CTE 需要种子、递归成员和收敛条件。Flight 题把本轮已知路径与航班边连接，扩大可达点对。

## 自测题

??? question "Q1. 表结构和表数据用什么命令"

    给 Student 增一列、修改一名学生的院系、给同学开启 SELECT 权限分别属于哪一类？

    ??? success "答案"

        增列用 ALTER TABLE，属 DDL。改行用 UPDATE，属 DML。授权用 GRANT，属 DCL。授权属于数据库系统的权限模型，不在 SQLite 中执行该语句。

??? question "Q2. 判断 SC 的三个插入"

    `SC(sno,cno,grade)` 以学号和课号共同作主码，课号引用 Course，成绩限于 0 到 100。某学生已经选了 001。给他再插 001、插不存在的 999、给另一门已存在且尚未选的课登记 110 分，各会触发什么约束？

    ??? success "答案"

        第一项违反组合主键，已有同一学生加课程。第二项违反课程外码。第三项违反成绩 CHECK。若尚无成绩而题设允许，NULL 可作为未知值。

??? question "Q3. 字符通配与前导零"

    区分 `sname LIKE '欧阳_'` 和 `sname LIKE '欧阳%'`。Course 的课号按文本保存，用 `cno='2'` 能选中课号 `'002'` 吗？

    ??? success "答案"

        前者只取三字全名，得到欧阳明。后者两人都符合，还得到欧阳小明。按字符课程号比较，`'2'` 与 `'002'` 不等，不能用数值 2 混淆两门课程。

??? question "Q4. COUNT 遇到 NULL 和重复"

    组内成绩依次为 90、NULL、90，写 COUNT(*)、COUNT(grade)、COUNT(DISTINCT grade)、AVG(grade) 的结果。

    ??? success "答案"

        依次为 3、2、1、90。两个有值行都计入非空计数，去重计数只保留一种 90。AVG 用两项求平均。

??? question "Q5. 改用课程号分组"

    `SC(sno,cno,grade)` 每次选课占一行。000101 的 c1、c2、c3 分别得 90、85、80 分，010101 的 c1、c2 分别得 85、75 分，020101 只选了 c3，得 80 分。按 `cno` 分组，列出各课均分。

    ??? success "答案"

        | cno | 成绩 | 平均 |
        |---|---|---:|
        | c1 | 90、85 | 87.5 |
        | c2 | 85、75 | 80 |
        | c3 | 80、80 | 80 |

        查询用 `SELECT cno,AVG(grade) FROM SC GROUP BY cno`。分组列和输出列应一起改。

??? question "Q6. 左外连接保留所有学生"

    学生表只有李勇、刘晨、王敏、张立。李勇三门成绩为 92、85、88，刘晨两门为 90、80，另两人未选课。按学号把 `Student` 左连接到 `SC`，要求所有学生都出现，但只附 90 分及以上的选课行。分数条件应该写在哪？结果有几行？

    ??? success "答案"

        把条件加在 ON，保持 Student 在左。李勇保留 1 门，刘晨保留 2 号课一门，王敏与张立各补一行 NULL，合计 4 行。写在 WHERE 则只余 2 行达到分数的选课记录。

??? question "Q7. 自身连接查先修课"

    004 的直接先修为 003，003 的直接先修为 001。写出 004 的间接先修，以及 SQL 的连接条件。

    ??? success "答案"

        间接先修为 001。用 `Course d1 JOIN Course d2 ON d1.pcno=d2.cno`，筛 `d1.cno='004'`，输出 d2.pcno。

??? question "Q8. 比名册中所有人的年龄都大"

    候选年龄 23，被比较的列为 18、20、NULL。`23 > ALL(...)` 可通过 WHERE 吗？如果该列是空集合呢？

    ??? success "答案"

        含 NULL 时比较有 UNKNOWN 且其余比较为真，结果 UNKNOWN，不能通过 WHERE。空集合中没有一次违反，全称为真。用 SQLite 改写 WHERE 时可检查“不存在值为 NULL、或候选值不大于它的行”。

??? question "Q9. 选了课但没有成绩算不算未选"

    练习库中，200105 已登记 005 的选课，但该行 grade 为 NULL。用 SQL 分别查询“这名学生未选 005”和“这名学生选了 005 但未评分”，并判断哪个条件为真。

    ??? success "答案"

        未选用 `NOT EXISTS` 搜相应的选课行。200105 有该行，所以结论为否。未评分在 005 的选课记录中用 `grade IS NULL`；本题得到真。

??? question "Q10. UNION ALL 的重复行"

    左查询单列输出 1、1，右查询输出 1、2。用 UNION 和 UNION ALL 分别得到几行？INTERSECT 与 EXCEPT 各有哪些值？

    ??? success "答案"

        UNION 有 2 行即 1、2。UNION ALL 有 4 行，其中 1 三次。INTERSECT 给 1，左 EXCEPT 右为空。这里说的是内容，若需要特定输出顺序再排序。

??? question "Q11. 双重否定中的空目标课程"

    Student 一共 7 人，其中 200107 一门课也没选。从全体学生中找出“至少选了 200107 所选的全部课程”的人，包括他自己在内，有几人符合？

    ??? success "答案"

        全部 7 人。目标课程集合为空，没有一门目标课能成为缺项。

??? question "Q12. 航班图里再加一段"

    已有直飞航线 A→B、B→C、C→D、A→C，现在新增 D→E。允许中转，与原来相比多了哪些有向可达点对？

    ??? success "答案"

        D→E 是新直接对。已有到 D 的 A、B、C 也能再到 E，新增 A→E、B→E、C→E。合计新增 4 对，没有旧对消失。

??? question "Q13. 对样例手算 HAVING 与 COUNT"

    `SC` 中同一学生每门课只有一行。200101 选了 001、005、008，202601 选了 001、002、003、004、005、006、008 和 `'2'`，200103 选了 001、005，200104 选了 003、005 和 `'2'`，200105 和 200106 各选了 005，其中 200105 的成绩为 NULL。课号按文本存。

    按学号统计选课数，只保留至少选 4 门的人。成绩为 NULL 的选课行算不算一门？

    ??? success "答案"

        用 `GROUP BY sno HAVING COUNT(*)>=4`。本例只有 202601，选 8 门。门数取决于是否有选课行，所以未评分的选择依然计入其所属组。
