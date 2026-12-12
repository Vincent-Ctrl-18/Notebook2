# 第5章 数据库完整性

<div class="chapter-meta">建议学时：4 h｜重要度：★★★★☆（推断）</div>

## 本章导航

- **掌握（推断）** 用 SQL 定义三类完整性、逐行判断修改结局、读外码动作与触发器。
- **理解（推断）** 理解命名约束、域与断言的用途，比较声明式约束和触发器。
- **了解（推断）** 索引检查的代价和触发器方言差异。
- **前置知识** [第2章 关系模型](ch02-relational-model.md)的键与完整性，[第3章 SQL 下篇](ch03b-sql-updates-views.md)的更新与视图。通用语句在 SQLite 复跑，方言差异单独标明。

```mermaid
flowchart LR
    A["用码区分行"] --> B["用外码约束引用"] --> C["用 CHECK 限制值"] --> D["触发器检查业务"]
```

## 5.0 完整性的概念和机制

数据录入会出现不合业务的值，系统故障可能丢失已经写过的数据，并发执行可能相互覆盖。**完整性**（integrity）要保证数据正确性（correctness）和相容性（consistency）：年龄等值符合现实语义，同一对象在不同表中的引用相互一致。安全性（security）关注哪些用户能执行哪些操作。用户有更新权限，仍可能提交不符合约束的值。

关系模式 $R$ 有一组完整性约束 $F$。对具体状态 $r$，要求 $F(r)$ 为真。静态约束（static constraint）检查一个状态，例如成绩范围。动态约束（dynamic constraint）比较更新前后，例如成绩不得下降。每条规则都应说明：

| 要素 | 要确定的问题 |
| --- | --- |
| 定义 | 通过主码、外码、CHECK 等表达哪种业务限制 |
| 检查 | 哪些 INSERT、UPDATE 或 DELETE 可能改变结果，检测哪些数据 |
| 违约处理 | 拒绝修改、级联、置空，或执行其他业务指定动作 |

大部分约束用数据定义语言（DDL）声明，随数据库模式进入数据字典。数据库状态改变时由 DBMS 按约束检查。

顺着教务系统录入一条选课记录，就能看清这几类约束的分工。老师要确认改的是哪一条选课，所以一名学生在同一门课的同一届记录只能出现一次。记录若指向系统里不存在的课程，即使学号和成绩都填齐了，也不能成为一条有效选课。学生和课程找得到之后，还要检查成绩有没有填、是否落在允许范围内。三次检查的对象依次是本行的身份、另一张表的对应行和本行填写的业务值。

<p class="src">📄 课件 ch5 p.2–9</p>

## 5.1 实体完整性

**实体完整性**（entity integrity）靠主码把每个元组和其他元组区别开来。单列主码的 `PRIMARY KEY` 可跟在列声明后，也可用表级 `PRIMARY KEY(Sno)`。**复合主码**（composite primary key）由若干列共同标识，只用一条表级约束，不能为各列分别设主码。

成绩表的身份由“谁选哪门课”确定。只知道学号找得到学生，仍需课号才能选中具体成绩。同一个学号跟不同课号可以组成多个键，同一课号也可与许多学号组合。判断重复时，把两个值成组比较，任一列变了就成了另一个键。判断非空则反过来，两个分量都要逐列检查，缺一个就无法完整定位。

!!! example "例题 5.1｜单列与组合主码"

    Student 有 Sno CHAR(9) 和非空的 Sname CHAR(20)，一人用一个学号。SC 有 Sno CHAR(9)、Cno CHAR(4) 和 Grade SMALLINT，同一人对一门课只存一行。分别定义主码。若 SC 已有 (230001,1,90)，从同样的初始状态分别尝试插入 (230001,2,80)、(230001,1,99) 和 (NULL,1,90)，判断每次能否插入。

    再查一个 B+ 树索引示例。根结点的分隔键为 51，左子结点的两个分隔键为 12、30。中间叶子含 15、20、25，右侧叶子含 30、41。键等于分隔键时走右侧分支。插入唯一键 25 前会读哪些结点？

    ??? success "解答"

        ```sql
        CREATE TABLE Student (
            Sno CHAR(9) PRIMARY KEY NOT NULL,
            Sname CHAR(20) NOT NULL
        );
        CREATE TABLE SC (
            Sno CHAR(9) NOT NULL,
            Cno CHAR(4) NOT NULL,
            Grade SMALLINT,
            PRIMARY KEY (Sno, Cno)
        );
        ```

        也可把 Student 的主码约束单写在表尾 `PRIMARY KEY(Sno)`。本例显式把主码分量标为 `NOT NULL`，使 SQLite 中普通表的实现也遵守本节的非空规则。

        | 已有数据 | 尝试新增 | 结果 |
        | --- | --- | --- |
        | SC 有 `(230001,1,90)` | `(230001,2,80)` | 完整组合不同，通过 |
        | SC 有 `(230001,1,90)` | `(230001,1,99)` | 主码重复，拒绝 |
        | SC 有 `(230001,1,90)` | `(NULL,1,90)` | 主码分量为空，拒绝 |

        | B+ 树查找步骤 | 判定 |
        | --- | --- |
        | 1. 根结点 `[51]` | $25<51$，进入左分支 |
        | 2. 中间结点 `[12,30]` | $12\le25<30$，进入中间分支 |
        | 3. 叶结点 `[15,20,25]` | 命中 25，拒绝插入 |

        共读取三层结点。这是本例索引路径，实际磁盘读次数还受缓存影响。

