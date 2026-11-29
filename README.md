# Notebook2 · 大三上课程笔记

计算机网络、编译原理、数据库系统和机器学习的中文自学笔记。每章包含课件索引、手算例题、折叠自测和答案。各课程另有术语表、速查页和模拟卷。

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

`docs/` 保存笔记正文，`verify/` 保存例题与模拟卷的复算脚本，`work/outlines/` 保存按课件页码核对的覆盖清单。实施进度和统计见 [PROGRESS.md](PROGRESS.md)。
