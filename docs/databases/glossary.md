# 数据库系统术语表

按章节查中文术语，也可用网页查找英文或缩写。主码、外码、范式等在多章重复出现，统一列在首次系统讲解的章节。

| 易混词 | 按语境辨认 |
| --- | --- |
| 基数 | [E-R 图中](ch01-introduction.md#er-cardinality)问一名学生最多可选几门课，反过来一门课最多可有几名学生。[集合中](ch02-relational-model.md#relation-size)数元素，域数允许值，笛卡尔积数所有组合，关系数现有的行 |
| 联系、关系 | “学生选课”是业务联系。学生表、课程表和选课表在关系模型中各是一个关系 |
| 主码、主属性 | 主码是挑出来标识一行的候选码。学号、证件号各自唯一且非空，即使只选学号做主码，证件号仍是主属性 |
| 聚集、聚簇 | SQL 聚集用多行算一个结果，扩展 E-R 的聚集表达组成，物理聚簇将相关记录集中存放 |
| 模式 | 数据库模式描述结构，关系模式描述一张关系，SQL 的 `SCHEMA` 也指命名空间 |
| 视图 | 外模式是用户层数据描述，SQL 视图由查询定义，物化视图保存查询结果 |
| 级联 | 权限回收沿授权依赖传播，参照完整性沿主子表引用传播 |
| 日志 | 审计日志记录谁做了什么，恢复日志用于撤销或重做事务 |
| 冲突图、等待图 | 冲突优先图判断调度，等待图诊断当前锁等待 |

## 1 绪论

[第1章 绪论](ch01-introduction.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 数据、数据语义 | Data, Data Semantics | 记录的符号与它在真实业务中的解释。 |
| 数据类型 | Data Type | 决定值的表示、可取范围和可用操作。 |
| 数据库 | Database，DB | 有组织、持久保存、可共享的数据集合。 |
| 数据库管理系统 | Database Management System，DBMS | 定义、组织和操纵数据库，并协调其安全、事务和维护。 |
| 数据库系统 | Database System，DBS | 数据库、DBMS、应用、人员及运行环境。 |
| 数据库管理员 | Database Administrator，DBA | 管理数据库结构、权限、性能、维护及恢复。 |
| 数据库设计者／应用开发人员／最终用户 | Database Designer / Application Developer / End User | 分别设计结构、构建应用、使用数据。 |
| 操作系统 | Operating System，OS | 为 DBMS 提供文件、内存、设备等基础能力。 |
| 数据管理／数据处理 | Data Management / Data Processing | 管理组织已有数据，处理从已有数据取得结果。 |
| 数据共享／数据冗余／数据矛盾 | Data Sharing / Data Redundancy / Data Inconsistency | 多处可用同一事实，或同一事实被重复保存、各副本出现冲突。 |
| 概念模型／信息模型 | Conceptual Model / Information Model | 表示用户视角的实体及联系，独立于具体 DBMS。 |
| 模型 | Model | 为一个目的保留对象的相关特征。例如排课时要知道人数和时间，可以略去学生籍贯。 |
| 逻辑模型／物理模型 | Logical Model / Physical Model | 前者说明数据如何被模型表示，后者规定存储和访问方式。 |
| 实体／实体型／实体集 | Entity / Entity Type / Entity Set | 个别对象、共同描述、同类对象集合。 |
| 属性、域、码 | Attribute, Domain, Key | 对象的特征、该特征允许的取值集合、能唯一识别对象且不含多余项的一组属性。 |
| 记录／字段 | Record / Field | 实体的一份数据记录及其组成项。 |
| 实体联系模型 | Entity–Relationship Model，E-R | 用实体、联系和属性描述业务信息。 |
| 联系／实体联系图 | Relationship / Entity–Relationship Diagram | 一条联系说明对象之间发生了什么。E-R 图用矩形画实体型、菱形画联系、椭圆画属性。 |
| 二元／三元联系 | Binary / Ternary Relationship | 一次事实涉及两个或三个角色。三元供货同时指明供应商、零件和项目。 |
| 自身联系／自联系 | Recursive Relationship | 同一实体型扮演不同角色，例如领导与被领导者都是职工。 |
| 联系的基数 | Relationship Cardinality | [固定一端的一个对象，问另一端至多几个](ch01-introduction.md#er-cardinality)。班级对学生是 `1:n`，班级端标 `1`，学生端标 `n`。 |
| 一对一／一对多／多对多 | One-to-one / One-to-many / Many-to-many | `1:1` 两个方向都至多一个。`1:n` 反过来读是多对一。`m:n` 两个方向都允许多个。[改选课规定看区别](ch01-introduction.md#enrollment-rules)。 |
| 数据结构／操作／完整性约束 | Data Structure / Data Operation / Integrity Constraint | 数据模型的三要素，分别描述组成、允许的动作和必须满足的规则。 |
| 层次／网状／关系模型 | Hierarchical / Network / Relational Model | 分别以树、图、关系表达数据和联系。 |
| 邻接法／链接法 | Adjacency Method / Link Method | 层次模型用物理邻接或指针表达父子次序。 |
| 指针／过程式操纵 | Pointer / Procedural Manipulation | 指针记录到哪里找另一条记录。过程式操纵要求说明沿哪条路径、按哪些步骤访问。 |
| 系结构／系主／成员 | DBTG Set Structure / Owner / Member | 网状模型以系主和其成员组成二级树，可用多个系表达多对多。 |
| 模式／实例 | Schema / Instance | 结构规则与某个时刻的具体数据。 |
| 映像 | Mapping | 两种表示之间的对应或转换规则。例如用学号把选课数据和姓名拼成一张成绩单。 |
| 外模式／模式／内模式 | External / Conceptual / Internal Schema | 局部用户视图、全局逻辑描述、存储描述。 |
| 外模式/模式映像 | External–Conceptual Mapping | 从全局逻辑模型形成用户视图，支持逻辑独立性。 |
| 模式/内模式映像 | Conceptual–Internal Mapping | 把逻辑记录映射到物理记录，支持物理独立性。 |
| 逻辑／物理数据独立性 | Logical / Physical Data Independence | 分别让逻辑结构改变时维持外模式，或物理结构改变时维持逻辑模式。 |
| 堆存储／排序存储 | Heap / Sorted Storage | 记录可无键序追加，或按键序定位存放。 |
| 单用户／主从式 | Single-user / Host–Terminal Architecture | 一人独占一套系统，或多个终端依赖同一主机。 |
| 两层客户/服务器／三层 B/S | Two-tier Client/Server / Browser/Server | 客户端直连数据库，或经 Web 业务层访问数据库。 |
| 分布式数据库系统 | Distributed Database System，DDBS | 多场地保有数据与处理能力，并协作提供全局应用。 |
| 分布性／逻辑整体性／自治性／协作性 | Distribution / Logical Integration / Autonomy / Cooperation | 从存储位置、全局视图、局部处理及跨点访问看分布式系统。 |
| 并行数据库／大规模并行处理 | Parallel Database / Massively Parallel Processing，MPP | 用多个计算资源协同处理数据库工作。 |
| 解析／查询编译／优化／执行 | Parsing / Query Compilation / Optimization / Execution | 把请求转成内部查询树，选择计划并执行。 |
| 系统缓冲区 | System Buffer | 内存中暂存外存页或记录供 DBMS 使用。 |
| 面向对象／对象关系／谓词模型 | Object-oriented / Object–Relational / Predicate Model | 以对象层次、扩展的关系对象、逻辑谓词组织数据。 |
| XML／NoSQL | Extensible Markup Language / Not Only SQL | XML 可用树表示数据，NoSQL 包括键值、文档、列式和图等模型。 |
| 时序／时空／流数据 | Time-series / Spatiotemporal / Streaming Data | 强调时间序列、位置与时间、持续到达的数据。 |
| 持久化内存 | Persistent Memory | 兼顾直接访问与断电保持的存储方向。 |
| 联机事务处理／联机分析处理／混合事务与分析处理 | OLTP / OLAP / HTAP | 分别侧重日常读写、汇总分析、二者兼顾。 |
| 管理信息系统／办公自动化／地理信息系统 | MIS / OA / GIS | 典型的数据管理应用。 |
| 计算机辅助设计与制造／计算机集成制造系统 | CAD/CAM / CIMS | 工程制造中的数据管理应用。 |
| 客户关系管理／企业资源计划 | Customer Relationship Management，CRM / Enterprise Resource Planning，ERP | 管理信息系统的常见业务类型。 |

## 2 关系模型

[第2章 关系模型](ch02-relational-model.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 笛卡尔积／分量 | Cartesian Product / Component | 各域有序取值的全组合，每个位置上的值是分量。 |
| 关系／关系模式／关系实例 | Relation / Relation Schema / Relation Instance | 同一结构的一组元组，及其列、域、约束说明和某时刻值。 |
| 元组／度／基数 | Tuple / Degree / Cardinality | 元组是表里的一行。关系的度看列数，基数看行数。加一列成绩，度增加。再登记一次选课，基数增加。 |
| 原子值 | Atomic Value | 在当前模型中将该分量作为不可分的值。 |
| 基本关系／查询表／视图 | Base Relation / Query Result / View | 持久基表、一次查询生成的表、用查询定义的虚表。 |
| 超码／候选码 | Superkey / Candidate Key | 超码能唯一标识一行。如果从中去掉任一列都会失去保证，它也是候选码。 |
| 主码（主键）／全码 | Primary Key / All-attribute Key | 从候选码选定主码；全码以全体属性成码且无更小候选。 |
| 主属性／非主属性 | Prime / Nonprime Attribute | 是否属于至少一个候选码。 |
| 外码（外键） | Foreign Key | 引用另一关系或本关系可被引用的键。 |
| 复合外码 | Composite Foreign Key | 几列一起引用一个目标。例如[把课号和学期一起查](ch05-integrity.md#offering-key)，才能确定某学期实际开了这门课。 |
| 参照关系／被参照关系 | Referencing / Referenced Relation | 选课表的学号引用学生表，选课表是参照关系，学生表是被参照关系。 |
| 实体／参照／用户定义完整性 | Entity / Referential / User-defined Integrity | 主码识别约束、外码引用约束、应用约束。 |
| 关系代数／关系演算 | Relational Algebra / Relational Calculus | 前者说明如何组合运算，后者说明满足什么逻辑条件。 |
| 元组／域关系演算 | Tuple / Domain Relational Calculus | 变量分别表示元组和分量。 |
| 并／差／交 | Union / Difference / Intersection | 同一关系类型上分别合并、相减、取共同元组。 |
| 选择／投影 | Selection / Projection | 选择按条件挑行，投影按属性挑列并按关系语义去重。 |
| 一般／等值／自然连接 | Theta / Equi / Natural Join | 一般按指定条件；等值条件比较相等；自然连接匹配同名属性并合并重复列。 |
| 内连接／自身连接 | Inner Join / Self Join | 内连接只保留配对成功的行。自身连接把同一张表当作两个输入，两者可以同时成立。 |
| 外连接／悬浮元组 | Outer Join / Dangling Tuple | 保留指定边失配的行，缺少的另一边属性补空值。 |
| 象集／关系除 | Image Set / Division | 固定某值的关联集合；除找出其象集包含除数所有元组的对象。 |
| 赋值／重命名 | Assignment / Rename | 给中间结果命名、修改关系或属性名。 |
| 广义投影／聚集 | Generalized Projection / Aggregation | 允许投影表达式，或对一组元组计算汇总值。 |
| 并相容 | Union Compatibility | 两边列数相同且对应域可比较，满足集合运算要求。 |
| 查询树／执行计划 | Query Tree / Execution Plan | 表示运算结构的树，与具体物理执行步骤。 |
| 全表扫描／索引扫描 | Full Table Scan / Index Scan | 顺序读表，或由索引定位记录。 |
| 散列／桶 | Hashing / Bucket | 用相同规则把键分组，组称为桶。同桶的值还要比较完整的键。 |
| 嵌套循环／排序合并／索引／散列连接 | Nested-loop / Sort-merge / Index / Hash Join | 按逐行比较、同值排序、查索引或散列桶实现连接。 |
| 代数优化／物理优化 | Algebraic / Physical Optimization | 改写逻辑运算，或选择存取和算子实现。 |

## 3 关系数据库标准语言 SQL

[第3章 SQL 定义与查询](ch03-sql.md) · [第3章 SQL 更新、视图与嵌入式 SQL](ch03b-sql-updates-views.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 结构化查询语言 | Structured Query Language，SQL | 综合定义、查询、更新与控制的集合式语言，通常只描述需要的结果。 |
| 面向集合／非过程化 | Set-oriented / Nonprocedural | 一条语句可以处理一批行。用户说明要什么结果，访问步骤由系统决定。 |
| 查询块／别名 | Query Block / Alias | 一层 `SELECT` 及其子句组成一个查询块。别名是表或结果列在这次查询里使用的名字。 |
| 数据定义／操纵／控制语言 | DDL / DML / DCL | 分别定义结构、读取或改变数据、管理权限。 |
| 命名空间模式／基本表 | Schema Namespace / Base Table | 模式组织数据库对象，基本表保存实际记录。 |
| 查询条件 | Predicate | `WHERE` 或 `ON` 等位置用来判断哪些行符合要求的表达式。 |
| 索引／存取路径 | Index / Access Path | 按键辅助定位数据；访问路径指执行计划如何找到目标记录。 |
| 唯一索引／聚簇索引 | Unique / Clustered Index | 前者约束索引键重复，后者用于相关记录的聚簇组织。 |
| 空值／三值逻辑 | NULL / Three-valued Logic | 缺失或未知的标记，比较可产生 TRUE、FALSE、UNKNOWN。 |
| 去重／默认值 | Distinct / Default | `DISTINCT` 去结果重复；插入省略字段时可用其定义的默认值。 |
| 模式匹配 | Pattern Matching | `LIKE` 用通配符匹配字符串，例如 `%` 代表任意长度。 |
| 通配符／转义符 | Wildcard / Escape Character | `LIKE` 中 `_` 代表一个字符，`%` 代表零个或多个字符。要查这些符号本身，可用 `ESCAPE` 指定转义符。 |
| 聚集函数／分组 | Aggregate Function / Grouping | 组内计数、求和、平均等；`GROUP BY` 分组，`HAVING` 筛组。 |
| 子查询／外层查询 | Subquery / Outer Query | 嵌在另一查询中的查询与其所在的外层查询。 |
| 相关／不相关子查询 | Correlated / Uncorrelated Subquery | 是否引用外层的值。 |
| 标量子查询 | Scalar Subquery | 用在单值位置，要求至多返回一行一列。 |
| 存在量词／全称量词 | Existential / Universal Quantifier | `EXISTS` 关心是否有行；全称条件可转写成不存在反例。 |
| 派生表／公用表表达式 | Derived Table / Common Table Expression，CTE | `FROM` 中的子查询结果或用 `WITH` 命名的中间关系。 |
| 递归查询 | Recursive Query | 从初始结果迭代递归成员，直至满足结束条件。 |
| 数据更新 | Data Modification | 包括插入（Insert）、修改（Update）和删除（Delete）。`UPDATE` 专指修改已有的行。 |
| 行列子集视图／分组视图 | Row-column Subset / Grouped View | 前者选取基表部分记录与列，后者用聚集产生分组结果。 |
| 虚拟列、派生列 | Virtual Column / Derived Column | 由表达式而来，不按原样从某一个基表列读取。 |
| 视图消解／检查选项 | View Resolution / CHECK OPTION | 把视图引用展开到基表，或限制更新后仍满足视图条件。 |
| 嵌入式 SQL／动态 SQL | Embedded / Dynamic SQL | 写在宿主语言程序中，或在运行时决定语句。 |
| 宿主语言／主变量 | Host Language / Host Variable | 运行嵌入式 SQL 的程序语言，与 DBMS 传递数据的变量。 |
| 游标／SQL 通信区 | Cursor / SQL Communications Area，SQLCA | 逐行读取查询结果的控制对象，及查询状态通信结构。 |
| 预处理／预编译／执行 | Preprocessing / Prepare / Execute | 预处理嵌入式语句，动态查询可先准备，再用参数执行。 |

## 4 数据库安全性

[第4章 数据库安全性](ch04-security.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 数据保护／计算机系统安全 | Data Protection / Computer System Security | 保护硬件、软件与数据，数据库中包括安全、完整性、并发和恢复。 |
| 数据库安全性 | Database Security | 防止未经授权的访问、更改、披露和破坏。 |
| 可信计算机系统评价准则／可信数据库解释 | TCSEC / TDI | 课程历史评价框架，从策略、责任、保证、文档判断保护等级。 |
| 最小保护／自主安全保护／受控存取保护 | Minimal / Discretionary / Controlled Access Protection | TCSEC 的 D、C1、C2。 |
| 标记安全保护／结构化保护／安全域／验证设计 | Labeled / Structural Protection / Security Domains / Verified Design | TCSEC 的 B1、B2、B3、A1。 |
| 欧洲评价准则／加拿大评价准则／美国联邦准则 | ITSEC / CTCPEC / FC | 数据库安全课件列举的历史评价框架。 |
| 安全通用准则／评估保证级 | Common Criteria，CC / Evaluation Assurance Level，EAL | 区分功能与保证要求，EAL 表示评估保证程度。 |
| 保护轮廓／安全目标 | Protection Profile，PP / Security Target，ST | 一类产品的安全需求，与具体评价目标的安全要求。 |
| 安全功能／保证要求 | Security Functional / Assurance Requirements | 前者要求安全措施，后者要求证明其有效的过程与证据。 |
| 用户标识／身份鉴别 | Identification / Authentication | 声明帐号身份与验证该声明。 |
| 存取控制／授权 | Access Control / Authorization | 判断主体能对某个对象做何种操作。 |
| 自主存取控制 | Discretionary Access Control，DAC | 按对象和操作授予、转授或回收权限。 |
| 强制存取控制 | Mandatory Access Control，MAC | 按主体许可证、客体密级和规定的读写条件控制信息流。 |
| 主体／客体／敏感度标记 | Subject / Object / Sensitivity Label | 发起动作的一方、被访问对象、用来检查允许范围的分级。 |
| 许可证级别／密级 | Clearance / Classification | 主体与客体各自的安全标签。 |
| 权限／公共用户 | Privilege / PUBLIC | 对指定对象操作的权利；`PUBLIC` 指公共授权范围。 |
| 对象转授／角色再授 | WITH GRANT OPTION / WITH ADMIN OPTION | 分别允许传播对象权限和转授角色资格。 |
| 授权级联回收／限制回收 | CASCADE / RESTRICT | 撤销依赖授权或在存在依赖时拒绝本次收回，保留有效独立来源。 |
| 角色／角色层级 | Role / Role Hierarchy | 为多个用户组织权限，角色之间也可继承。 |
| 授权粒度 | Authorization Granularity | 按数据库、表、列或行区分访问范围。 |
| 审计／审计日志 | Auditing / Audit Log | 记录选定事件的主体、时间、动作、对象和结果。 |
| 用户级／系统级审计 | User-level / System-level Audit | 分别审计自建对象的使用和系统级事件。 |
| 加密／明文／密文 | Encryption / Plaintext / Ciphertext | 用密钥变换可读信息，保护传输与存储。 |
| 密钥 | Key | 控制加密或解密变换的参数。这里与关系表中标识元组的码用同一个英文词。 |
| 替换／置换 | Substitution / Transposition | 分别改变符号值和符号位置。 |
| 存储加密／传输加密 | Encryption at Rest / Encryption in Transit | 分别保护持久副本与通信数据。 |
| 统计数据库／聚集结果 | Statistical Database / Aggregate Result | 提供组级汇总，仍要检查组规模、重叠和发布历史。 |
| 合谋 | Collusion | 多个帐号共同利用发布结果，使逐帐号的控制不足。 |

## 5 数据库完整性

[第5章 数据库完整性](ch05-integrity.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 完整性约束 | Integrity Constraint | 定义规则、检查时机及违约后的处理，保护数据正确性。 |
| 静态／动态约束 | Static / Dynamic Constraint | 前者限制数据状态，后者限制从旧状态到新状态的变化。 |
| 列级／表级约束 | Column-level / Table-level Constraint | 前者附在单列定义，复合主码或跨列谓词用表级定义。 |
| 参照表／被参照表 | Referencing / Referenced Table | 子表持有外码，主表持有被引用键。 |
| 参照动作 | Referential Action | 对主表删除、键修改指定子表如何响应，例如 `ON DELETE`、`ON UPDATE`。 |
| 拒绝／级联／置空 | RESTRICT / CASCADE / SET NULL | 主表变化违反引用时阻止、传播变化或把允许为空的引用设空。 |
| 非空／唯一／校验 | NOT NULL / UNIQUE / CHECK | 分别要求有值、限制重复、检查表达式。 |
| 命名约束 | Named Constraint | `CONSTRAINT` 后给约束名称，便于明确修改或删除。 |
| 域约束 | Domain Constraint | 在值域层声明范围，可供多个列使用。 |
| 断言 | Assertion | 系统范围内须维持的声明式谓词，可涉及多表或分组。 |
| 触发器 | Trigger | 指定数据库事件自动触发动作，这里用于维护、计算与审计。 |
| 事件—条件—动作 | Event–Condition–Action，ECA | 描述触发原因、是否执行的判断与实际操作。 |
| 前／后／替代触发 | BEFORE / AFTER / INSTEAD OF | 在动作之前、之后或代替它执行。 |
| 行级／语句级触发 | Row-level / Statement-level Trigger | 按受影响的每行执行，或按修改语句触发一次。 |
| 旧行／新行 | OLD / NEW | 触发器引用修改前后值，`INSERT` 有新行，`DELETE` 有旧行，`UPDATE` 两种皆有。 |
| 存储过程 | Stored Procedure | 按调用执行的过程，与按事件自动启动的触发机制区分。 |
| B+ 树索引 | B+ Tree Index | 逐层定位键，在叶子检查记录、范围或键是否存在。 |
| 分隔键 | Separator Key | 内部结点中划分查找范围的键，用来确定下一步走哪条分支。 |

## 6 关系数据理论

[第6章 关系数据理论](ch06-relational-design-theory.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 更新／插入／删除异常 | Update / Insertion / Deletion Anomaly | 重复事实修改不一致、无法单独加入事实、删除一事实误丢另一事实。 |
| 函数依赖／决定因素 | Functional Dependency，FD / Determinant | `X→Y` 意味着 X 值相同则 Y 相同，X 是决定因素。 |
| 平凡依赖 | Trivial Dependency | `X→Y` 中 Y 是 X 的子集。 |
| 完全／部分函数依赖 | Full / Partial Functional Dependency | Y 是否必须由整个 X 决定；能删去 X 的部分仍决定 Y 时是部分依赖。 |
| 传递函数依赖 | Transitive Functional Dependency | 经中间属性集间接决定其它属性，判范式时按所给非平凡与码条件使用。 |
| 多值依赖 | Multivalued Dependency，MVD | 给定 X 时两组属性值可独立组合，课程联系更高范式。 |
| 规范化／范式 | Normalization / Normal Form | 按依赖改进模式，降低冗余和更新异常。 |
| 第一范式／第二范式 | 1NF / 2NF | 首先分量原子，再要求非主属性完全依赖各候选码。 |
| 第三范式 | Third Normal Form，3NF | 每条非平凡 FD 的左部是超码，或右部单属性是主属性。 |
| BC 范式 | Boyce–Codd Normal Form，BCNF | 每条非平凡 FD 的决定因素必须为超码。 |
| 逻辑蕴涵 | Logical Implication | 在所有满足原依赖的实例中都必然成立的依赖结论。 |
| Armstrong 公理 | Armstrong's Axioms | 用自反、增广、传递推出 FD。 |
| 合并／分解／伪传递律 | Union / Decomposition / Pseudotransitivity | 三条可由基本公理推出的常用规则。 |
| 有效性／完备性 | Soundness / Completeness | 推出来的都真实成立，所有真实蕴涵也都可由系统推出。 |
| 属性集闭包／依赖集闭包 | Attribute Closure／FD Closure | 在 F 下 X 能决定的属性集，或 F 蕴涵的全部依赖。 |
| L／R／LR／NLR 属性 | Left-only / Right-only / Both / Neither | 按是否出现在依赖左右部分类，用来缩小候选码搜索范围。 |
| 等价／覆盖 | Equivalence / Cover | 两依赖集互相蕴涵，或一个蕴涵另一个。 |
| 最小依赖集 | Minimal Cover | 同原集等价，要求右部单项、无多余左部属性和冗余规则。 |
| 关系分解／无损连接 | Relation Decomposition / Lossless Join | 拆表后按应有属性接回原关系，无虚假元组。 |
| 伪元组（虚假元组） | Spurious Tuple | 连接时把不同原行的片段误配，产生[原表从来没有的整行](ch06-relational-design-theory.md#two-kims)。 |
| 函数依赖保持 | Dependency Preservation | 在各子模式分别检验就能保证原依赖。 |
| 追赶表 | Chase Tableau | 建符号表、按依赖合并符号以验分解无损。 |
| 3NF 合成／BCNF 分解 | 3NF Synthesis / BCNF Decomposition | 由最小集建关系并补码，或沿违例依赖反复分解。 |

## 7 数据库设计

[第7章 数据库设计](ch07-database-design.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 数据库设计／结构设计／行为设计 | Database Design / Data Design / Process Design | 从业务需求设计数据库和处理功能，分别关注数据及其加工。 |
| 干件 | Humanware | 这里用来表示技术与管理的协作界面。 |
| 需求分析／结构化分析 | Requirements Analysis / Structured Analysis，SA | 确认数据、操作和边界；逐层分解以厘清需求。 |
| 数据流图 | Data Flow Diagram，DFD | 用外部对象、处理、存储和数据箭头表示业务的数据传递。 |
| 应用数据字典／系统目录 | Data Dictionary，DD / System Catalog | 描述应用业务项与处理、流转；或由 DBMS 记录其管理对象与元数据。 |
| 数据项／数据结构 | Data Item / Data Structure | 不可再分的业务数据单位，及若干数据项的有意义组合。 |
| 数据流／数据存储／处理 | Data Flow / Data Store / Process | 传递的结构、持久保存位置及转换数据的功能。 |
| 概念／逻辑／物理设计 | Conceptual / Logical / Physical Design | 画业务结构，建目标数据模型，选内部存储及访问。 |
| 实施／运行维护 | Implementation / Operation and Maintenance | 建库装入与试运行，再持续监测、维护和修正。 |
| 聚集／概括 | Aggregation / Generalization | E-R 聚集描述组成，概括描述共同超类与其子类。 |
| 超类／子类／指示器 | Supertype / Subtype / Type Discriminator | 共享共同标识，子类记录各自属性；指示器可辅助定位。 |
| 最小／最大基数 | Min–max Cardinality | [双排标记](ch07-database-design.md#min-max-cardinality)的下排写本端一个对象至少、至多参加几次。学生旁写 `1..6` 就是每人须选 1 到 6 门。 |
| 弱实体／标识联系 | Weak Entity / Identifying Relationship | 依赖所有者存在和标识的实体，通常用所有者加局部码识别。 |
| 单值／多值属性 | Single-valued / Multivalued Attribute | 一个对象有一个值，或有多条同类值。 |
| 简单／复合属性 | Simple / Composite Attribute | 属性无须再分，或可分成街道、省市等有用分项。 |
| 存储／派生属性 | Stored / Derived Attribute | 直接保存，或由其它值结合业务规则计算。 |
| 视图集成 | View Integration | 统一多个部门的概念模型，处理属性、命名和结构冲突。 |
| 反规范化 | Denormalization | 为读取性能有意存派生值、重复列或预计算结果，需要同步维护。 |
| 物化视图 | Materialized View | 保存查询结果，在明细变化后按约定刷新。 |
| 水平／竖直划分 | Horizontal / Vertical Partitioning | 按行切分；按列切分时保留连接键。 |
| 聚簇／选择性 | Clustering / Selectivity | 集中保存相关记录；选择性描述条件筛得是否足够少。 |
| 重组织／重构 | Reorganization / Restructuring | 调整存放方式，或因需求变化修改逻辑结构。 |

## 8 数据库恢复技术

[第8章 数据库恢复技术](ch08-recovery.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 事务 | Transaction | 将若干操作合为满足正确性条件的工作单元。 |
| 数据页／脏页 | Data Page / Dirty Page | 数据页是存取数据的单位。缓冲区中被改过、尚未写回存储的页叫脏页。 |
| 持久化／刷盘 | Persistence / Flush | 持久化使内容在断电重启后仍可获得。刷盘把缓冲的内容写向持久存储。日志与数据页可分开写。 |
| 提交／回滚 | Commit / Rollback | 确认事务生效，或取消事务已做的更新。 |
| 自动提交／显式事务／隐式事务 | Autocommit / Explicit / Implicit Transaction | 按语句自动提交，或由指令、DBMS 规则决定事务边界。 |
| 活动／局部提交／已提交 | Active / Partially Committed / Committed | 正在执行，已做完最后操作但尚未确认持久，或已完成提交。 |
| 失败／中止 | Failed / Aborted | 已无法正常续跑，或已撤销其更新。 |
| 原子性／一致性／隔离性／持续性 | Atomicity / Consistency / Isolation / Durability，ACID | 全做或全撤，维持规则，并发时隔离，已提交结果持久。 |
| 事务故障／系统故障／介质故障 | Transaction Failure / System Crash / Media Failure | 单个事务失败，易失状态丢失，或持久副本受损。 |
| 恢复／恢复冗余 | Recovery / Recovery Redundancy | 借额外副本或日志重建正确状态。 |
| 数据转储／日志登记 | Dump / Logging | 留存数据副本，或记录事务的动作和状态。 |
| 静态／动态转储 | Static / Dynamic Dump | 停止修改时转储，或允许事务继续修改时转储。 |
| 海量／增量转储 | Full / Incremental Dump | 存整个副本，或只存上次基准以后的变化。 |
| 更新前值／更新后值 | Before / After Image | 恢复日志中用于撤销和重做的状态。 |
| 写前日志 | Write-Ahead Logging，WAL | 更改的数据持久化以前，相关日志应先持久化。 |
| 撤销／重做 | UNDO / REDO | 按恢复规则消除不应保留的更新或落实应保留的更新。 |
| 检查点／重新开始文件 | Checkpoint / Restart File | 记录恢复起点及活动事务等信息，减少扫描。 |
| 数据库镜像／远程备份站点 | Database Mirroring / Remote Backup Site | 保有额外副本，提高介质故障或场地失效时的连续性。 |

## 9 并发控制

[第9章 并发控制](ch09-concurrency.md)

| 中文 | 英文或缩写 | 含义 |
| --- | --- | --- |
| 串行／交叉并发／同时并发 | Serial / Interleaved / Simultaneous Execution | 逐个事务完成、用交错步骤执行、或由多执行单元同时进行。 |
| 调度 | Schedule | 多个事务操作的总体顺序，保持每个事务内部次序。 |
| 并发 | Concurrency | 一个事务尚未结束时另一个已开始，它们的操作可能交替进行。 |
| 并发控制 | Concurrency Control | 在多个事务共享数据时维持隔离性和正确性。 |
| 丢失修改（丢失更新、更新丢失） | Lost Update | 两笔事务依据同一旧值更新数据，后写入的结果覆盖了前一次修改。 |
| 读脏数据 | Dirty Read | 读到其它事务尚未提交且可能撤销的值。 |
| 不可重复读／幻读 | Non-repeatable Read / Phantom Read | 重读同一记录发现值变了；重复按谓词查集合发现记录数或成员变了。 |
| 封锁／时间戳／乐观控制 | Locking / Timestamp Ordering / Optimistic Concurrency Control | 通过锁、时间顺序或提交前校验协调并发。 |
| 共享锁／排它锁（排他锁） | Shared Lock，S / Exclusive Lock，X | S 允许具有共享资格的并发读，X 为写者独占。 |
| 锁升级 | Lock Upgrade | 例如从 S 改为 X。若另一事务仍持有该对象的 S，就要等它释放。 |
| 锁相容性 | Lock Compatibility | 根据已持有和新请求的锁种类判断能否同时获得。 |
| 一级／二级／三级封锁协议 | Level 1 / 2 / 3 Locking Protocol | 依次要求写锁到事务结束、再加入读锁、再要求读锁也到结束。 |
| 活锁／饥饿 | Livelock / Starvation | 课程叫活锁的现象是事务长时间不能取锁，公平排队可缓解。 |
| 死锁／等待图 | Deadlock / Wait-for Graph | 相互等待导致无法推进，用“等待者→持有者”的图找环。 |
| 一次加锁／顺序封锁 | Conservative Lock Acquisition / Ordered Locking | 开始时集中获得所需锁，或约定资源顺序来预防死锁。 |
| 超时检测／牺牲者 | Timeout Detection / Victim | 等待超时可触发判断；回滚选中的事务释放资源。 |
| 可串行化 | Serializability | 并发调度的效果等价于某个串行调度。 |
| 冲突操作／冲突可串行化 | Conflicting Operations / Conflict Serializability | 不同事务访问同项且至少一写会冲突；若保持所有冲突的顺序可排成串行，就满足冲突可串行。 |
| 冲突优先图 | Precedence Graph | 跨事务冲突按先后连边，无环时可拓扑排序取串行顺序。 |
| 环／拓扑序 | Cycle / Topological Order | 顺着有向边能走回起点，就有环。拓扑序要求每条边都从排在前面的结点指向后面的结点。 |
| 入度／拓扑排序 | In-degree / Topological Sort | 入度是当前指向该点的边数。反复取入度为零的点，并删去它发出的边。[同一张图可能有多种排法](ch09-concurrency.md#db09-orderings)。 |
| 扩展阶段／收缩阶段 | Growing / Shrinking Phase | 两段锁协议中，先申请锁而不释放，开始释放后不得再申请新锁。 |
| 锁点 | Lock Point | 事务取得最后一个锁的时刻。满足两段锁协议时，可按锁点先后给出等价串行顺序。 |
| 两段锁协议 | Two-Phase Locking，2PL | 扩展阶段加锁，收缩阶段解锁，首次解锁后不可再加锁。 |
| 严格两段锁 | Strict Two-Phase Locking | 同时满足两段锁与写锁持到事务提交或撤销，避免其他事务读取尚未提交的写入。 |
| 封锁粒度／多粒度树 | Lock Granularity / Multiple-granularity Lock Tree | 可按库、表、页或行等范围加锁，大小影响并发与开销。 |
| 显式锁／隐式锁 | Explicit / Implicit Lock | 直接在结点申请的锁，或因祖先锁而覆盖后代的锁效力。 |
| 意向共享锁／意向排它锁 | Intention Shared，IS / Intention Exclusive，IX | 表明要在更细粒度获取共享锁或排它锁。 |
| 共享加意向排它锁 | Shared with Intention Exclusive，SIX | 等效于结点共享读并许可在其部分后代申请排它锁。 |