唯一索引把“撞不撞码”变成一次定位。只需沿 B+ 树的分隔键向下选择分支，到相应叶子查找完整键。若主码是组合键，索引按列次序比较整组值。本章例题只数逻辑上访问了几个结点，缓存命中时，实际读取磁盘的次数可以更少。

!!! tip "考点（推断）"

    题目问复合主码重复时，把两个键值写成一组再比。主码的每个分量都必须有值。

<p class="src">📄 课件 ch5 p.10–15</p>

## 5.2 参照完整性

**参照完整性**（referential integrity）要求外码（foreign key）找到有效目标。`FOREIGN KEY` 指明子表的列，`REFERENCES` 指明主表和目标键。`SC.Sno` 参照 Student，`SC.Cno` 参照 Course。Student、Course 是被参照表（referenced table），SC 是参照表（referencing table）。

| 哪一侧执行操作 | 可能违约的情形 | 判定与处理 |
| --- | --- | --- |
| 子表插入 | 新外码找不到主表记录 | 拒绝。业务也可先在同一事务中合法建立主表行，再插子表 |
| 子表修改外码 | 新外码找不到主表记录 | 拒绝。本节的递归处理须配合具体业务实现，DBMS 不自动捏造父记录 |
| 主表删除 | 被删主码仍被引用 | 按 `ON DELETE` 执行拒绝、级联或置空等 |
| 主表修改主码 | 旧值仍被引用 | 按 `ON UPDATE` 处理，同时检查新主码非空且唯一 |

子表外码若也是复合主码的一部分，改它既需检查父表对应值，也需检查修改后整个主码的唯一性。主表主码修改还可能让另一个子表受影响。一条记录也可能处于多层引用链的中间，此时级联继续影响下游。

判更新先问“哪一侧动了”。例如给学生登记一门新课时，系统沿选课记录的课程号去找课程。如果管理员反过来删除课程，则沿相反方向找仍引用这门课的选课记录。两个动作检查同一条外码，检查位置却相反。删学生与删课程也各走独立的外码，所以表的两条引用可以声明不同的处理动作。

!!! example "例题 5.2｜级联删除和更新四条选课"

     给出 `Student.Sno=230001` 被四条 SC 记录引用。假设另有学生 230002，SC 的四条记录为课程 1、2、3、4，成绩依次 90、80、75、86。分别从该初始状态考虑删除 230001 或把它改成 230123。

    ??? success "解答"

        | 主表动作与策略 | Student 结果 | 四条 SC 的结果 |
        | --- | --- | --- |
        | 删除＋拒绝（NO ACTION、RESTRICT） | 230001 保留 | 四行保留 |
        | 删除＋级联（CASCADE） | 删除 230001 | 四行一起删除 |
        | 更新＋拒绝 | 230001 保留 | 四行保留 |
        | 更新＋级联 | 主码改为 230123 | 四行 Sno 都改成 230123，课程与成绩保持 |
        | 删除或更新＋置空（SET NULL） | 若列可空才可采用 | 本例 Sno 属主码且非空，尝试置空会失败，原语句被拒绝 |

        第四行先按旧学号 230001 在 SC 里找到四条受影响记录，再把各行的 Sno 改成新学号。以课程 1 为例，`(230001,1,90)` 变成 `(230123,1,90)`，随后检查新组合 `(230123,1)` 能否作主码。本例的代码在 `REFERENCES Student(Sno)` 下写两个 `CASCADE`，在 `REFERENCES Course(Cno)` 下把删除写成 `NO ACTION`，因此删除学生和删除被引用的课要各找自己的外码规则。

        两条外码可以各选不同的策略。下面的示例假定已有 `Student`、`Course` 为前提。

        ```sql
        CREATE TABLE SC (
            Sno CHAR(9) NOT NULL,
            Cno CHAR(4) NOT NULL,
            Grade SMALLINT,
            PRIMARY KEY (Sno, Cno),
            FOREIGN KEY (Sno) REFERENCES Student(Sno)
                ON DELETE CASCADE ON UPDATE CASCADE,
            FOREIGN KEY (Cno) REFERENCES Course(Cno)
                ON DELETE NO ACTION ON UPDATE CASCADE
        );
        ```

