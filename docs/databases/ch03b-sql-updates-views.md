# 第3章 关系数据库标准语言 SQL（下）

<div class="chapter-meta">建议学时：3 h｜重要度：★★★★★（推断）</div>

## 本章导航

- **掌握** 插入、修改、删除，视图的定义、作用、查询和更新条件。
- **了解** 嵌入式 SQL 和动态 SQL，能跟踪游标的声明、打开、提取和关闭。
- **前置知识** [SQL 上篇](ch03-sql.md)的基本表、完整性约束、连接与分组。可执行语句使用 SQLite 复算，本节的其他方言标明仅语法或语义核对。

```mermaid
flowchart LR
    A["SELECT 先确认目标行"] --> B["INSERT、UPDATE、DELETE"]
    A --> C["CREATE VIEW 保存查询定义"]
    C --> D["检查更新限制与视图依赖"]
    A --> E["宿主变量绑定查询参数"]
    E --> F["游标逐行交给宿主程序"]
```

## 3.4 数据更新

本节的更新和视图题从下列同一套初始数据出发。每题单独演算。`Student(sno,sname,age,sex,dept)` 中 `sno` 是主码，`sname` 非空，`dept` 缺省为“待定”。`Course(cno,cname)` 中 `cno` 是主码。`SC(sno,cno,grade)` 的主码是 `(sno,cno)`，前两列是引用学生与课程的外码。编号按文本保存，所以 `'001'` 和 `'1'` 是不同课号。

| sno | sname | age | sex | dept | SC 中的 (cno,grade) |
| --- | --- | ---: | --- | --- | --- |
| 200101 | 左彼 | 20 | 男 | 信息系 | (001,83)、(008,70)、(1,89) |
| 200102 | 周敏 | 19 | 女 | 信息系 | (001,95)、(008,90)、(1,94) |
| 200103 | 李青 | 21 | 男 | 数学系 | (008,80)、(1,92) |
| 200104 | 王宁 | 22 | 女 | 信息院 | (008,80)、(1,88) |

四门课的 `(cno,cname)` 是 `(001,数据库)`、`(008,逻辑)`、`(1,程序设计)`、`(009,数据实训)`。`009` 无选课。

### INSERT 插入

**插入**（insert）用 `INSERT INTO 表名 (列...) VALUES (值...)`，值和显式列清单按位置对齐。省略列清单时要按表定义顺序给出完整元组。未指定的列取定义的默认值（default），无默认值时为 `NULL`；不符合约束时写入失败。`VALUES` 也可改成 `SELECT`，逐行插入查询结果。

!!! example "例题 3.14｜插入单行与查询结果"

    插入学生王雪，再把学生平均成绩至少 90 的学号、姓名、均分写入 `st1_grade(gno,name,avg)`。演示显式列清单与子查询结果。

    ??? success "解答"

        ```sql
        INSERT INTO Student (sno, sname, age, sex, dept)
        VALUES ('200510', '王雪', 20, '女', '英语系');

        INSERT INTO st1_grade (gno, name, avg)
        SELECT s.sno, s.sname, AVG(sc.grade)
        FROM Student AS s JOIN SC AS sc ON sc.sno = s.sno
        GROUP BY s.sno, s.sname
        HAVING AVG(sc.grade) >= 90;
        ```

        | 步骤 | 对象 | 结果 |
        | --- | --- | --- |
        | 1 | Student | 由 4 行变 5 行，新增学号 200510 |
        | 2 | 连接后分组 | 周敏三门成绩为 95、90、94，均分为 93 |
        | 3 | 只留均分至少 90 的组 | `st1_grade` 新增 `(200102,周敏,93)`。王雪无选课，连接中没有她 |

         可用完整 `VALUES`，也可显式列名。这里在 `HAVING` 直接写 `AVG(sc.grade)`，避免不同方言对均分别名支持不一致。

### UPDATE 修改

**修改**（update）用 `UPDATE 表名 SET 列=表达式 [WHERE 条件]`。可用逗号指定多列。先明确命中哪些行，再对这些行求表达式。无 `WHERE` 会修改全表。

