"""Lint note structure, nested exercises, source markers, and local links."""

from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import markdown
from markdown.extensions.tables import TableProcessor

from pdf_inputs import ROOT
from source_notes import BOOK_READING

DOCS = ROOT / "docs"
COURSES = {"networks", "compilers", "databases", "ml", "os", "architecture"}
REQUIRED_SECTIONS = ("本章导航", "本章小结", "自测题")
CHAPTER_FILE = re.compile(r"ch\d{2}(?:[a-z]|-\d{2})?-.+\.md")
BODY_SECTION = re.compile(r"^\d+[a-z]?\.\d+(?:\s|$)")
SOURCE_MARKER = re.compile(r'<p class="src">📄 课件 ch(\d+)(?:[a-z])? p\.([1-9]\d*)(?:–([1-9]\d*))?</p>')
BOOK_MARKER = re.compile(
    r'<p class="src">📘 教材 ch(\d+) §(\d+\.\d+)(?:–(\d+\.\d+))?'
    r'(?: · (?:印刷 p\.|电子附页 )[1-9]\d*[^<>\n]*)?</p>'
)
APPENDIX_MARKER = re.compile(
    r'<p class="src">📘 教材附录 ([A-D]) §([A-D]\.\d+)(?:–([A-D]\.\d+))?'
    r' · 印刷 p\.[A-D]-[1-9]\d*[^<>\n]*</p>'
)
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
MARKER = re.compile(r"^( *)(!!!|\?\?\?)(.*)$")
BLOCK = re.compile(r'^\s+(\w+) "([^"]+)"\s*$')
BLOCK_TYPES = {
    "!!!": {"abstract", "note", "example", "warning", "tip", "info"},
    "???": {"success", "question"},
}
QUESTION = re.compile(r"^Q([1-9]\d*)\.\s+\S")
VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}

EXTENSIONS = [
    "admonition", "pymdownx.details", "pymdownx.superfences", "pymdownx.arithmatex",
    "pymdownx.tabbed", "tables", "attr_list", "md_in_html", "footnotes",
    "pymdownx.highlight", "pymdownx.tasklist",
]


@dataclass
class Block:
    kind: str
    title: str
    section: str
    parent: "Block | None"


class NotesHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []
        self.blocks: list[Block] = []
        self.section = ""
        self.heading = False
        self.title_block: Block | None = None
        self.open_elements: list[tuple[str, Block | None]] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        block = None
        if tag == "h2":
            self.heading = True
            self.section = ""
        if tag == "details" or (tag == "div" and "admonition" in classes):
            kind = next(iter(classes & (BLOCK_TYPES["!!!"] | BLOCK_TYPES["???"])), "")
            if kind:
                parent = next((item for _, item in reversed(self.open_elements) if item), None)
                block = Block(kind, "", self.section.strip(), parent)
                self.blocks.append(block)
        if tag == "summary" or (tag == "p" and "admonition-title" in classes):
            self.title_block = next((item for _, item in reversed(self.open_elements) if item), None)
        if tag not in VOID_ELEMENTS:
            self.open_elements.append((tag, block))
        for name in ("href", "src", "poster"):
            if attrs.get(name):
                self.links.append(attrs[name])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_ELEMENTS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "h2":
            self.heading = False
        if tag in {"summary", "p"}:
            self.title_block = None
        for index in range(len(self.open_elements) - 1, -1, -1):
            if self.open_elements[index][0] == tag:
                del self.open_elements[index:]
                break

    def handle_data(self, data):
        if self.heading:
            self.section += data
        if self.title_block:
            self.title_block.title += data


def markdown_lines(source: str) -> list[str]:
    """Mask fenced code and HTML comments while preserving source line numbers."""
    source = re.sub(r"<!--.*?-->", lambda match: "\n" * match[0].count("\n"), source, flags=re.S)
    lines = []
    fence = ""
    for line in source.splitlines():
        match = FENCE.match(line)
        if not fence and match:
            fence = match[1]
            lines.append("")
        elif fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
            lines.append("")
        else:
            lines.append(line)
    return lines