外码动作还要通过子表自己的约束。例如，`SET NULL` 能保住学生记录，却要求专业号允许缺省。如果外码是主码的一部分，置空就会失败。`SET DEFAULT` 则把旧引用换成约定的默认值，默认值非空时也要有合法目标。`NO ACTION` 交由约束在规定时点检查，`RESTRICT` 会阻拦修改瞬间的引用冲突；在只做立即检查的练习里，两者的结局相同。

!!! example "例题 5.3｜删专业时外码置空"

    本例的专业表删掉专业 12。学生表的专业号可空，并声明 `ON DELETE SET NULL`。若原来专业 12 有两名学生、专业 13 有一名学生，列出删除结果。

    ??? success "解答"

        | 学号 | 旧专业号 | 新专业号 |
        | --- | --- | --- |
        | s1 | 12 | NULL |
        | s2 | 12 | NULL |
        | s3 | 13 | 13 |

        先定位引用 12 的两行，再改它们的专业号。三条学生行均保留。若外码列改为 `NOT NULL`，置空动作会被约束阻止。此例在 SQLite 通过 `PRAGMA foreign_keys=ON` 后复跑。

删除规则由引用关系声明。一张表同时引用学生和课程时，删学生可以级联，删课程仍可被限制。

!!! tip "考点（推断）"

    在纸上先标主表和子表。操作子表要查目标，操作主表要查有哪些引用并确定规则。最后检查级联、置空或默认值是否满足子表自身约束。

<p class="src">📄 课件 ch5 p.16–32</p>

## 5.3 用户定义的完整性

**用户定义完整性**（user-defined integrity）把应用语义写为数据库规则。属性约束只看一列，元组约束可比较同一行的多个属性。插入或更新时检查，失败就拒绝操作。

业务说“录入成绩时必填，且必须在范围内”，实际包含两个独立的问题。`NOT NULL` 先确定有没有值，`CHECK` 再判断已经提供的值合不合规。若只写范围约束，空值参与比较的结果是未知；SQLite 不把未知当成失败。对跨列检查也一样，先分别算每个比较的真、假或未知，再按布尔运算合并，别把缺少信息直接判成假。

| SQL 约束 | 本例的实例 |
| --- | --- |
| `NOT NULL`，非空约束（not-null constraint） | SC 的成绩必须登记时，不允许未填写的成绩 |
| `UNIQUE`，唯一约束（unique constraint） | DEPT 的 Dname 不得和另一已登记部门名重复 |
| 列级 `CHECK`，**检查约束**（check constraint） | `Ssex IN ('男','女')`；`Grade BETWEEN 0 AND 100` |
| 元组级 `CHECK` | 用 `CHECK(Ssex='女' OR Sname NOT LIKE 'Ms.%')` 联合检查性别与名字 |

!!! example "例题 5.4｜CHECK、NOT NULL 与空值"

    按题设的约束测试能否插入候选行。假设成绩列既 `NOT NULL` 又要求 0–100，性别只设 IN 检查，部门名已有“信息系”。

    ??? success "解答"

        | 试写入 | 判定 |
        | --- | --- |
        | 新部门名为信息系 | 违反 UNIQUE |
        | 成绩 0 或 100 | 两个边界均通过 |
        | 成绩 101 | 违反 CHECK |
        | 成绩 NULL | 违反 NOT NULL |
        | 女生 `Ms.李` | 因性别是女，总条件为真 |
        | 男生 `Ms.张` | 两个分项都为假，拒绝 |
        | 男生 `Mr.赵` | 名字通过检查 |
        | 性别 NULL、名字 `Ms.陈` | SQLite 按未知值通过该 CHECK。若业务只允许男、女且必须填写，再加 NOT NULL |

        在 `CHECK(Ssex='女' OR Sname NOT LIKE 'Ms.%')` 的 `OR` 两侧各写一个判断。女生 `Ms.李` 得“真、假”，整式为真。男生 `Ms.张` 得“假、假”，整式为假。若性别是 `NULL`，它等于“女”的结果为未知，和右侧的假合起来仍为未知，SQLite 的 `CHECK` 允许通过。

!!! warning "易错点"

    允许空值与值域检查是两件事。SQLite 中 CHECK 结果为假会失败，为未知可通过。若值必须明确，常要把 CHECK 和 NOT NULL 同时写上。

<p class="src">📄 课件 ch5 p.33–43</p>

## 5.4 完整性约束命名

`CONSTRAINT 名称` 把规则命名，便于查看报错或用 DDL 调整。可命名主码、外码、非空、唯一和检查规则。