!!! example "例题 3.15｜按条件改成绩"

    以已经创建的选课表为基础做两项修改：左彼的 001 成绩改为 0。008 课程成绩低于本课程修改前平均值的学生提高 5%。

    ??? success "解答"

        ```sql
        UPDATE SC
        SET grade = 0
        WHERE cno = '001'
          AND sno = (SELECT sno FROM Student WHERE sname = '左彼');

        UPDATE SC
        SET grade = grade * 1.05
        WHERE cno = '008'
          AND grade < (SELECT AVG(grade) FROM SC WHERE cno = '008');
        ```

        | 步骤 | 作用范围 | 状态 |
        | --- | --- | --- |
        | 1 | 由姓名找到学号 200101 | 只改 001，对应成绩由 83 变 0 |
        | 2 | 先算 008 课的比较基准 | $(70+90+80+80)/4=80$ |
        | 3 | 只留低于 80 的 008 记录 | 200101 命中，$70\times1.05=73.5$ |
        | 4 | 检查边界与其他课程 | 008 的 90、80、80 保持原值，其他课程不受第二条语句影响 |

        两处 `cno='008'` 分工不同。括号内的一处先把 008 的四条成绩送入 `AVG`，算得 80。外层的一处把可改动的行限定在 008，再用每行旧成绩比 80，两个 80 都因严格小于而落选。最后只对命中的 70 执行 `SET`，提高 5% 就是保留原分再加原分的 5%。

        第一条按本节的标量子查询写法，假设“左彼”仅匹配一人。若名字无法唯一定位，优先用学号。第二条比较和更新的范围都限定在 008。

### DELETE 删除

**删除**（delete）用 `DELETE FROM 表名 [WHERE 条件]`，作用对象是行。无 `WHERE` 删除所有元组，表定义仍存在。`DROP TABLE` 删除表对象及其数据，选项与依赖行为按 DBMS 方言。

!!! example "例题 3.16｜查人数与删除选课不足的课程"

    写出查询，找选课人数少于 10 人的课。再检查零人课及有外码引用时的处理。

    ??? success "解答"

        ```sql
        DELETE FROM Course
        WHERE cno IN (
            SELECT cno
            FROM SC
            GROUP BY cno
            HAVING COUNT(*) < 10
        );
        ```

        | 课号 | SC 中存在的行数 | 子查询是否输出 |
        | --- | ---: | --- |
        | 001 | 2 | 是 |
        | 008 | 4 | 是 |
        | 1 | 4 | 是 |
        | 009 | 0 | 否，SC 分组根本没有此组 |

        若题意包括 0 人，改为从 `Course LEFT JOIN SC` 分组，使用 `COUNT(sc.sno)`。外连接会给 0 人课一个补空的行，`COUNT(*)` 反而会把它算作 1。

        ```sql
        SELECT c.cno
        FROM Course AS c LEFT JOIN SC AS sc ON sc.cno = c.cno
        GROUP BY c.cno
        HAVING COUNT(sc.sno) < 10
        ORDER BY c.cno;
        ```

        此查询找到四门课。本例的删除语句在默认外码限制下会因课程尚被 SC 引用而失败。若业务规则明确允许级联删除（cascading delete），配置 `ON DELETE CASCADE` 后，原语句删除三个命中的课及其选课记录，留下 009。也可以先保存目标课号，事务中先删关联记录，再删课程。

!!! tip "考点（推断）"

    把更新与取数分开检查：先写条件或子查询预览命中行，再检查写后主码、外码和字段约束。对零行分组和缺省值单独做判断。

<p class="src">📄 课件 ch3 p.121–125</p>

## 3.5 视图

**视图**（view）是保存查询定义的虚表，来源可为基本表、视图或两者组合。查询时，数据库系统用定义解释视图。它可隐去复杂连接与计算，给不同用户不同的数据边界，配合权限限制可见内容，还能使表结构调整后的查询接口保持稳定。

!!! example "例题 3.17｜用视图恢复被垂直拆分的表"

     将 `stud(sno,sname,sex,age,dept,…,degree)` 拆成 `st1(sno,sname)` 与 `st2(sno,sex,age,dept,…,degree)`。用连接视图提供旧结构。练习数据取两张表同学号的记录。

    ??? success "解答"

        | 步骤 | 处理 |
        | --- | --- |
        | 1 | `st1` 提供 `(200101,左彼)`，`st2` 提供 `(200101,男,20,信息系,学士)` |
        | 2 | 使用 `st1.sno=st2.sno` 连接 |
        | 3 | 按旧结构列顺序投影，得到 `(200101,左彼,男,20,信息系,学士)` |

        `st1` 提供姓名，`st2` 提供其余字段，双方只在学号相等时拼成同一个人的记录。选择列按旧接口的顺序显式列出，学号仍排在姓名前。

        ```sql
        CREATE VIEW st_view AS
        SELECT st1.sno, st1.sname, st2.sex, st2.age, st2.dept, st2.degree
        FROM st1 JOIN st2 ON st1.sno = st2.sno;

        SELECT sno, sname, sex, age, dept, degree
        FROM st_view;
        ```

        参考图记视图名为 `st-view`，此处以 `st_view` 便于直接执行。列名与顺序显式给出。拆分后，各原学号在两表都恰有一行时，内连接视图能恢复示例列上的原结构和数据。若某侧缺行会漏人，键重复则可能产生多行。更新还须符合该 DBMS 对连接视图的规则。

