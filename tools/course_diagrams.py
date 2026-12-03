"""Lay out course flowcharts once at build time; the SVG travels inside the offline page."""
import json
import logging
import os
import re
import subprocess
from html import unescape
from pathlib import Path

FLOW = re.compile(r'<pre class="mermaid"><code>(flowchart\b.*?)</code></pre>', re.S)
HEAD = re.compile(r'<h([123])\b[^>]*>(.*?)</h\1>', re.S)
log = logging.getLogger("mkdocs.course_diagrams")


def on_env(env, config, files):
    diagrams = []
    pages = []
    for file in files.documentation_pages():
        page = file.page
        if not page or not page.content:
            continue
        matches = list(FLOW.finditer(page.content))
        if not matches:
            continue
        headings = iter(HEAD.finditer(page.content))
        heading = next(headings, None)
        title = page.title
        offset = len(diagrams)
        for number, match in enumerate(matches, 1):
            while heading and heading.start() < match.start():
                title = unescape(re.sub(r"<[^>]*>", "", heading[2]))
                heading = next(headings, None)
            nearby = re.sub(r"<[^>]*>", "", page.content[max(0, match.start() - 620):match.start()]
                            + page.content[match.end():match.end() + 620])
            diagrams.append({
                "code": unescape(match[1]).strip(),
                "id": f"course-graph-{number}",
                "title": title + (" · 知识地图" if title == "本章导航" else " · 关系图"),
                "location": f"{file.src_uri} 图 {number}",
                "keepDirection": bool(re.search(r"从左|从右|从上|从下|左右两|左侧|右侧|左半|右半|横向|横轴|纵轴|最左|最右", nearby)),
            })
        pages.append((page, offset, len(matches)))

    if not diagrams:
        return env
    script = Path(__file__).with_name("render_course_graphs.mjs")
    process = subprocess.run(
        [os.environ.get("NOTEBOOK_NODE") or "node", os.fspath(script)], input=json.dumps(diagrams, ensure_ascii=False),
        stdout=subprocess.PIPE, encoding="utf-8", check=True,
    )
    graphs = json.loads(process.stdout)
    if len(graphs) != len(diagrams):
        raise ValueError("图件数与源文件不符")
    for page, offset, count in pages:
        replacements = iter(graphs[offset:offset + count])
        page.content = FLOW.sub(lambda match: next(replacements) or match[0], page.content)
    log.info("生成 %d 幅可离线阅读的 SVG 关系图", sum(bool(graph) for graph in graphs))
    return env
