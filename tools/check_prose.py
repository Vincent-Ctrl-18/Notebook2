"""Report mechanically detectable reading problems in the course notes."""

from bisect import bisect_right
from collections import Counter
from pathlib import Path
import re
import sys

from check_notes import BOOK_READING, CHAPTER_FILE, COURSES, DOCS, markdown_lines


ERRORS = {
    "机械批注标题": r"\*\*(?:公式旁?|表旁|推导|读图)批注[。．：:]?\*\*",
    "编写用语": r"主样本|课件计账|记账口径|目标来自本节|课件主图",
    "生硬句式": r"用这里给出的|候选们|邻近观察是可能的",
    "悬空课件旁白": r"投影片|排版重复|课件表头|课件演示时|课件把第一条条件印为|同页上面的|WHERE\s*\.T\.",
    "正文外链": r"https?://",
    "表格首列为空": r"^\s*\|\s*\|\s*[^|\s]",
    "例题缺少主题": r'^\s*!!! example "例题 \d+\.\d+[a-z]?"\s*$',
    "直角引号": r"[「」]",
}
ENGLISH = re.compile(r"（[A-Za-z][^（）\n]*）")
BLOCK = re.compile(r"^( *)!!!\s")
HEADING = re.compile(r"^#{1,2}\s")
ILLUSTRATION = re.compile(r"[`~]{3,}mermaid|<svg\b|<figure\b|!\[")
FIGURE_REFERENCE = re.compile(r"下图|上图|画出.{0,8}情形|从图直接看出")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")
ENGLISH_NAME = re.compile(r"(?<=[\u3400-\u9fff])(?:\*\*)?[ \t]*[（(]([A-Za-z][A-Za-z0-9 &'’/.,:–+\-]*?)[）)]")
MATH = re.compile(
    r"(?<!\\)(?:\$\$(?!\$)(.*?)\$\$|\\\[(.*?)\\\]|\\\((.*?)\\\)|"
    r"\$(?![\s$])([^$\n]*?\S|\S)(?<!\\)\$(?!\$))",
    re.S,
)
TEXT_MACRO = re.compile(r"\\(?:text|mathrm|operatorname)\s*\{")
BARE_FUNCTION = re.compile(
    r"(?<![\\A-Za-z])(?:log_(?:2|10)(?!\d)|(?:ln|sin|cos|exp|min|max|gcd)(?![A-Za-z0-9]))"
)
BLANK_RUN = re.compile(r"\n{3,}")


def english_names(line):
    """Compare expanded names and ignore isolated acronyms and variable names."""
    line = line.translate(str.maketrans({"，": ",", "、": ","}))
    for match in ENGLISH_NAME.finditer(line):
        parts = [part.strip() for part in match[1].split(",")]
        name = " ".join(part for part in parts if not re.fullmatch(r"[A-Z0-9/&-]+", part))
        if len(name) >= 3 and re.search(r"[a-z]", name):
            yield " ".join(name.split())


def without_math_text(formula):
    """Mask complete styled text arguments, including any nested braces."""
    result = list(formula)
    for match in TEXT_MACRO.finditer(formula):
        level = 1
        for end in range(match.end(), len(formula)):
            if end and formula[end - 1] != "\\":
                level += (formula[end] == "{") - (formula[end] == "}")
            if level == 0:
                for index in range(match.start(), end + 1):
                    if result[index] != "\n":
                        result[index] = " "
                break
    return "".join(result)


def paragraphs(lines):
    """Keep separate paragraphs separate even when an admonition starts without a blank."""
    start = 0
    words = []
    for index, line in enumerate([*lines, ""]):
        prose = line.strip()
        if not prose or prose.startswith(("#", "|", "<", "!", "?", "- ")):
            if words:
                yield start, " ".join(words)
                words = []
        else:
            if not words:
                start = index
            words.append(prose)


def find_issues(source, chapter):
    original = source.splitlines()
    lines = markdown_lines(source)
    stack_start = None
    stack_size = 0
    previous_indent = None
    latest_name = {}
    for index, line in enumerate(lines):
        for label, pattern in ERRORS.items():
            if label == "正文外链" and not chapter:
                continue
            if re.search(pattern, line):
                yield "Error", index, label

        for name in english_names(INLINE_CODE.sub("", line)):
            if name in latest_name and index - latest_name[name] <= 15:
                yield "Error", index, f"相邻重复英文首引（{name}，前见第 {latest_name[name] + 1} 行）"
            latest_name[name] = index

        block = BLOCK.match(line)
        if block:
            indent = len(block[1])
            if previous_indent != indent:
                stack_start, stack_size = index, 1
            else:
                stack_size += 1
                if stack_size == 3:
                    yield "Warning", stack_start, "连续三个提示框，核对是否缺少正文衔接"
            previous_indent = indent
        elif line.strip() and (HEADING.match(line) or len(line) == len(line.lstrip())):
            previous_indent = None

        if FIGURE_REFERENCE.search(INLINE_CODE.sub("", line)) and not line.lstrip().startswith(("#", "!", "???")):
            nearby = "\n".join(original[max(0, index - 20):index + 21])
            if not ILLUSTRATION.search(nearby):
                yield "Warning", index, "图示措辞与附近插图相距超过 20 行"

    for index, paragraph in paragraphs(lines):
        if len(paragraph) >= 100 and len(ENGLISH.findall(paragraph)) > 4:
            yield "Warning", index, "同一自然段英文括注超过四处"

    prose = "\n".join(INLINE_CODE.sub(lambda match: " " * len(match[0]), line) for line in lines)
    line_breaks = [match.start() for match in re.finditer("\n", prose)]
    for match in MATH.finditer(prose):
        group = match.lastindex
        for bare in BARE_FUNCTION.finditer(without_math_text(match[group])):
            index = bisect_right(line_breaks, match.start(group) + bare.start())
            yield "Error", index, f"公式函数名缺少反斜杠（{bare[0]}）"
    for match in BLANK_RUN.finditer(source):
        yield "Warning", source.count("\n", 0, match.start()), "连续空行"


def main(paths):
    selected = [Path(path) for path in paths] if paths else [
        path for course in sorted(COURSES) for path in sorted((DOCS / course).glob("*.md"))
    ]
    counts = Counter()
    for path in selected:
        if path.name in {"sources.md", "exam-analysis.md"}:
            continue
        counts["文件"] += 1
        chapter = bool(CHAPTER_FILE.fullmatch(path.name) or BOOK_READING.fullmatch(path.name))
        relative = path.resolve().relative_to(DOCS.parent)
        issues = sorted(find_issues(path.read_text(encoding="utf-8-sig"), chapter), key=lambda issue: issue[1])
        for level, index, label in issues:
            counts[level] += 1
            print(f"{relative}:{index + 1} {level} {label}")
    print(f"文风检查｜{counts['文件']} 个页面，{counts['Error']} Error，{counts['Warning']} Warning")
    return int(bool(counts["Error"]) or not counts["文件"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