### 创建、查询和删除视图

`CREATE VIEW V [(列名…)] AS SELECT …` 的列名清单与查询输出列一一对应。若选出重复列名或计算式，显式命名能明确接口；直接取各列时可沿用原名。按课程用法将排序放在外层查询，并要求定义中不写 `ORDER BY`、`DISTINCT`。后续关于 `DISTINCT` 的更新限制适用于允许定义这类视图的系统。

行列子集视图（row and column subset view）从单表选行选列，本节强调保留键。`WITH CHECK OPTION` 要求经视图新增、修改的行仍满足视图谓词。SQLite 不支持这个语法，下列定义仅语法核对。

```sql
CREATE VIEW D_Student AS
SELECT sno, sname, age
FROM Student
WHERE dept = '信息院'
WITH CHECK OPTION;
```

在允许写入且可映射到基表的实现中，试图通过该视图写入不满足“信息院”的行，会被检查拒绝。SQLite 可创建去掉末行的查询视图。视图安全也要靠相应的用户和权限控制。

!!! example "例题 3.18｜创建和查询四种视图"

    用第 3.4 节开头完整列出的初始练习库。先建立信息系学生选修课程 1 的视图，再只留成绩至少 90 的行。分别建立两个新视图，一个按 2026 − 年龄列出生年，另一个按学号统计平均分。写出四个视图的查询结果。

    ??? success "解答"

        ```sql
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
        ```

        | 步骤 | 查询对象 | 输出 |
        | --- | --- | --- |
        | 1 | `IS_S1` 按 sno 排序 | `(200101,左彼,89)`、`(200102,周敏,94)` |
        | 2 | `IS_S2` | 追加 `grade>=90` 后，只留 `(200102,周敏,94)` |
        | 3 | `BT_S` 按 sno 排序 | 出生年依次 2006、2007、2005、2004 |
        | 4 | `S_G` 按 sno 排序 | 均分依次 $242/3$、93、86、84 |

        `sbirth` 是由表达式得到的虚拟列（derived column）。在这道题中用 `2026-age` 近似表示出生年份。`S_G` 是分组视图（grouped view），每个学号一行。DBMS 执行视图查询时取得定义、结合外层条件并改写到基表，这个过程称**视图消解**（view resolution）。

        按依赖次序删除，用 `DROP VIEW IS_S2`，再用 `DROP VIEW IS_S1`。删除的是定义，基表数据仍可查询。部分数据库支持 `DROP VIEW 名称 CASCADE` 或 `RESTRICT`，分别关联删除依赖视图或在存在相关依赖时拒绝删除。在 SQLite 中这两个后缀仅作语法核对。

### 哪些视图的写入可能受限

| 本例的情况 | 读题时怎样判 |
| --- | --- |
| 由两张及以上基表导出 | 修改一行可能没有唯一的基表映射，本节按不可更新 |
| 列是表达式或常数 | 本节按不可 INSERT、UPDATE，但可 DELETE |
| 含聚集函数、GROUP BY 或 DISTINCT | 结果行往往对应多条基表记录，本节按不可更新 |
| 内层查询还用到导出视图的同一个基本表 | 按本节的约定列为不可更新 |
| 从不可更新的视图再导出 | 本节按层叠不可更新 |

不同 DBMS 的规则有区别。前表给出本节用于判断的这一组规则。SQLite 默认的视图只读，试图直接更新 `BT_S` 或 `S_G` 会报错。`INSTEAD OF` 触发器是 SQLite 可定义写入行为的一种方式，留到完整性一章阅读。

!!! tip "考点（推断）"

    做视图题时分别检查“能否定义”“结果有哪些行”“能否写入”。写删除题时从依赖视图往基本视图逐步处理。

<p class="src">📄 课件 ch3 p.126–137</p>

## 3.6 嵌入式与动态 SQL

### 宿主程序与 DBMS 怎样交换数据

在终端直接发语句是交互式 SQL（interactive SQL）。把语句嵌入 C、Java 等宿主语言（host language），由程序控制执行时机、循环和结果后处理，就是**嵌入式 SQL**（embedded SQL）。本例的预编译方案将 SQL 片段改写成调用，交宿主编译器编译并与数据库库链接。另一方案是扩充宿主语言编译器以识别 SQL。

