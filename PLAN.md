# PLAN.md — 执行计划

> 规范见 `AGENTS.md`（必须先读）。本文件是任务清单的唯一来源。
> **Phase 0 第一步：把下面所有任务（含 ID）复制为 `PROGRESS.md` 中的勾选清单**，之后只在 PROGRESS.md 中勾选和记录。
> 顺序：Phase 0 → 1 → 2 → 3（按课程顺序：计网 → 编译 → 数据库 → 机器学习）→ 4 → 5 → 6。
> 每门课的 Phase 2 outline 必须在该课 Phase 3 写作之前完成。Phase 4 的课程级页面在该课全部章节完成后立即做。

---

## Phase 0 — 搭建骨架

- [ ] **P0-1** 建 `PROGRESS.md`（结构：当前任务 / 勾选清单 / 每章统计表 / 问题与决定 / 会话日志）。`git init`，写 `.gitignore`。
- [ ] **P0-2** 环境：`.venv` 安装 `mkdocs-material pymdown-extensions pymupdf pillow rapidocr-onnxruntime numpy scikit-learn`，写 `requirements.txt`；`npm init -y && npm i katex mermaid`（项目根，供 vendor 与 lint 使用）。
- [ ] **P0-3** `mkdocs.yml`：Material 主题、`language: zh`、深色/浅色切换、`navigation.sections/indexes/top/footer`、`toc.follow`、`search`、`offline` 插件、`use_directory_urls: false`；扩展 `admonition`、`pymdownx.details`、`pymdownx.superfences`（mermaid 自定义 fence）、`pymdownx.arithmatex(generic: true)`、`pymdownx.tabbed`、`tables`、`attr_list`、`md_in_html`、`footnotes`、`pymdownx.highlight`、`pymdownx.tasklist`。KaTeX 与 Mermaid 从 `node_modules` 复制到 `docs/assets/vendor/` 并本地引用。
- [ ] **P0-4** `docs/assets/css/notes.css`：`.chapter-meta`、`.src`（小号灰字）、逐步算法表格（等宽、斑马纹）、打印友好。
- [ ] **P0-5** 写 `docs/_style-guide.md`（不进导航，`not_in_nav`）：用一个真实的小例子（例如"NFA→DFA 子集构造"的一小节）完整演示 AGENTS.md §3 的所有元素：定义、算法、逐步表格、Mermaid DFA、公式、例题+折叠解答、易错点、考点、拓展、来源页码、自测题。**以后所有章节以它为样板。**
- [ ] **P0-6** 工具脚本：
  - `tools/extract_text.py`：PDF → `work/text/<course>/<文件名>.md`，每页以 `<!-- p.N -->` 分隔；输出每页字符数，字符数 < 40 的页标记为"图片页/扫描页"。
  - `tools/render_pages.py`：指定 PDF 与页码范围 → `work/pages/<course>/<文件名>/pNNN.png`（150 dpi）；支持 `--clip x0,y0,x1,y1 --out docs/assets/slides/...` 裁剪导出 WebP。
  - `tools/ocr_pages.py`：rapidocr 识别扫描页 → `work/ocr/...md`。
  - `tools/check_notes.py`、`tools/check_math.mjs`（见 AGENTS.md §5）。
  - `tools/build.ps1`：依次运行 check_notes → mkdocs build --strict → check_math → CDN URL 扫描（`site/` 中不得出现 `unpkg|jsdelivr|cdnjs|googleapis|cloudflare`）。
  - `tools/shot.ps1 <page>`：Edge 无头截图到 `work/shots/`。
- [ ] **P0-7** 验收：`docs/index.md` 占位 + 样板页构建通过；**双击 `site/index.html`（file://）** 时搜索、公式、Mermaid、折叠、深浅色均正常（用截图确认，Mermaid 不能回退到 CDN）。提交。

## Phase 1 — 资料提取与盘点