当学校把学号从五位扩成六位，要更改的是编号范围，姓名必填、年龄和主码规则仍各有自己的用途。有名字就能定位旧范围并替换它。修改前还得先看已有行：旧编号满足旧范围却可能立刻违反新区间。演算时分清“写出新规则”与“把已有数据迁到新规则”两件事，再按给定数据库支持的方式提交变更。

!!! example "例题 5.5｜添加和修改命名约束"

    为学生表的初始规则写命名约束：学号必填且范围 90000–99999、姓名必填、年龄小于 30、性别只能是男或女，学号为主码。教师表另要引用部门表，并保证实发工资 Sal 加扣除 Deduct 至少为 3000。再写出学号改为 900000–999999、年龄改为小于 40 的变更。

    ??? success "解答"

        ```sql
        CREATE TABLE Student (
            Sno NUMERIC(6) NOT NULL CONSTRAINT C1 CHECK (Sno BETWEEN 90000 AND 99999),
            Sname CHAR(20) CONSTRAINT C2 NOT NULL,
            Sage NUMERIC(3) CONSTRAINT C3 CHECK (Sage < 30),
            Ssex CHAR(2) CONSTRAINT C4 CHECK (Ssex IN ('男', '女')),
            CONSTRAINT StudentKey PRIMARY KEY (Sno)
        );

        CREATE TABLE TEACHER (
            Eno NUMERIC(4) PRIMARY KEY,
            Ename CHAR(10), Job CHAR(8),
            Sal NUMERIC(7,2), Deduct NUMERIC(7,2), Deptno NUMERIC(2),
            CONSTRAINT EMPFKey FOREIGN KEY (Deptno) REFERENCES DEPT(Deptno),
            CONSTRAINT C1 CHECK (Sal + Deduct >= 3000)
        );
        ```

        教师的应发工资是实发工资 Sal 加扣除项 Deduct。Sal=2600、Deduct=400 通过，Deduct=399 则应发 2999，不通过。命名 `EMPFKey` 后，部门引用检查仍独立于工资检查。

        先删除旧约束，再增加新约束。下面的语法只做方言核对。

        ```sql
        ALTER TABLE Student DROP CONSTRAINT C1;
        ALTER TABLE Student ADD CONSTRAINT C1 CHECK (Sno BETWEEN 900000 AND 999999);
        ALTER TABLE Student DROP CONSTRAINT C3;
        ALTER TABLE Student ADD CONSTRAINT C3 CHECK (Sage < 40);
        ```

        若只去掉原性别规则，写 `ALTER TABLE Student DROP CONSTRAINT C4`。SQLite 不直接执行上述约束改写。可用带新约束的表核对同样的逻辑：`(900000,35)` 合格，`(900000,40)` 不合格。旧表里符合五位规则的学号须处理后才满足新区间。

<p class="src">📄 课件 ch5 p.44–48</p>

## 5.5 域与断言

域（domain）可给多张表共用一类取值限制。用 `CREATE DOMAIN` 定义 `valid_no`，`VALUE` 代表实际值：

```sql
CREATE DOMAIN valid_no AS INT
CONSTRAINT constraint_no CHECK (VALUE BETWEEN 100 AND 999);
CREATE TABLE TestDomain (emp_id valid_no, emp_name VARCHAR(10));
```

以上域语法仅核对。SQLite 中用相同谓词 `CHECK(emp_id BETWEEN 100 AND 999)`，边界 100、999 都通过，99、1000 失败。

**断言**（assertion）用 `CREATE ASSERTION 名称 CHECK(...)` 表达跨多表或聚集的数据库规则，删除使用 `DROP ASSERTION 名称`。相关状态一改就可能要检查。课程人数等限制可通过断言表达，检查的代价随参与的数据量和计算复杂度增加。

“某一门课最多收多少人”不能只看新选课行，因为原来占了几个名额要从同一组的其他行查出。先划定计数范围，再选分组项。如果限额每学期重置，就要让课号与学期一起确定组；只按课号会把不同学期累加。检查所有组时，也可以倒过来找违反上限的组：结果为空表示当前状态合格，一旦查出一组就能定位是哪一项超限。