| 交换内容 | 本节写法与用途 |
| --- | --- |
| 语句边界 | C 例用 `EXEC SQL ...;`，某些宿主用 `END-EXEC`；Java 例用 `#SQL {...}` |
| 参数和结果 | 主变量（host variable）先在 `BEGIN DECLARE SECTION` 至 `END DECLARE SECTION` 之间声明，在 SQL 语句中写 `:变量名`。输入变量交参数，输出变量收数据 |
| 执行状态 | `SQLSTATE` 是五字符的状态码。宿主语言可通过条件或本节的 `WHENEVER` 处理状态 |
| 多行结果 | **游标**（cursor）连接结果集和宿主变量，一个 `FETCH` 把一行交给程序 |

此嵌入式 SQL 方言用 `CONNECT TO 数据库 USER 用户` 建立连接。说明性语句包含主变量与游标声明，可执行语句包含数据定义、查询、修改与控制。`WHENEVER SQLERROR`、`WHENEVER SQLWARNING`、`WHENEVER NOT FOUND` 可配 `GOTO`、`CONTINUE` 或 `CALL`。常见五字符状态表示中，`00000` 是成功，`02000` 是无数据。课件还提到用正负数和 100 表示状态，这属于数值状态码的写法。做题时分清错误、警告和无数据三类事件，再写对应动作。以上宿主包装和连接语法仅语法核对，SQLite 复算使用参数绑定和游标接口。

### 游标逐行取得结果

本节区分两个情况。DDL、普通更新与单记录 `SELECT ... INTO` 可按其规则不用游标。多行查询或对游标当前行的更新、删除要先用游标定位。

| 次序 | 游标动作 | 位置与结果 |
| --- | --- | --- |
| 1 | `DECLARE 游标 CURSOR FOR SELECT …` | 绑定查询，尚未执行。先声明再使用，同名游标不重复声明 |
| 2 | `OPEN 游标` | 执行关联查询并开启迭代，当前位置在首个元组之前 |
| 3 | `FETCH 游标 INTO :变量…` | 把位置推进一行，并将该行的列按序赋给主变量 |
| 4 | 重复 `FETCH` | 无下一行时处理 `NOT FOUND`，退出读取循环 |
| 5 | `CLOSE 游标` | 结束使用并释放其资源 |

打开游标后只是准备好了结果。宿主变量还没有接收到第一行，必须执行一次 `FETCH`，指针才到第一行并把列值写入变量。下次 `FETCH` 会读取下一行并覆盖这些变量，所以输出一行后才能再推进。如果查询未指定 `ORDER BY`，哪一行先读到由执行结果决定。需要用固定顺序复现过程时，在游标绑定的查询中加排序。

!!! example "例题 3.19｜游标逐行读选课结果"

    声明游标 `YOBO`，查询学期 `F2023`、课程 `CS315` 的学号和成绩，按学号排序。跟踪筛选、打开游标及每次读取后两个宿主变量的值。

    | Sno | Cno | Semester | Grade |
    | --- | --- | --- | --- |
    | 1111111111 | CS315 | F2022 | A |
    | 1111111111 | CS315 | F2023 | B |
    | 1111111111 | CS306 | F2023 | A |
    | 2222222222 | CS315 | F2023 | B |
    | 5555555555 | CS315 | F2024 | B |
    | 6666666666 | CS305 | F2025 | A |

    ??? success "解答"

        下列配合宿主变量的查询在 SQLite 通过命名参数复跑。`ORDER BY` 用于明确本例展示次序。

        ```sql
        -- check: yobo
        SELECT Sno, Grade
        FROM SC
        WHERE Cno = :HCno AND Semester = :HSemester
        ORDER BY Sno;
        ```

        `HCno` 保存课程号，所以按 `Cno=:HCno` 比较，再检查学期是否相符。宿主变量类型须容纳完整课程号、学期及成绩，不能用单个字符承载几个字符的编号。

        原表只有第 2、4 行同时匹配学期和课程。第 1 行虽也是 CS315，学期为 F2022，查询时已被排除。第 3 行在 F2023，但课号为 CS306。游标只看查询输出的两行，读下一行时不必扫过原表中被排除的第 3 行。

        | 步骤 | 游标动作 | 位置与宿主变量 |
        | --- | --- | --- |
        | 1 | 声明 `YOBO`，绑定 `HCno=CS315`、`HSemester=F2023` | 准备两个筛选条件 |
        | 2 | `OPEN YOBO` | 执行查询和排序，指针在结果集第一行之前，`HSno` 和 `Hgrade` 还未接到结果 |
        | 3 | `FETCH YOBO INTO :HSno,:Hgrade` | 读结果集第 1 行（原表第 2 行），两个变量分别为 `1111111111`、`B` |
        | 4 | 再次 `FETCH` | 读结果集第 2 行（原表第 4 行），分别为 `2222222222`、`B`，覆盖上一轮的值 |
        | 5 | 第三次 `FETCH` | 无下一行，收到 `NOT FOUND`，不再使用变量输出 |
        | 6 | `CLOSE YOBO` | 释放游标 |

        本例的完整调用结构可用同样的步骤读。先声明 `uid, st_no, c_no, sc_grade`，以 `uid` 建立连接，为 `cu1` 声明 `SELECT sno,cno,grade FROM SC WHERE sno=:st_no`。宿主读入学号后打开游标，循环 `FETCH cu1 INTO :st_no,:c_no,:sc_grade` 并输出，`NOT FOUND` 时退出循环。最后关闭游标、提交和断开连接。以开头练习库和学号 200102 执行该查询，可得到 `(200102,001,95)`、`(200102,008,90)`、`(200102,1,94)`。宿主包装仅语法核对，查询结果已复算。

