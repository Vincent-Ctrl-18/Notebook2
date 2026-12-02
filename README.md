# Notebook2 · 课程自学笔记

计算机网络、编译原理、数据库系统和机器学习各有术语表、速查页和模拟卷。另有两门课外自学课程。[操作系统](docs/os/index.md)讲进程、并发、内存、设备和文件，[计算机组成原理](docs/architecture/index.md)从 RISC-V 指令追到处理器和缓存。各章都有完整题面、图表、逐步例题和折叠自测。原资料和页码通过角标查阅。

在本地项目目录双击 `site/index.html` 离线阅读。仓库提供网站源文件与构建工具，克隆后先构建一次。

## Windows 构建

在项目根目录用 PowerShell 运行以下命令。需有 Python 3.12 和 Node.js，`tools/build.ps1` 也可用 `-Node` 指定 Node 路径。

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
.\tools\build.ps1
```

依赖安装需要联网。构建后可把整个 `site` 目录复制到别处，直接打开里面的 `index.html`。KaTeX、Mermaid、字体和搜索资源随目录提供。

## Linux 与 macOS 构建

在项目根目录使用 Python 3.12 和 Node.js 24。

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci
.venv/bin/python -X utf8 tools/check_notes.py
.venv/bin/python -X utf8 tools/run_verify.py
node tools/test_widgets.mjs
.venv/bin/python -X utf8 -m mkdocs build --strict
node tools/check_math.mjs
node tools/check_mermaid.mjs
.venv/bin/python -X utf8 tools/check_rendered.py
.venv/bin/python -X utf8 tools/check_offline.py
```

只需重跑题目复算时，可以直接运行上面的 `tools/run_verify.py` 命令。Windows 下对应为 `.venv\Scripts\python.exe -X utf8 tools/run_verify.py`。

GitHub Pages 使用 `mkdocs.pages.yml` 构建，浏览器经 HTTPS 读取搜索索引。本地双击版从默认的 `mkdocs.yml` 构建，随站点生成可供 `file://` 读取的索引。

`docs/` 保存笔记正文，`verify/` 保存例题与模拟卷的复算脚本，`work/outlines/` 保存按课件页码核对的覆盖清单。实施进度和统计见 [PROGRESS.md](PROGRESS.md)。