!!! example "例题 5.6｜三种课程人数上限"

    比较三条选课上限：数据库课总人数最多 60，各课程总人数最多 60，每学期每门课人数最多 60。设 001 为数据库课，F2024 有 60 行，008 在两个不同学期有 40、30 行。

    ??? success "解答"

        本节的三种声明分别使用连接后计数、按课分组、按课与学期分组。声明式断言及 `ALL` 的下列组合仅语法核对：

        ```sql
        CREATE ASSERTION ASSE_SC_DB_NUM CHECK (
            60 >= (SELECT COUNT(*) FROM Course JOIN SC ON Course.Cno=SC.Cno
                   WHERE Course.Cname='数据库')
        );
        CREATE ASSERTION ASSE_SC_CNUM1 CHECK (
            60 >= ALL (SELECT COUNT(*) FROM SC GROUP BY Cno)
        );
        CREATE ASSERTION ASSE_SC_CNUM2 CHECK (
            60 >= ALL (SELECT COUNT(*) FROM SC GROUP BY Cno, TERM)
        );
        ```

        | 约束 | 先算的计数 | 是否违约 |
        | --- | --- | --- |
        | 001 数据库课总数 | 60 | 否 |
        | 每门课总数 | 001 为 60、008 为 70 | 008 违约 |
        | 每学期每门课 | 001/F2024 为 60，008 两组是 40、30 | 都通过 |

        第三条按学期统计，因此需要 `TERM` 列。本例以 `(Sno,Cno,TERM)` 为键，可在不同学期登记。若再给 001/F2024 插一条，两个有关 001 的 60 都变成 61，该课跨过三种限制。SQLite 用对应查询找反例，例如：

        ```sql
        SELECT Cno, TERM, COUNT(*) AS n
        FROM SC
        GROUP BY Cno, TERM
        HAVING COUNT(*) > 60;
        ```

        初始反例表为空，插入模拟记录后得到 `(001,F2024,61)`。这条查询用于复算断言条件。真正的执行保护要由数据库采用其支持的约束或触发器实现。

<p class="src">📄 课件 ch5 p.49–55</p>

## 5.6 触发器

**触发器**（trigger）是数据库内由指定事件自动激活的过程，常用于检查跨数据业务条件、记录修改历史和自动计算。存储过程（stored procedure）可以被显式调用和传参，触发器的输入来自触发事件和行上下文。本节还区分表上的 DML 触发器、替换动作的触发器，以及面向 DDL、登录等事件的系统触发器，具体支持看 DBMS。

| 要素 | 本节写法和含义 |
| --- | --- |
| 触发事件（event） | `INSERT`、`DELETE`、`UPDATE`。`UPDATE OF Grade` 监听更新语句列出 Grade |
| 触发时机（timing） | `BEFORE` 在原写入前，`AFTER` 在相应写入后，`INSTEAD OF` 代替原动作 |
| 触发粒度（granularity） | `FOR EACH ROW` 每个受影响的行运行。本节的 `FOR EACH STATEMENT` 每条语句一次，零行时也可执行 |
| 触发条件与动作（condition / action） | `WHEN` 成立才做动作，如拒绝、写记录或改基础表 |

| DML 事件 | `OLD` | `NEW` |
| --- | --- | --- |
| INSERT | 无 | 插入后的行 |
| UPDATE | 更新前的行 | 更新后的行 |
| DELETE | 删除前的行 | 无 |

 用 `REFERENCING OLD AS … NEW AS …` 或转换表名指示可读的行或受影响集合。SQLite 版使用固定的 `OLD.col`、`NEW.col`，只支持行级触发器。`FOR EACH STATEMENT`、`REFERENCING … AS …` 和下面的过程块仅按方言做语法核对。

### BEFORE 检查、AFTER 修正和记录

读触发器题时，在原语句旁画两条时间线，一条跟待写的新行，一条跟数据库里目前可查询的状态。`BEFORE INSERT` 能看见待写行的课号和学期，但按这两个值查选课表时，它还不在计数里。整条语句若插入多行，同一语句中已经处理的行有可能改变下一次触发读到的状态。判断失败结果时，还要分清撤销的是当前一行、整条语句还是所在事务。

!!! example "例题 5.7｜触发器检查学期限额"

    `TS(sno,cno,semester,grade)` 记录选课，`CL(cno,semester,limit)` 记录限额。设 1 号课在 F2026 上限为 2，已经有一条记录。判断再插两条的情况。

    ??? success "解答"

        ```sql
        CREATE TRIGGER CountCheck BEFORE INSERT ON TS
        FOR EACH ROW
        WHEN (
            SELECT COUNT(sno) FROM TS
            WHERE cno=NEW.cno AND semester=NEW.semester
        ) >= (
            SELECT "limit" FROM CL
            WHERE cno=NEW.cno AND semester=NEW.semester
        )
        BEGIN
            SELECT RAISE(ABORT, 'capacity reached');
        END;
        ```

        | 语句前人数 | 事件 | BEFORE 中读到的人数 | 结果 |
        | ---: | --- | --- | --- |
        | 1 | 单独插一条 | $1<2$ | 插入，变成 2 |
        | 2 | 再插一条 | $2\ge2$ | 拒绝，仍为 2 |
        | 1 | 一条 INSERT 同时插两条 | 第一行看到 1，第二行看到 2 | 第二行被挡住，SQLite 的 ABORT 撤销本条语句中已经写入的第一行，仍为 1 |

        将本节的新行别名 `N` 对应到这里的 `NEW`。左右两个子查询都先代入 `cno='1'` 和 `semester='F2026'`，左边得当前人数，右边得该课该学期的限额。第一条待插行还在 `BEFORE` 阶段，所以左边只数到 1。它写入后，下一次触发时就会被数到，达到 2 时命中 `>=` 并执行拒绝动作。