### 运行时决定语句

静态 SQL（static SQL）的语句结构在程序中预先写定。**动态 SQL**（dynamic SQL）的部分条件、引用对象、甚至整条语句可在运行时确定。本节给出直接执行、带动态参数及返回集合的动态查询三种方式。前两种可执行无结果集的语句；返回多行时仍可用游标交给宿主。

1. 确定模板，给待定数据值留参数位置。若运行时选表名等对象，则在程序预定的对象中选取，将对象标识符写进模板。
2. 这里用 `PREPARE 语句名 FROM :文本主变量` 让 DBMS 处理语句，得到可执行表示。
3. 用 `EXECUTE` 执行，按模板传入参数。返回集合时建立游标并读取。

本节的 `PREPARE`、`EXECUTE` 是宿主接口语法，本页仅核对。SQLite 的对应操作由程序接口完成。例如将 `SELECT sno,grade FROM SC WHERE cno=:course ORDER BY sno` 交给数据库，并将 `course` 绑定为 `'008'`，得到 `(200101,70)`、`(200102,90)`、`(200103,80)`、`(200104,80)`。参数代替数据值，表名和列名属于语句结构。

### SPJ 课后作业

!!! example "例题 3.20｜供应商数据库的 11 条 SQL"

     给出供应商 `S(SNO,SNAME,STATUS,CITY)`、零件 `P(PNO,PNAME,COLOR,WEIGHT)`、工程 `J(JNO,JNAME,CITY)` 和供货 `SPJ(SNO,PNO,JNO,QTY)`。完成 11 项查询及更新。各项更新都从原始数据独立开始。

    本例的三个实体表如下。`SNO`、`PNO`、`JNO` 是各自主码。`SPJ` 用这三列组合作主码，各列分别参照对应实体表。

    | SNO | SNAME | STATUS | CITY |
    | --- | --- | ---: | --- |
    | S1 | 精益 | 20 | 天津 |
    | S2 | 盛锡 | 10 | 北京 |
    | S3 | 东方红 | 30 | 北京 |
    | S4 | 丰泰盛 | 20 | 天津 |
    | S5 | 为民 | 30 | 上海 |

    | PNO | PNAME | COLOR | WEIGHT |
    | --- | --- | --- | ---: |
    | P1 | 螺母 | 红 | 12 |
    | P2 | 螺栓 | 绿 | 17 |
    | P3 | 螺丝刀 | 蓝 | 14 |
    | P4 | 螺丝刀 | 红 | 14 |
    | P5 | 凸轮 | 蓝 | 40 |
    | P6 | 齿轮 | 红 | 30 |

    | JNO | JNAME | CITY |
    | --- | --- | --- |
    | J1 | 三建 | 北京 |
    | J2 | 一汽 | 长春 |
    | J3 | 弹簧厂 | 天津 |
    | J4 | 造船厂 | 天津 |
    | J5 | 机车厂 | 唐山 |
    | J6 | 无线电厂 | 常州 |
    | J7 | 半导体厂 | 南京 |

    | SPJ 的 SNO | 各行 (PNO,JNO,QTY) |
    | --- | --- |
    | S1 | (P1,J1,200)、(P1,J3,100)、(P1,J4,700)、(P2,J2,100) |
    | S2 | (P3,J1,400)、(P3,J2,200)、(P3,J4,500)、(P3,J5,400)、(P5,J1,400)、(P5,J2,100) |
    | S3 | (P1,J1,200)、(P3,J1,200) |
    | S4 | (P5,J1,100)、(P6,J3,300)、(P6,J4,200) |
    | S5 | (P2,J4,100)、(P3,J1,200)、(P6,J2,200)、(P6,J4,500) |

    请写 SQL，前七问还要根据表中的数据核对结果。“上海产”和“天津产”按供应商所在城市判断。

    1. 列出供应商姓名和城市。
    2. 列出零件名、颜色和重量。
    3. 哪些工程用过 S1 的货？
    4. J2 用了哪些零件？列出名称及各自的总量。
    5. 哪些零件由上海厂商供应？给出零件号。
    6. 哪些工程用过上海产零件？给出工程名。
    7. 哪些工程没有用过天津产零件？给出工程号。
    8. 把所有红色零件改成蓝色。
    9. 把 S5 给 J2 供的 P6 改由 S3 供应。
    10. 删除 S2 及其全部供货记录。
    11. 按 `(SNO,JNO,PNO,QTY)` 的次序插入 `(S2,J6,P4,200)`。

    ??? success "解答"

        **① 姓名和城市，② 零件名、颜色和重量。** 两问直接投影需要的列。

        ```sql
        SELECT SNAME, CITY FROM S ORDER BY SNO;
        SELECT PNAME, COLOR, WEIGHT FROM P ORDER BY PNO;
        ```

        ① 依次得到 `(精益,天津)`、`(盛锡,北京)`、`(东方红,北京)`、`(丰泰盛,天津)`、`(为民,上海)`。② 依次得到 `(螺母,红,12)`、`(螺栓,绿,17)`、`(螺丝刀,蓝,14)`、`(螺丝刀,红,14)`、`(凸轮,蓝,40)`、`(齿轮,红,30)`。

        **③ 使用 S1 供货的工程号，④ J2 的各种零件名及数量。** ③ 按供应商筛后去掉重复工程号。④ 按零件号和名称汇总供货数量，同一种零件如果有多家供应也会合在一组。

        ```sql
        SELECT DISTINCT JNO
        FROM SPJ
        WHERE SNO = 'S1'
        ORDER BY JNO;

        SELECT p.PNAME, SUM(spj.QTY) AS qty
        FROM SPJ AS spj JOIN P AS p ON spj.PNO = p.PNO
        WHERE spj.JNO = 'J2'
        GROUP BY p.PNO, p.PNAME
        ORDER BY p.PNO;
        ```

        ③ 得 J1、J2、J3、J4。④ 得 `(螺栓,100)`、`(螺丝刀,200)`、`(凸轮,100)`、`(齿轮,200)`。

        **⑤ 上海厂商供应的零件号，⑥ 使用上海产零件的工程名。** 先按城市找供应商，再经供货记录定位相应对象。本解沿用题目给出的字段，把“上海产”和“天津产”理解为由当地供应商供货。零件表没有产地列，按真实制造地筛选需要另给产地数据。

        ```sql
        SELECT DISTINCT spj.PNO
        FROM SPJ AS spj JOIN S AS s ON spj.SNO = s.SNO
        WHERE s.CITY = '上海'
        ORDER BY spj.PNO;

        SELECT j.JNAME
        FROM J AS j
        WHERE EXISTS (
            SELECT 1 FROM SPJ AS spj JOIN S AS s ON spj.SNO = s.SNO
            WHERE spj.JNO = j.JNO AND s.CITY = '上海'
        )
        ORDER BY j.JNO;
        ```

        ⑤ 得 P2、P3、P6。⑥ 得三建、一汽、造船厂。

        **⑦ 没有使用天津产零件的工程号。** 从工程全集逐个排除存在天津供货的项目。

        ```sql
        SELECT j.JNO
        FROM J AS j
        WHERE NOT EXISTS (
            SELECT 1 FROM SPJ AS spj JOIN S AS s ON spj.SNO = s.SNO
            WHERE spj.JNO = j.JNO AND s.CITY = '天津'
        )
        ORDER BY j.JNO;
        ```

        得 J5、J6、J7。天津供应商的供货覆盖 J1、J2、J3、J4。没有供货记录的 J6、J7 也符合题意。

        **⑧ 红色改蓝色，⑨ 把 S5 对 J2 的 P6 供货改由 S3。**

        ```sql
        UPDATE P SET COLOR = '蓝' WHERE COLOR = '红';

        UPDATE SPJ SET SNO = 'S3'
        WHERE SNO = 'S5' AND JNO = 'J2' AND PNO = 'P6';
        ```

        ⑧ 修改 P1、P4、P6 共 3 行。改后 P2 为绿，其余为蓝。⑨ 修改一行，得到 `(S3,P6,J2,200)`，不改变供货数量。非目标的 `(S5,P6,J4,500)` 保留。

        **⑩ 删除 S2 及其供货，⑪ 插入题给供货元组。** 先删引用方再删被引用方，使用一次事务使两次删除共同完成。

        ```sql
        BEGIN;
        DELETE FROM SPJ WHERE SNO = 'S2';
        DELETE FROM S WHERE SNO = 'S2';
        COMMIT;
        ```

        ⑩ 从 SPJ 删 6 行和从 S 删 1 行，分别剩 13 行和 4 行。

        ```sql
        INSERT INTO SPJ (SNO, JNO, PNO, QTY)
        VALUES ('S2', 'J6', 'P4', 200);
        ```

        ⑪ 题面元组的排列是 `(S2,J6,P4,200)`。在 `INSERT` 中显式匹配此列顺序，按表自身顺序查到 `(S2,P4,J6,200)`。以原始数据独立执行时插入成功，SPJ 由 19 行变为 20 行。若在 ⑩ 后顺序执行，S2 已不存在，启用外码检查时 ⑪ 会被拒绝。

