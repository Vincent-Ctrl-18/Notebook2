"""Check links to headings and detect unparsed markup in rendered notes."""

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from check_notes import VOID_ELEMENTS
from check_illustrations import check_illustrations
from pdf_inputs import ROOT

RAW_MARKUP = re.compile(r"\\[()\[\]]|\$\$|\*\*\S[^\n*]*?\*\*|(?<!\x60)\x60[^\x60\n]+\x60(?!\x60)")


class Page(HTMLParser):
    def __init__(self, html: str):
        super().__init__()
        self.ids = set()
        self.links = []
        self.raw_markup = []
        self.illustrations = []
        self.source_figure = None
        self.elements = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "figure" and "source-figure" in attrs.get("class", "").split():
            self.source_figure = (attrs, {}, [])
            self.illustrations.append(self.source_figure)
        if tag == "img" and self.source_figure:
            self.source_figure[1].update(attrs)
        if identifier := attrs.get("id"):
            self.ids.add(identifier)
        if tag == "a" and (href := attrs.get("href")):
            self.links.append((self.getpos()[0], href))
        if tag not in VOID_ELEMENTS:
            classes = set(attrs.get("class", "").split())
            article = tag == "article" and "md-typeset" in classes
            literal = tag in {"code", "pre", "script", "style", "kbd", "samp"} or "arithmatex" in classes
            self.elements.append((tag, article, literal))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "figure":
            self.source_figure = None
        for index in range(len(self.elements) - 1, -1, -1):
            if self.elements[index][0] == tag:
                del self.elements[index:]
                break

    def handle_data(self, data):
        if self.source_figure and any(tag == "figcaption" for tag, _, _ in self.elements):
            self.source_figure[2].append(data)
        if not any(article for _, article, _ in self.elements):
            return
        if any(literal for _, _, literal in self.elements):
            return
        if match := RAW_MARKUP.search(data):
            line = self.getpos()[0] + data[:match.start()].count("\n")
            excerpt = data[max(0, match.start() - 18):match.end() + 18].strip()
            self.raw_markup.append((line, excerpt))


def main(site: Path) -> int:
    site = site.resolve()
    pages = {
        path: Page(path.read_text(encoding="utf-8"))
        for path in sorted(site.rglob("*.html"))
    }
    errors = check_illustrations(site, pages)
    anchors = 0
    for path, page in pages.items():
        rel = path.relative_to(site).as_posix()
        for line, excerpt in page.raw_markup:
            print(f"{rel}:{line}｜疑似未渲染的标记 {excerpt!r}")
            errors += 1
        for line, href in page.links:
            url = urlsplit(href)
            if not url.fragment or url.scheme or url.netloc:
                continue
            fragment = unquote(url.fragment)
            target = path
            if url.path:
                decoded = unquote(url.path)
                target = (site / decoded.lstrip("/") if decoded.startswith("/") else path.parent / decoded).resolve()
                if target.is_dir():
                    target = target / "index.html"
            if target.suffix != ".html":
                continue
            anchors += 1
            if target not in pages or fragment not in pages[target].ids:
                print(f"{rel}:{line}｜找不到本地锚点 {href!r}")
                errors += 1
    print(f"HTML 检查｜{len(pages)} 个页面，{anchors} 个本地锚点链接，{errors} 个错误")
    return int(not pages or errors > 0)


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site"))
