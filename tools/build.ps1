[CmdletBinding()]
param(
    [string] $Python,
    [string] $Node
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
if (-not $Python) { $Python = Join-Path $projectRoot '.venv\Scripts\python.exe' }
if (-not $Node) {
    if (Test-Path -LiteralPath 'D:\node.js\node.exe' -PathType Leaf) {
        $Node = 'D:\node.js\node.exe'
    } else {
        $Node = (Get-Command node.exe -ErrorAction Stop).Source
    }
}
if (-not (Get-Command $Python -ErrorAction SilentlyContinue)) {
    throw "找不到 Python：$Python。请先创建项目虚拟环境。"
}

Push-Location $projectRoot
$previousDiagramNode = $env:NOTEBOOK_NODE
$previousMkDocsNotice = $env:NO_MKDOCS_2_WARNING
try {
    $env:NOTEBOOK_NODE = $Node
    $env:NO_MKDOCS_2_WARNING = '1'
    & $Python -X utf8 tools/check_notes.py
    if ($LASTEXITCODE -ne 0) { throw '笔记结构检查失败。' }

    & $Python -X utf8 tools/check_prose.py
    if ($LASTEXITCODE -ne 0) { throw '笔记文风检查失败。' }

    & $Python -X utf8 tools/run_verify.py
    if ($LASTEXITCODE -ne 0) { throw '例题与自测题复算失败。' }

    & $Node tools/test_widgets.mjs
    if ($LASTEXITCODE -ne 0) { throw '离线工具测试失败。' }

    & $Python -X utf8 -m mkdocs build --strict
    if ($LASTEXITCODE -ne 0) { throw 'MkDocs 严格构建失败。' }

    & $Node tools/check_math.mjs
    if ($LASTEXITCODE -ne 0) { throw 'KaTeX 公式检查失败。' }

    & $Node tools/check_mermaid.mjs
    if ($LASTEXITCODE -ne 0) { throw 'Mermaid 语法检查失败。' }

    & $Node tools/check_search.mjs
    if ($LASTEXITCODE -ne 0) { throw '课程术语搜索检查失败。' }

    & $Python -X utf8 tools/check_rendered.py
    if ($LASTEXITCODE -ne 0) { throw 'HTML 内容检查失败。' }

    & $Python -X utf8 tools/check_offline.py
    if ($LASTEXITCODE -ne 0) { throw '离线资源检查失败。' }
} finally {
    $env:NOTEBOOK_NODE = $previousDiagramNode
    $env:NO_MKDOCS_2_WARNING = $previousMkDocsNotice
    Pop-Location
}