!!! tip "考点（推断）"

    SPJ 题先分清实体表和联系表。查询“没有使用”以工程为全集。更新先用完整键定位行，插入逐列核对题面顺序，跨表删除检查引用方向。

<p class="src">📄 课件 ch3 p.138–164</p>

## 本章小结

- `INSERT` 对齐显式列和值，`UPDATE` 明确修改范围，`DELETE` 作用于行。零行分组、缺省值与外码决定边界结果。
- 视图是查询接口，消解后在基表执行。写入限制、`WITH CHECK OPTION` 与删除依赖选项按本节的约定及所用 DBMS 区分。
- 游标按声明、打开、提取、关闭的顺序处理多行结果。动态 SQL 在运行时确定语句，参数用于绑定值。
- SPJ 用键连接实体和供货事实，否定查询先定全集，跨表更新注意事务与外码。

## 自测题

??? question "Q1. 部分列怎样插入"

    `Student(sno,sname,age,sex,dept)` 中学号是主码，姓名非空且无默认值，年龄和性别可空且未指定默认值，院系默认为“待定”。插入一位新生，执行 `INSERT INTO Student (sno,sname) VALUES ('200511','陈一');`。没写出的三列各是什么值？如果只给学号呢？

    ??? success "答案"

        age 与 sex 都为 `NULL`，dept 为定义的默认值“待定”。只给学号时，sname 无默认值且有非空约束，插入被拒绝。

