# AGENTS.md — 大三上四门课程自学笔记项目

> 本文件是**硬性规范**，每次开始工作、每次上下文压缩后都必须重新阅读。
> 任务清单见 `PLAN.md`，进度见 `PROGRESS.md`（由你维护）。

## 1. 项目目标

为用户制作 4 门课的**自学型课程笔记**（本地离线 HTML 网站），用户将**完全依靠这些笔记从零自学**并通过**闭卷**期末考试（距考试约 4 周）。

| 课程 | 目录名 | 课件（考试范围以此为准） |
|---|---|---|
| 计算机网络 | `networks` | `D:\大学\大三上\计算机网络\计算机网络A班PPT3.2\*.pdf` |
| 编译原理 | `compilers` | `D:\大学\大三上\编译原理\*.pdf` |
| 数据库系统 | `databases` | `D:\大学\大三上\数据库\*.pdf`（不含课程大作业 docx） |
| 机器学习 | `ml` | `D:\大学\大三上\机器学习\*.pdf` |

用户画像：**基本没学过 / 跟不上**。笔记必须能让零基础的人读懂：先讲动机和直觉，再讲定义和原理，再给例题，最后讲考试怎么考。

## 2. 内容规则（最重要）

1. **课件定范围、定术语、定解题格式。** 课件里的每个知识点都必须覆盖（通过 outline 清单逐项核对）。符号、算法步骤、表格格式**严格按课件写法**（考试按老师写法给分）；若教材/通行写法不同，在 `!!! note` 中注明差异。
2. **允许适度拓展**：可补充龙书（`D:\大学\大三上\compilers (Alfred V.Acho...).pdf`）、Kurose（`D:\大学\大三上\Computer Networking A Top-Down Approach...pdf`）或通行教材的经典例子与习题，但必须用 `!!! info "拓展（非课件）"` 标出，且不得引入课件之外的新考点。
3. **计网旧资料**（`计算机网络\计网\` 下的旧 PPT、计网复习、复习笔记、习题答案、往年卷）**只作参考**：与 A班PPT3.2 不重合的内容**不写进正文**；往年卷中超纲的题只在统计里计为"超纲（旧大纲）"。
4. **不编造考试信息。** 三门无真题的课，考点重要性只能根据课件中"掌握/理解/了解/重点"等字样和此类课程典型题型推断，并标注"（推断）"。计网考点重要性以真题统计为准，标注"（真题 N 次）"。
5. **每个二级小节标注课件来源页码**，格式固定：`<p class="src">📄 课件 ch5 p.45–52</p>`（编号用该课程课件文件的章号）。
6. **所有可计算的例题/自测题答案必须经脚本验证**（见 §5）。不能验证的（概念题、简答题）须与课件原文核对。
7. 语言：简体中文；专业术语首次出现写成"中文（English）"，并收录进该课程 `glossary.md`。

## 3. 章节页面模板（每章必须包含，标题文字固定，便于 lint）

```markdown
# 第N章 章名

<div class="chapter-meta">课件：`文件名.pdf`（共 X 页）｜建议学时：X h｜重要度：★★★★☆（推断/真题 N 次）</div>

## 本章导航
- 学习目标（掌握 / 理解 / 了解，摘自课件"本章目标/要求"，没有则推断并标注）
- 前置知识（链接到相关章节）
- 知识地图（Mermaid 图）

## N.1 ……（正文小节，按课件顺序）
   每个知识点：动机/直觉 → 定义 → 原理/算法步骤 → 例题 → 易错点 → 考试怎么考
<p class="src">📄 课件 chN p.a–b</p>

## 本章小结
（一屏可读完的速记：核心概念、公式、算法步骤）

## 自测题
（8–15 题，覆盖本章所有"掌握"级知识点；题型贴近闭卷考试；答案折叠）