- [ ] **P1-1** 对四门课全部课件 PDF 运行 `extract_text.py`。生成 `work/sources.md`：每个文件 → 课程、章号、页数、文字页/图片页数量。
- [ ] **P1-2** 计网参考资料盘点（`D:\大学\大三上\计算机网络\计网\计网\`）：
  - 跳过：所有文件名含"满绩小铺"的广告文件、`19-20（第二学期课程报告）.pdf`。
  - 往年卷/期中卷/月考：逐份判断文字版还是扫描版；扫描版先 OCR，再用图片查看逐页核对修正（卷面有水印，注意辨别）。`计算机网络与通信原理期末考试试卷.pdf`、`计算机网络期末试题.pdf`（各约 80 页扫描）也要处理。
  - 转录到 `work/exams/networks/<年份-类型>.md`：保留题号、题型、分值；若有官方答案（如 `23-24计网期中答案.pdf`、`24-25…答案`）一并转录并标"官方答案"。
  - `24计算机网络习题参考答案.pdf`、`计网复习笔记.pdf`、`计网复习\*.pdf`：提取文字，作为题库和参考，不直接搬进正文。
- [ ] **P1-3** 渲染策略：图片页、公式密集页、含图页需要渲染后**查看图片**才能准确理解（编译原理课件文字密度很低，几乎每页都要看图）。写作某章时再按需渲染该章页面，不必一次全部渲染。

## Phase 2 — 知识点 outline（每门课写作前完成）

每章生成 `work/outlines/<course>/chXX.md`：
- 按课件顺序列出**每一个知识点**（`- [ ] 知识点 | 课件 p.a–b | 层级：掌握/理解/了解 | 依据`）。
- 标出课件中的例题、算法、公式、图（需要重画还是截图）。
- 计网：标注每个知识点在真题中出现的次数和年份。

另为每门课生成 `work/outlines/<course>/_course.md`：章节依赖关系、题型推断（闭卷）、各章重要度和建议学时（合计约为该课 4 周内可分配的学时，用户自行排进度）。

- [ ] **P2-NET** 计网 outline（ch1–ch9）+ 真题逐题归类到章节/知识点（超纲题单列）。
- [ ] **P2-CMP** 编译原理 outline（ch1–ch12，其中 10/11/12 在同一个 PDF）。
- [ ] **P2-DB** 数据库 outline（ch1–ch9）。
- [ ] **P2-ML** 机器学习 outline（第0讲–第11讲）。

## Phase 3 — 撰写章节

### 每章工作循环（严格执行）

1. 读 outline → 渲染并查看本章需要看图的页面。
2. 按 AGENTS.md §3 模板写作，以 `_style-guide.md` 为样板。
3. 例题：优先使用课件例题（讲透每一步），不足时补充（计网优先用真题）。每章正文例题 ≥ 3（了解级章节 ≥ 1），重点算法每个至少一道完整例题。
4. 写 verify 脚本并通过；SQL 在 sqlite 中执行。
5. 自测题 8–15 道（含答案）；计网追加"往年真题"小节。
6. outline 逐项勾选 → `tools/build.ps1` 通过 → 截图检查 → 更新 PROGRESS.md 统计 → git commit。

篇幅参考（中文字数，不含代码与表格）：核心章 8k–20k，一般章 5k–10k，了解级章 3k–6k。以"零基础读者能看懂"为准，不为凑字数。

### 计算机网络（`docs/networks/`，课件 `计算机网络A班PPT3.2`）

- [ ] **NET-01** ch1 引言
- [ ] **NET-02** ch2 物理层（奈氏/香农公式、编码、复用等计算）
- [ ] **NET-03** ch3 数据链路层（成帧、CRC、滑动窗口协议与效率计算）
- [ ] **NET-04** ch4 MAC 子层（ALOHA、CSMA/CD、以太网、交换机、VLAN、无线局域网）
- [ ] **NET-05** ch5 网络层（IPv4/子网/CIDR、ARP/DHCP/NAT/ICMP、路由算法、OSPF/RIP/BGP、IPv6 等；篇幅最大，可分 5a/5b 两页）
- [ ] **NET-06** ch6 传输层（UDP、TCP 连接管理、可靠传输、流量与拥塞控制）
- [ ] **NET-07** ch7 应用层
- [ ] **NET-08** ch8 网络安全
- [ ] **NET-09** ch9 新型网络与技术

### 编译原理（`docs/compilers/`）

> 课件为武汉大学编译原理课程组体系，**术语与算法格式必须跟课件**（如文法记号 G[S]、规范推导、各分析表格式）。龙书仅作拓展。

- [ ] **CMP-01** 第1章 引论
- [ ] **CMP-02** 第2章 形式语言概论（文法、推导、语法树、二义性、文法分类）
- [ ] **CMP-03** 第3章 有穷自动机（DFA/NFA、子集构造、最小化、正规文法/正规式与 FA 互转）
- [ ] **CMP-04** 第4章 词法分析
- [ ] **CMP-05** 第5章 自上而下语法分析（消除左递归/回溯、FIRST/FOLLOW、LL(1)、递归下降）
- [ ] **CMP-06** 第6章 自下而上语法分析（按课件内容，如算符优先等）
- [ ] **CMP-07** 第7章 LR(k) 分析（LR(0)/SLR(1)/LR(1)/LALR(1)，项目集族、分析表、分析过程；最重的一章，可分两页）
- [ ] **CMP-08** 第8章 语法制导翻译（属性文法、中间代码：逆波兰/三元式/四元式，各类语句翻译）
- [ ] **CMP-09** 第9章 运行阶段存储组织与分配
- [ ] **CMP-10** 第10–12章 符号表、代码优化、目标代码生成（一页三大节或三页，按内容量决定）

### 数据库系统（`docs/databases/`）

- [ ] **DB-01** 第1章 绪论
- [ ] **DB-02** 第2章 关系模型（关系代数：每种运算都有表格示例）
- [ ] **DB-03** 第3章 SQL（按课件示例库，所有查询在 sqlite 中验证；可分两页：定义/查询 与 更新/视图）
- [ ] **DB-04** 第4章 数据库安全性
- [ ] **DB-05** 第5章 数据库完整性
- [ ] **DB-06** 第6章 关系数据理论（函数依赖、范式、Armstrong 公理、闭包、最小依赖集、候选码、分解）
- [ ] **DB-07** 第7章 数据库设计（ER 图用 Mermaid erDiagram 或 TikZ，ER→关系模式转换）
- [ ] **DB-08** 第8章 数据库恢复技术
- [ ] **DB-09** 第9章 并发控制（封锁协议、可串行化判定、两段锁、死锁）

### 机器学习（`docs/ml/`）

> 推导类内容（线性回归闭式解、对率回归、SVM 对偶、BP 等）给出完整推导，同时标注"考试可能要求推导到哪一步（推断）"。所有数值例子用 numpy 验证。

- [ ] **ML-00** 第0讲 数学基础提要
- [ ] **ML-01** 第1讲 概论
- [ ] **ML-02** 第2讲 模型评估与选择（混淆矩阵、P/R/F1、ROC/AUC、交叉验证、偏差-方差）
- [ ] **ML-03** 第3讲 线性模型（线性回归、对率回归、LDA、多分类）
- [ ] **ML-04** 第4讲 贝叶斯分类器（朴素贝叶斯、拉普拉斯修正等）
- [ ] **ML-05** 第5讲 支持向量机
- [ ] **ML-06** 第6讲 决策树（信息增益、增益率、基尼、剪枝）
- [ ] **ML-07** 第7讲 集成学习（Boosting/AdaBoost、Bagging、随机森林）
- [ ] **ML-08** 第8讲 降维与度量学习（kNN、MDS、PCA 等）
- [ ] **ML-09** 第9讲 聚类（性能度量、k-means、密度/层次聚类等）
- [ ] **ML-10** 第10讲 强化学习
- [ ] **ML-11** 第11讲 神经网络（感知机、BP 推导与数值算例）

## Phase 4 — 课程级页面（每门课章节写完后立即做）

每门课：`index.md`（学习路线 Mermaid 图、章节表含建议学时与重要度、如何使用本笔记）、`glossary.md`、`cheatsheet.md`、`exam-analysis.md`、`mock-exam.md`。

- 模拟卷：闭卷、满分 100、题型与分值分布——计网依据真题统计；其他三门依据推断并在卷首说明。每题附折叠详解与评分要点；计算题答案经 verify 验证。
- 计网 `exam-analysis.md`：真题来源列表、各章分值占比、高频考点 Top 20（含出现年份）、典型题型套路、超纲题列表。

- [ ] **C4-NET** 计网课程级页面
- [ ] **C4-CMP** 编译原理课程级页面
- [ ] **C4-DB** 数据库课程级页面
- [ ] **C4-ML** 机器学习课程级页面
- [ ] **C4-HOME** 首页 `docs/index.md`：使用说明（如何离线打开、如何用折叠答案自测）、四门课入口卡片、全部章节建议学时总表（不排日程，用户自己安排）。

## Phase 5 — 交互小工具（所有笔记完成后才开始）

约束：
- 原生 JS，无框架、无构建步骤、无外部依赖；每个工具一个 `docs/assets/tools/<name>.js` + 一个 `docs/tools/<name>.md` 页面（并在相关章节末尾放链接）。
- 工具必须**展示逐步过程**（与笔记中逐步表格格式一致），不仅给出结果；输入非法时给出明确提示。
- 每个工具的核心算法写成可在 Node 中 import 的纯函数，`tools/test_widgets.mjs` 用**对应 verify 脚本中的同一批用例**测试，全部通过才算完成。
- 每个工具截图检查一次。不允许为工具修改已完成的笔记正文（只加链接）。

- [ ] **T5-1** IPv4 子网 / CIDR 计算器（网络号、广播地址、可用主机、子网划分、路由聚合、最长前缀匹配）
- [ ] **T5-2** CRC 计算器（多项式除法逐步过程）
- [ ] **T5-3** NFA→DFA 子集构造（逐步表格 + 结果 DFA 状态转换表）
- [ ] **T5-4** FIRST / FOLLOW / LL(1) 分析表计算器（输入文法，记号与课件一致）
- [ ] **T5-5** 属性闭包 / 候选码 / 最小函数依赖集计算器
- [ ] **T5-6** 决策树划分计算器（信息熵、信息增益、增益率、基尼指数）

## Phase 6 — 最终质检

- [ ] **P6-1** 全量 `tools/build.ps1` 通过；`site/` 中零 CDN 引用；离线双击可用。
- [ ] **P6-2** 覆盖率复核：所有 outline 知识点 100% 勾选；生成 `work/coverage-report.md`（每章知识点数、例题数、自测题数、verify 用例数）。
- [ ] **P6-3** 抽样复核：每门课随机抽 10% 的例题和自测题，独立重新求解并与笔记答案比对；发现错误则修正并扩大抽样到该章全部。
- [ ] **P6-4** 零基础通读：以"没上过课的学生"视角逐章检查——是否有未解释就使用的术语、跳步推导、前后符号不一致；修正。
- [ ] **P6-5** 每门课主页、每章页面各截图一张检查排版。
- [ ] **P6-6** PROGRESS.md 写最终报告：完成情况、各课统计、已知局限（如推断的考点）、建议的复习方法。最终提交。

---

## 拓展课程 — 操作系统
- [x] **OS-COURSE** 将操作系统加入离线站。参考 `D:\大学\大三上\OperateSystem\PPT` 的 15 份 PDF、Operating System Concepts 第 10 版和 OSTEP。按入门、并发、内存及持久化组织，各章可独立阅读，保留常见英文术语，编写逐步例题、课件导读、折叠自测与计算复核，附中英术语表、机制速查和动手练习。
- [x] **OS-VERIFY** 逐章检查可计算题、结构、公式、离线资源和阅读界面，记录统计与完成状态，提交必要源文件。

- [x] **OS-REVIEW** 逐章通读操作系统，修正错误和零基础阅读跳步。例题与自测各随机抽取至少 10% 独立重做。

## 六门课扩充与独立阅读

- [x] **SELF-STUDY-2** 扩充操作系统全部 15 章，新增计算机组成原理 6 章 8 页，重整六门课参考资料与可离线访问的角标。补齐受影响的题面和图表，并复算、构建、逐章检查。

- [x] **CO-DEPTH** 将计算机组成原理从课程导读扩充为完整自学笔记，补齐八页核心机制、按步推导和跨章练习，更新验证、纲目和来源索引。
- [x] **CO-READ** 重写计组八页的正文讲解，按具体动作、图和现象引出术语。按能连续阅读正文的路线复核。

## 附：Codex 启动提示词（用户使用）

```
请先完整阅读 D:\practice\notebookPRO2\AGENTS.md 和 PLAN.md，然后从 PLAN.md 的 Phase 0 开始执行。
如果 PROGRESS.md 已存在，则按 AGENTS.md §7 断点续写协议，从第一个未勾选任务继续。
全程自主执行直到 Phase 6 全部完成，不需要征求我的确认；遇到问题按 AGENTS.md §7 记录并做保守决定。
```