??? question "Q2. 插入满足另一均分门槛的组"

    按学号分组，把均分至少 85 的学生写入 `st1_grade(gno,name,avg)`。200101 左彼的成绩为 83、70、89，200102 周敏为 95、90、94，200103 李青为 80、92，200104 王宁为 80、88。最终插入哪些行？

    ??? success "答案"

        | gno | name | avg |
        | --- | --- | ---: |
        | 200102 | 周敏 | 93 |
        | 200103 | 李青 | 86 |

        分组条件在求出各学号的均分后才判断。左彼约 80.67，王宁 84。

??? question "Q3. 均值边界和更新范围"

    008 号课四人的成绩依次为 200101 得 70、200102 得 90、200103 得 80、200104 得 80。以更新前的全班均分为准，原来只给低于均分的人调高 5%，现在改为低于或等于均分。各人的成绩会变成多少？

    ??? success "答案"

        | sno | 更新前 | 更新后 |
        | --- | ---: | ---: |
        | 200101 | 70 | 73.5 |
        | 200102 | 90 | 90 |
        | 200103 | 80 | 84 |
        | 200104 | 80 | 84 |

        修改前均分仍为 80，两条原来等于均分的成绩也命中。其他课程不变。

??? question "Q4. 找零人课并删除"

    `Course(cno,cname)` 有课号 `'001'`、`'008'`、`'1'`、`'009'`。`SC(sno,cno,grade)` 的课号去重后只有 `'001'`、`'008'`、`'1'`。课号按文本存。请写一条 SQL 删除无人选的课，并预测 Course 还剩哪些行。

    ??? success "答案"

        ```sql
        DELETE FROM Course
        WHERE NOT EXISTS (SELECT 1 FROM SC WHERE SC.cno = Course.cno);
        ```

        只删 009，Course 剩 001、008、1。若不写条件则指定删除所有课的行，会受到外码约束。