def check_table_widths(lines: list[str]) -> list[str]:
    """Catch cells silently discarded by Python-Markdown, including unescaped math bars."""
    errors = []
    processor = TableProcessor(markdown.Markdown().parser, {})
    for index, divider in enumerate(lines[1:], 1):
        if "|" not in divider or not re.fullmatch(r"[ |:\t-]+", divider):
            continue
        header = lines[index - 1].strip()
        if not processor.test(None, header + "\n" + divider.strip()):
            continue
        width = len(processor.separator)
        for pos in range(index + 1, len(lines)):
            row = lines[pos].strip()
            if not row or "|" not in row:
                break
            actual = len(processor._split_row(row))
            if actual != width:
                errors.append(f"第 {pos + 1} 行有 {actual} 个表格单元，表头有 {width} 个。请检查缺失的单元或公式中的竖线。")
    return errors


def check_chapter(path: Path, lines: list[str], parsed: NotesHTML) -> list[str]:
    errors = []
    headings = [(index, line[3:].strip()) for index, line in enumerate(lines) if line.startswith("## ")]
    names = [name for _, name in headings]
    required = REQUIRED_SECTIONS + (("往年真题",) if path.parent.name == "networks" else ())
    if not re.search(r"^# 第\d+(?:[–-]\d+)?[章讲]\s+\S", "\n".join(lines), re.M):
        errors.append("一级标题须用「第N章 章名」或「第N讲 讲名」")
    if not any(re.match(r'^<div class="chapter-meta">.+</div>$', line) for line in lines):
        errors.append('缺少 <div class="chapter-meta">')
    for heading in required:
        if names.count(heading) != 1:
            errors.append(f"须恰有一个「## {heading}」")
    if all(name in names for name in required):
        positions = [names.index(name) for name in required]
        if any(first >= second for first, second in zip(positions, positions[1:])):
            errors.append("本章导航、本章小结、自测题与往年真题的次序不符")
    if path.parent.name != "networks" and "往年真题" in names:
        errors.append("仅计算机网络章节设置「往年真题」")
    body_sections = 0
    for offset, (start, title) in enumerate(headings):
        if title in required or title == "相关工具":
            continue
        if not BODY_SECTION.match(title):
            errors.append(f"第 {start + 1} 行「{title}」缺少正文小节编号")
        body_sections += 1
        end = headings[offset + 1][0] if offset + 1 < len(headings) else len(lines)
        references = [SOURCE_MARKER.fullmatch(line.strip()) for line in lines[start + 1:end]]
        references = [match for match in references if match]
        book_references = [match for line in lines[start + 1:end] if (match := BOOK_MARKER.fullmatch(line.strip()))]
        if not references and not book_references:
            errors.append(f"第 {start + 1} 行「{title}」缺少规范的课件或教材出处")
        for chapter, first, last in (match.groups() for match in book_references):
            split = lambda number: tuple(map(int, number.split(".")))
            if split(first)[0] != int(chapter) or last and (split(last)[0] != int(chapter) or split(last) < split(first)):
                errors.append(f"第 {start + 1} 行「{title}」教材节号不匹配或倒置")
        for _, first, last in (match.groups() for match in references):
            if last and int(last) < int(first):
                errors.append(f"第 {start + 1} 行「{title}」课件页码倒置")
    if not body_sections:
        errors.append("缺少编号正文小节")

    return errors + check_questions(parsed, 8, 15)


def check_questions(parsed: NotesHTML, minimum: int, maximum: int) -> list[str]:
    errors = []
    questions = [block for block in parsed.blocks if block.kind == "question"]
    if not minimum <= len(questions) <= maximum:
        errors.append(f"自测题须有 {minimum}–{maximum} 道，实际渲染出 {len(questions)} 道")
    for number, question in enumerate(questions, 1):
        identifier = QUESTION.match(question.title)
        if not identifier or int(identifier[1]) != number:
            errors.append(f"自测题编号应为 Q{number}，实际为「{question.title}」")
        if question.parent or question.section != "自测题":
            errors.append(f"「{question.title}」须为「自测题」中的外层折叠块")
    return errors