这里用的是 SQLite 的 `RAISE(ABORT,…)`，违反限额会撤销本条语句已经写入的行。若要求撤销整个事务，则需要选用相应的回滚动作。触发器还依赖每个课程、学期都能在 `CL` 找到限额。如果缺少那一行，比较结果可能为未知，课容量就没有得到保护。实际建表时应把这个依赖也写成约束。

!!! example "例题 5.8｜把教授工资补到最低值"

     要求教授工资低于 4000 时自动提高到 4000。试写出插入 `教授,3500`、插入 `讲师,3500`、把教授工资改为 3900 的结果。

    ??? success "解答"

        这里用 `BEFORE INSERT OR UPDATE`，给新行 `NewTuple.Sal:=4000`。该过程式语法仅核对。SQLite 不能直接给 `NEW` 赋值，此处用两个 AFTER 触发器写回同一行。练习表 `Teacher(Eno,Job,Sal)` 的主码是 `Eno`。

        ```sql
        CREATE TRIGGER Teacher_Sal_Insert AFTER INSERT ON Teacher
        WHEN NEW.Job='教授' AND NEW.Sal<4000
        BEGIN
            UPDATE Teacher SET Sal=4000 WHERE Eno=NEW.Eno;
        END;

        CREATE TRIGGER Teacher_Sal_Update AFTER UPDATE OF Job,Sal ON Teacher
        WHEN NEW.Job='教授' AND NEW.Sal<4000
        BEGIN
            UPDATE Teacher SET Sal=4000 WHERE Eno=NEW.Eno;
        END;
        ```

        | 步骤 | 输入 | 说明 | 最终工资 |
        | --- | --- | --- | ---: |
        | 1 | 插入教授，3500 | 触发条件为真 | 4000 |
        | 2 | 插入讲师，3500 | 职位不触发 | 3500 |
        | 3 | 更新教授，3900 | 触发后写回 4000 | 4000 |

        写回 4000 后条件为假，递归触发也会停止。这个实现满足工资至少为 4000 的规则。若还在表上设置了先拒绝低薪的 CHECK，写入可能在 AFTER 之前被拒绝，需要另选实现。

调整教授工资是触发器改变新数据的例子；禁止成绩下降和记录涨幅同样要读到旧值，因此需要区分旧行与新行。

!!! example "例题 5.9｜阻止降分与记录涨幅"

    写两个触发器，一个恢复被降低的成绩，另一个记录涨幅至少 10% 的修改。两段代码放在独立练习库，避免两个触发器对同一语句相互影响。`SC` 的键是 `(Sno,Cno)`，日志表 `SC_U(Sno,Cno,OldGrade,NewGrade)` 存前后值。

    ??? success "解答"

        ```sql
        CREATE TRIGGER Trig_grade AFTER UPDATE OF Grade ON SC
        FOR EACH ROW WHEN OLD.Grade > NEW.Grade
        BEGIN
            UPDATE SC SET Grade=OLD.Grade
            WHERE Sno=NEW.Sno AND Cno=NEW.Cno;
        END;
        ```

        `UPDATE` 把 80 写为 75 后，触发器将它恢复为 80。题中只改成绩，定位用当前键。若业务要求直接拒绝而非写回，可在写入前做检查。

        ```sql
        CREATE TRIGGER SC_T AFTER UPDATE OF Grade ON SC
        FOR EACH ROW WHEN 10 * NEW.Grade >= 11 * OLD.Grade
        BEGIN
            INSERT INTO SC_U(Sno,Cno,OldGrade,NewGrade)
            VALUES (OLD.Sno,OLD.Cno,OLD.Grade,NEW.Grade);
        END;
        ```

        小例用整数分数，把谓词 `NEW.Grade>=1.1*OLD.Grade` 写成整数乘法避免边界小数误差。

        | 旧分数 | 新分数 | 是否写日志 |
        | ---: | ---: | --- |
        | 80 | 87 | 否，870 小于 880 |
        | 80 | 88 | 是，等于阈值 |
        | 80 | 95 | 是，超过阈值 |

        按本节的约定公式，原成绩和新成绩都是 0 时比较仍成立。若业务把“涨幅”理解为相对百分比，应先明确旧值为 0 时如何处理。若只额外要求分数实际增加，可以再加 `NEW.Grade>OLD.Grade`。