??? question "Q5. 检查视图的行与写入条件"

    视图选出 `Student` 中 `dept='信息院'` 的 `sno,sname,age`，定义带 `WITH CHECK OPTION`。已知 200101 左彼 20 岁、200102 周敏 19 岁，两人都在信息系。200103 李青 21 岁，在数学系。200104 王宁 22 岁，在信息院。视图有哪些行？在支持该选项的可更新视图中，能通过它插入数学系学生吗？

    ??? success "答案"

        初始查询只得到 `(200104,王宁,22)`。在可更新且支持该选项的实现中，数学系不符合 `dept='信息院'`，不能经该视图写出这种行。

??? question "Q6. 用分组视图筛均分"

    视图 `S_G(sno,gavg)` 按学号汇总均分。四人的原始成绩为 200101（83、70、89）、200102（95、90、94）、200103（80、92）、200104（80、88）。写 SQL 查询均分超过 84 的学号和均分，按学号排序，并列出结果。

    ??? success "答案"

        ```sql
        SELECT sno, gavg FROM S_G WHERE gavg > 84 ORDER BY sno;
        ```

        得 `(200102,93)`、`(200103,86)`。达到 84 的王宁未超过 84。

??? question "Q7. 视图依赖与 DROP"

    基表 SC 现有 10 行，视图 `IS_S1` 使用 SC，`IS_S2` 又使用 `IS_S1`。不使用级联时，按什么顺序删除两个视图？操作结束后 SC 还有几行？

    ??? success "答案"

        先 `DROP VIEW IS_S2`，再 `DROP VIEW IS_S1`。两次移除的都是视图定义，初始 SC 仍有 10 行。

??? question "Q8. 游标打开后如何得到第一行"

    游标 `YOBO` 按课程号和学期筛选，返回学号、成绩。CS315 在 F2022 有 1 行、F2023 有 2 行、F2024 只有一行 `(5555555555,B)`，其余记录都属于别的课。将参数设为 CS315、F2024，`OPEN YOBO` 完成后主变量已有值吗？随后能成功 `FETCH` 几次？

    ??? success "答案"

        打开后游标位于第一行之前。第一次成功的 `FETCH` 才填输出主变量。F2024、CS315 只返回 `(5555555555,B)`，因此成功一次，第二次提取为无数据。

??? question "Q9. 动态 SQL 的参数位置"

    008 号课的 `(sno,grade)` 是 `(200101,70)`、`(200102,90)`、`(200103,80)`、`(200104,80)`。执行 `SELECT sno,grade FROM SC WHERE cno=:course AND grade>=:minimum ORDER BY sno`，绑定 `course='008'`、`minimum=90`，会返回什么？能把表名 SC 也换成占位参数吗？

    ??? success "答案"

        返回 `(200102,90)`。占位参数用于绑定数据值。表名是 SQL 结构的一部分，先由程序确定引用的对象再构造模板。

??? question "Q10. SPJ 同一零件有多条供货"

    `SPJ(SNO,PNO,JNO,QTY)` 中，J1 的全部供货按 `(供应商,零件,数量)` 列为 `(S1,P1,200)`、`(S2,P3,400)`、`(S2,P5,400)`、`(S3,P1,200)`、`(S3,P3,200)`、`(S4,P5,100)`、`(S5,P3,200)`。写 SQL 按零件号汇总 J1 使用的每种零件，列出结果。

    ??? success "答案"

        ```sql
        SELECT PNO, SUM(QTY) AS total
        FROM SPJ
        WHERE JNO = 'J1'
        GROUP BY PNO
        ORDER BY PNO;
        ```

        | PNO | total |
        | --- | ---: |
        | P1 | 400 |
        | P3 | 800 |
        | P5 | 500 |

??? question "Q11. 外码下能否按题号连做"

    `SPJ` 的供应商号、零件号和工程号分别引用 S、P、J。先删除 S2 的全部供货和 S2 本身，再向 SPJ 插入一行，表示 S2 给 J6 供应 200 件 P4。J6 与 P4 都存在，外码检查已启用。第二步能成功吗？

    ??? success "答案"

        不可。⑩ 已删除 S2，而 ⑪ 按明确列顺序写入的行仍引用 S2。需要先恢复合法的被参照行，或者像例题那样每问从初始库独立执行。