## 往年真题
（仅计网：本章相关真题，注明年份出处，附解答；其他课程省略本节）
```

### Admonition 约定（不要自创别的类型）

| 用途 | 写法 |
|---|---|
| 定义 | `!!! abstract "定义：xxx"` |
| 定理/性质/算法 | `!!! note "算法：xxx"` |
| 例题（题面展开，解答折叠） | `!!! example "例题 N.k"` + 内嵌 `??? success "解答"` |
| 易错点 | `!!! warning "易错点"` |
| 考试怎么考 | `!!! tip "考点（推断）"` 或 `!!! tip "考点（真题 N 次）"` |
| 拓展 | `!!! info "拓展（非课件）"` |
| 自测题 | `??? question "Q1. ……"`，内嵌 `??? success "答案"` |

算法类内容（子集构造、LL(1)/LR 分析过程、Dijkstra、距离向量、CRC、闭包计算、ID3、k-means、反向传播等）**必须给出逐步表格**，每一步一行，不能只给结果。

## 4. 工程约定

- 项目根：`D:\practice\notebookPRO2`。Python 虚拟环境 `.venv`（用 `D:\anaconda3\python.exe -m venv .venv` 创建）；Node 在 `D:\node.js\node.exe`。
- 站点：MkDocs Material，源文件 `docs/`，输出 `site/`。必须能**离线**直接双击 `site/index.html` 使用（`offline` 插件、`use_directory_urls: false`、KaTeX 与 Mermaid **本地 vendor**，构建产物中不得出现任何 CDN URL）。
- 目录：
  ```
  docs/index.md                 首页：使用说明、四门课入口、全部章节建议学时表
  docs/<course>/index.md        课程主页：学习路线、章节列表、考试题型（推断/真题）
  docs/<course>/chXX-<slug>.md  章节
  docs/<course>/glossary.md     术语表（中英对照）
  docs/<course>/cheatsheet.md   考前速查（公式、算法步骤、易混概念对比）
  docs/<course>/exam-analysis.md 考点分析（计网：真题统计；其余：推断）
  docs/<course>/mock-exam.md    模拟卷 + 详解 + 评分要点
  docs/tools/                   交互小工具（Phase 5）
  docs/assets/{css,js,vendor,figs,slides}/
  tools/                        提取、渲染、lint 等脚本
  verify/<course>/              例题验证脚本
  work/                         中间产物（文本提取、页面渲染、outline、真题转录）
  ```
- 图：能用代码画的用 Mermaid（DFA/NFA 用 flowchart + 双圈节点、协议交互用 sequenceDiagram、树/项目集族用 flowchart）；Mermaid 画不好的用 TikZ（本机 TeX Live：`D:\texlive\2026\bin\windows`）经 `dvisvgm` 转 SVG，源码放 `docs/assets/figs/src/`。复杂示意图截取课件页面区域，存 `docs/assets/slides/<course>/`（裁剪到图的区域、宽 ≤ 1000px、优先 WebP/JPEG，单章 ≤ 15 张），图下注明 `课件 chN p.X`。
- 不读 PPTX（PDF 已足够）；需要时可用 python-pptx 读演讲者备注。
- **只读**：`D:\大学\` 下任何文件都不得修改、移动、删除。
- Git：项目根 `git init`；`.gitignore` 忽略 `.venv/ site/ node_modules/ work/pages/`。每完成一个 PLAN 任务提交一次，信息格式 `[<任务ID>] 简述`。

## 5. 验证（完成定义的一部分）

- `verify/<course>/chXX_*.py`：对本章每道可计算的例题/自测题重新计算答案并 `assert`。例：子网划分、CRC、校验和、时延/吞吐计算、FIRST/FOLLOW、LL(1) 表、LR 项目集与分析表、NFA→DFA、DFA 最小化、属性闭包、候选码、最小函数依赖集、无损分解判定、可串行化判定、信息增益/基尼、朴素贝叶斯、SVM 小算例、k-means、PCA、BP 一步更新等。
- SQL 例题：在 `verify/databases/` 中用 Python `sqlite3` 建课件中的示例库（Student/Course/SC 等）实际执行；方言不兼容的（如 GRANT）注明"仅语法核对"。
- `tools/check_notes.py`：结构 lint（§3 必备标题齐全、自测题 8–15、每个二级正文小节有 `class="src"`、图片/链接存在、admonition 语法正确）。
- `tools/check_math.mjs`：用本地 KaTeX 渲染构建产物中的全部公式，`throwOnError: true`，零报错。
- `mkdocs build --strict` 零警告。
- 渲染抽检：用 Edge 无头截图 `msedge --headless --disable-gpu --virtual-time-budget=8000 --window-size=1280,2400 --screenshot=<png> file:///.../site/<page>.html`，查看截图确认公式、Mermaid、折叠块正常。

## 6. 每章完成定义（DoD）

一章只有同时满足以下全部条件才能在 PROGRESS.md 中勾选：
1. `work/outlines/<course>/chXX.md` 中每个知识点都已勾选（或注明"课件仅提及，正文一句带过"）。
2. 符合 §3 模板；自测题 8–15 题且全部有答案。
3. 本章 verify 脚本全部通过。
4. `check_notes.py`、`check_math.mjs`、`mkdocs build --strict` 全部通过。
5. 至少一张渲染截图已查看无误。
6. 已 git commit，PROGRESS.md 已更新（含本章字数、例题数、自测题数、截图数）。

## 7. 断点续写协议

- 每次开始（包括上下文压缩后）：读 `AGENTS.md` → `PROGRESS.md` → 从**第一个未勾选任务**继续；不要重做已勾选任务。
- 做长任务时，在 PROGRESS.md 的"当前任务"区记录子步骤进度（例如"ch5：已写 5.1–5.4，5.5 待写"），保证压缩后能接上。
- 遇到无法解决的问题：记录到 PROGRESS.md 的"问题与决定"区，做出最保守的合理决定并继续，不要停下来等待。

## 8. 禁止事项

- 不得为了赶进度省略例题解答、逐步表格或验证脚本。
- 不得把整门课写进一个超长文件；不得生成空洞的"占位"章节后勾选完成。
- 不得在正文中堆砌课件原文截图代替讲解。
- 不得引用 CDN；不得修改 `D:\大学\`；不得删除 `work/` 中的中间产物（`work/pages/` 可按需重新生成）。

## 9. 拓展课程：操作系统

- 目录为 `docs/os`，本地课件为 `D:\大学\大三上\OperateSystem\PPT\*.pdf`。这是课外自学课程，按理解顺序组织，可参考 Operating System Concepts 第 10 版与 Operating Systems: Three Easy Pieces。课件是章节导航和页码出处，允许教材补充以及用更清楚的英文术语。
- 沿用站点、校验、章节模板、例题、自测和截图要求。正文按自学目标组织，覆盖清单核对本课程采纳的主题。课程主页提供路线、术语表、机制速查与动手练习。

## 10. 拓展课程：计算机组成原理与独立阅读

- 计组目录为 `docs/architecture`。本地资料位于 `D:\大学\课程\大二上\计组`，参考 Patterson 与 Hennessy 的 Computer Organization and Design RISC-V Edition 第 2 版。这是课外自学，采用 RV64I 主线，并分开标注 M 等可选扩展。
- 六门课的定义、图、公式、题面和解题过程在正文里给全。每个小节保留原有来源标记，构建时显示成链接到本课程 `sources.md` 的小角标。教材来源可用 `<p class="src">📘 教材 ch5 §5.1–5.2</p>`。
- 参考资料页允许记录版本、页码、原图方位和勘误。正文可以说明所用模型与其他模型的差别，读者不用打开课件即可完成练习。