### INSTEAD OF 让视图动作有明确含义

同一条视图记录可能由几张基表拼成。对“谁在哪个部门”发出删除请求，至少有三种可能的业务解释：删除员工、撤销其归属，或者删除整个部门。先确定业务只想撤销归属，再由触发器改写员工表的外码，这样连接查询就不再产生该员工的部门行。删除的对象是归属信息，员工和部门的其他数据都仍可查询。

!!! example "例题 5.10｜通过视图取消部门归属"

    本例的 `WorksIn(eno,dname)` 连接雇员 EMP、部门 DEPT。若要从视图“删掉”雇员 11111111 的部门归属，业务要求保留员工和部门，只取消该员工的部门号。写 SQLite 版。

    ??? success "解答"

        ```sql
        CREATE VIEW WorksIn(eno,dname) AS
        SELECT e.eno,d.dname FROM EMP AS e JOIN DEPT AS d ON e.dno=d.dno;

        CREATE TRIGGER WorksInTrigi INSTEAD OF DELETE ON WorksIn
        FOR EACH ROW
        BEGIN
            UPDATE EMP SET dno=NULL WHERE eno=OLD.eno;
        END;

        DELETE FROM WorksIn WHERE eno='11111111';
        ```

        | 步骤 | EMP | DEPT | WorksIn |
        | --- | --- | --- | --- |
        | 1. 原状态 | 11111111 的 dno 为 10 | 10 为信息部 | 有 (11111111,信息部) |
        | 2. 执行替换动作 | 保留 11111111，dno 变 NULL | 部门 10 保留 | 该行因内连接无对应部门而消失 |

        先在删除部门、删除员工或清空部门号之间选择符合业务约束的动作。触发器将选定语义明确写入代码。这里需允许 `EMP.dno` 为空。

### 顺序、级联和维护代价

本例的顺序是前触发器、原 DML、后触发器。写入时按 DBMS 的约束检查时点处理。触发器内执行的 DML 还可能激活其他触发器。同一时机的多个触发器先后顺序有系统差异，设计时不要把业务结果依赖于未约定的顺序。若触发器需要再次修改同一属性，要确认递归能停止。

删除触发器需相应权限。课件的方言写法为 `DROP TRIGGER Insert_Sal ON Teacher`，在 SQLite 只写 `DROP TRIGGER Insert_Sal`，带 `ON` 的形式仅语法核对。约束和触发器自动集中控制错误数据，也增加每次写入的检查、查询或级联工作。优先用已能直接表达含义的主码、外码和 CHECK，需要事件前后信息或复杂动作时再用触发器。

!!! tip "考点（推断）"

    一行一行写 DML 改了谁、哪个时机触发、OLD/NEW 分别有哪些值和动作会不会再触发。回答最终状态时同时列出主表、子表、视图或日志表中受影响的行。

<p class="src">📄 课件 ch5 p.56–73</p>

## 本章小结

- 完整性依应用定义、状态变更时检查、按规则恢复或拒绝。
- 主码检查非空和整组唯一。子表新外码要有目标；主表删改要查引用并执行声明的动作。
- `NOT NULL`、`UNIQUE` 和 `CHECK` 可命名。跨表或聚集约束可用断言表述，支持情况看方言。
- 触发器由事件激活。按 `BEFORE → DML → AFTER` 追踪，`INSTEAD OF` 可定义视图动作，先读 OLD/NEW 可用性再算结果。

## 自测题

??? question "Q1. 完整性与安全性各检查什么"

    用户有权录入成绩，却输入 120。另外一名用户没有查看成绩的权限。两种检查分别属于什么问题？“修改后的成绩不能比之前低”属于哪类约束？

    ??? success "答案"

        120 超出成绩范围，是完整性问题。查看权限属于安全性。成绩不下降要比较更新前后的状态，是动态约束。

??? question "Q2. 修改复合主码是否重复"

    `SC(Sno,Cno,Grade)` 以 `(Sno,Cno)` 为主码，已有 `(230001,1,90)` 和 `(230001,2,80)`。把后一条的 Cno 改成 1 会怎样？如果只把第一条的成绩改为 95 呢？

    ??? success "答案"

        改课号后两条行的 `(Sno,Cno)` 相同，更新被拒绝。改成绩没有改变键，若成绩等其他约束也满足，可以成功。

??? question "Q3. 用 B+ 树定位候选键"

    B+ 树根结点的分隔键为 51，左子结点的两个分隔键为 12、30，其最右叶包含 30、41。键等于分隔键时走右侧分支。插入唯一键 35 前依次查哪些结点？会因为重复而拒绝吗？

    ??? success "答案"

        35 小于根 51，查左子结点 `[12,30]`。35 至少为 30，查其右叶 `[30,41]`。该叶没有 35，已经存在的主码不会引起拒绝。