def check_book_reading(lines: list[str], parsed: NotesHTML) -> list[str]:
    """Require sources for the body and exercises for each textbook supplement."""
    sections = [(index, line[3:].strip()) for index, line in enumerate(lines) if line.startswith("## ")]
    names = [name for _, name in sections]
    errors = []
    if not re.search(r"^# 第 [1-9]\d* 章补读｜\S", "\n".join(lines), re.M):
        errors.append("教材补读的一级标题须用「第 N 章补读｜主题」")
    if not any(re.fullmatch(r'<div class="chapter-meta">.+</div>', line) for line in lines):
        errors.append('教材补读缺少 <div class="chapter-meta">')
    if any(names.count(name) != 1 for name in REQUIRED_SECTIONS):
        errors.append("教材补读各须有一个「本章导航」「本章小结」和「自测题」")
    elif names[0] != REQUIRED_SECTIONS[0] or tuple(names[-2:]) != REQUIRED_SECTIONS[1:]:
        errors.append("教材补读须从本章导航开始，以本章小结、自测题收尾")
    body = [(start, end, name) for (start, name), (end, _) in zip(sections, [*sections[1:], (len(lines), "")])
            if name not in REQUIRED_SECTIONS]
    if not body:
        errors.append("教材补读缺少正文二级标题")
    for start, end, title in body:
        markers = [line.strip() for line in lines[start + 1:end]]
        if not any(
            BOOK_MARKER.fullmatch(line) or APPENDIX_MARKER.fullmatch(line)
            for line in markers
        ):
            errors.append(f"第 {start + 1} 行「{title}」缺少教材出处")
    examples = [block for block in parsed.blocks if block.kind == "example" and block.section not in REQUIRED_SECTIONS]
    if not 2 <= len(examples) <= 4:
        errors.append(f"教材补读正文须有 2–4 道例题，实际渲染出 {len(examples)} 道")
    return errors + check_questions(parsed, 4, 6)


def check_admonitions(lines: list[str], parsed: NotesHTML) -> list[str]:
    errors = []
    valid_markers = 0
    for index, line in enumerate(lines, 1):
        marker = MARKER.match(line)
        if not marker:
            continue
        indent, style, content = marker.groups()
        block = BLOCK.fullmatch(content)
        if not block or block[1] not in BLOCK_TYPES[style] or len(indent) % 4:
            errors.append(f"第 {index} 行的提示块标记或四空格缩进不符合规范")
        else:
            valid_markers += 1
    if valid_markers != len(parsed.blocks):
        errors.append(f"识别到 {valid_markers} 个提示块，实际渲染出 {len(parsed.blocks)} 个，请检查缩进")

    for block in parsed.blocks:
        if block.kind not in {"example", "question"}:
            continue
        solution_title = "解答" if block.kind == "example" else "答案"
        solutions = [
            item for item in parsed.blocks
            if item.parent is block and item.kind == "success" and item.title == solution_title
        ]
        if len(solutions) != 1:
            errors.append(f"「{block.title}」须恰有一个直接嵌套的折叠{solution_title}")
    return errors


def check_links(path: Path, parsed: NotesHTML) -> list[str]:
    errors = []
    for link in dict.fromkeys(parsed.links):
        try:
            url = urlsplit(link)
        except ValueError:
            errors.append(f"链接格式无效「{link}」")
            continue
        if url.scheme or url.netloc or not url.path:
            continue
        decoded = unquote(url.path)
        target = (DOCS / decoded.lstrip("/") if decoded.startswith("/") else path.parent / decoded).resolve()
        if not target.is_relative_to(DOCS):
            errors.append(f"链接超出站点目录「{link}」")
            continue
        if target.is_file():
            continue
        if target.suffix == ".html" and target.with_suffix(".md").is_file():
            continue
        if not (target / "index.md").is_file():
            errors.append(f"找不到本地链接或图片「{link}」")
    return errors


def main() -> int:
    files = sorted(DOCS.rglob("*.md"))
    if not files:
        print("docs/ 内没有 Markdown 页面。")
        return 1
    chapters = 0
    supplements = 0
    failures = 0
    for path in files:
        source = path.read_text(encoding="utf-8-sig")
        lines = markdown_lines(source)
        rendered = markdown.markdown(source, extensions=EXTENSIONS)
        parsed = NotesHTML()
        parsed.feed(rendered)
        parsed.close()

        errors = check_admonitions(lines, parsed) + check_links(path, parsed) + check_table_widths(lines)
        if path.parent.name in COURSES and CHAPTER_FILE.fullmatch(path.name):
            chapters += 1
            errors.extend(check_chapter(path, lines, parsed))
        elif path.parent.name == "architecture" and BOOK_READING.fullmatch(path.name):
            supplements += 1
            errors.extend(check_book_reading(lines, parsed))
        for error in errors:
            print(f"{path.relative_to(ROOT).as_posix()}｜{error}")
        failures += len(errors)

    print(f"结构检查｜{len(files)} 个页面，{chapters} 个章节，{supplements} 篇教材补读，{failures} 个错误")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
