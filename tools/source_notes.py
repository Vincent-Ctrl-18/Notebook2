"""Render each chapter's source markers as local superscript links."""
from html import escape, unescape
from itertools import count
from pathlib import PurePosixPath
import re


CHAPTER = re.compile(r"ch\d{2}(?:[a-z]|-\d{2})?-.+\.md")
BOOK_READING = re.compile(r"book\d{2}-.+\.md")
META = re.compile(r'(<div class="chapter-meta">)(.*?)(</div>)')
REFERENCE = re.compile(r'<p class="src">([^<\n]+)</p>')


def on_page_content(html, page, **_):
    chapter = PurePosixPath(page.file.src_uri)
    reading = chapter.parent.name == "architecture" and BOOK_READING.fullmatch(chapter.name)
    if not CHAPTER.fullmatch(chapter.name) and not reading:
        return html

    html = html.replace(">拓展（非课件）<", ">拓展阅读<")
    # Python-Markdown can wrap raw block HTML inside an admonition in an
    # extra paragraph. A figure must be a sibling of a paragraph in HTML.
    html = re.sub(r'(?s)<p>(<figure\b(?:(?!</figure>).)*</figure>)</p>', r'\1', html)
    prefix = f"sources.html#{chapter.stem}"
    numbers = count(1)

    def footnote(match):
        number = next(numbers)
        label = escape(unescape(match[1]), quote=True)
        return (
            f'<div class="source-note"><sup class="source-ref">'
            f'<a href="{prefix}-r{number}">{label}</a></sup></div>'
        )

    return REFERENCE.sub(footnote, META.sub(
        rf'\1\2 <sup class="source-ref source-ref--chapter">'
        rf'<a href="{prefix}" aria-label="本页参考资料">[资料]</a></sup>\3',
        html,
        count=1,
    ))