??? question "Q4. 级联也要检查主码"

    Student 的主码 Sno 已有 230001 和 230002。SC 里有四条记录引用 230001，外码声明了 `ON UPDATE CASCADE`。把 Student 中的 230001 改成 230002，这四条 SC 记录会跟着更新吗？

    ??? success "答案"

        主表的两个 Sno 将重复，原更新被拒绝。Student 中两个旧键保留，四条 SC 仍是 230001。

??? question "Q5. 子表外码写入与父表规则"

    SC 通过非空的外码 Cno 引用 Course，设置 `ON DELETE NO ACTION ON UPDATE CASCADE`，另通过非空的 Sno 引用 Student。SC 已有 Cno=1 的记录。分别考虑删除 Course 的课程 1、把课程 1 改为尚未使用的 5，以及向 SC 写入不存在的学生。假设其他约束均满足，说明每次修改的影响。

    ??? success "答案"

        删除课程按 `ON DELETE NO ACTION` 拒绝。改课程号按 `ON UPDATE CASCADE` 传播到 SC，且新主码须唯一。直接写入不存在的 Sno 会因违反外码被拒绝。

??? question "Q6. 置默认值还要满足外码"

    学生专业号默认 13，外码使用 `ON DELETE SET DEFAULT`。删专业 12 后，原专业 12 的学生会怎样？如果专业 13 不在专业表呢？

    ??? success "答案"

        专业 13 存在时，专业号改成 13。若没有专业 13，该默认值无法匹配外码目标，删除失败，原有引用保持。

??? question "Q7. CHECK 和 NOT NULL 差别"

    给 Grade 只加 `CHECK(Grade BETWEEN 0 AND 100)`。在 SQLite 中插入 `NULL`、100、101 各如何？如何要求登记时必须有成绩？

    ??? success "答案"

        `NULL` 产生未知而通过，100 在范围内而通过，101 使命题为假而失败。再加 `NOT NULL` 可要求填写成绩。

??? question "Q8. 用新的命名规则重新判定"

    学号的约束 C1 要求 900000–999999，年龄的约束 C3 要求严格小于 40。`(Sno=899999,Sage=20)`、`(900000,39)`、`(999999,40)` 分别合格吗？

    ??? success "答案"

        第一组违反新约束 C1，第二组合格，第三组违反年龄 C3。学号两端都包含，年龄要求严格小于 40。

??? question "Q9. 断言应按哪些属性分组"

    同一课在两个学期各有 55、15 条选课记录。总课上限和各学期上限均为 60。分别写分组项和结论。

    ??? success "答案"

        按 `Cno` 分组，总数 70，违反总数上限。按 `Cno,TERM` 分组分别得 55、15，两组均满足每学期上限。

??? question "Q10. 触发次数和 OLD、NEW"

    更新语句匹配 5 行，本节的行级和语句级触发器分别会激活几次？若匹配 0 行呢？INSERT 的行触发器可以读取 OLD 吗？

    ??? success "答案"

        匹配 5 行时分别为 5 次和 1 次。匹配 0 行时分别为 0 次和 1 次。INSERT 新产生行，提供 NEW，没有该行的 OLD。

??? question "Q11. 限额按课程和学期共同确定"

    触发器按 `(课程号,学期)` 分组检查选课上限。1 号课 F2026 的名额已满，F2027 上限为 1 且无人选课。现在有人申请 F2027 的 1 号课，会被拦下吗？

    ??? success "答案"

        不会。两边的子查询都用 `(cno,semester)` 定位记录。F2027 已选 0 小于限额 1，可以写入，变为 1。

??? question "Q12. 计算审计触发器的临界值"

    审计触发器只在成绩比原来提高至少 10% 时记日志。三条旧成绩都为 90，分别改成 98、99、100。哪些修改会入日志？

    ??? success "答案"

        代入触发谓词，阈值是 $90\times1.1=99$。98 不记录，99、100 各记录一行，并保存该行 OLD、NEW 成绩。

??? question "Q13. 删除视图行后检查哪些基表"

    EMP 中两名员工 11111111 和 22222222 都属于 DEPT 中的部门 10。视图 WorksIn 按部门号内连接这两张表。视图的删除触发器只把对应员工的部门号置为 NULL。删除视图中员工 11111111 这一行后，视图和两个基表分别保留什么？

    ??? success "答案"

        员工 11111111 的部门号置空，但仍存在于 EMP。员工 22222222 仍属部门 10，两个员工都保留。DEPT 中部门 10 保留，WorksIn 中只剩 22222222 的归属记录。
