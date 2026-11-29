"""Check built content for CDN URLs and remote asset references."""

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from pdf_inputs import ROOT

URL = re.compile(r"(?:https?://|(?<!:)//)[a-z0-9][a-z0-9.-]*(?::[0-9]+)?", re.I)
CDN = re.compile(r"unpkg|jsdelivr|cdnjs|googleapis|cloudflare", re.I)
CSS_URL = re.compile(r"""url\(\s*['"]?((?:https?:)?//[^\s'")]+)""", re.I)
CSS_IMPORT = re.compile(r"""@import\s*['"]((?:https?:)?//[^\s'"]+)""", re.I)
TEXT_SUFFIXES = {
    ".html", ".htm", ".xhtml", ".css", ".js", ".mjs", ".map", ".json", ".svg",
    ".xml", ".txt", ".md", ".webmanifest", ".yaml", ".yml", ".csv", ".tsv",
}
LOAD_TAGS = {
    "audio": {"src"},
    "embed": {"src"},
    "iframe": {"src"},
    "image": {"href", "xlink:href"},
    "img": {"src", "srcset"},
    "input": {"src"},
    "link": {"href"},
    "object": {"data"},
    "script": {"src"},
    "source": {"src", "srcset"},
    "track": {"src"},
    "use": {"href", "xlink:href"},
    "video": {"src", "poster"},
}


class AssetLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.remote: set[str] = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") in {"canonical", "alternate"}:
            return
        for name in LOAD_TAGS.get(tag, set()) & attributes.keys():
            value = attributes[name] or ""
            candidates = value.split(",") if name == "srcset" else [value]
            for candidate in candidates:
                if URL.match(candidate.lstrip()):
                    self.remote.add(candidate.strip())
        if attributes.get("style"):
            self.remote.update(CSS_URL.findall(attributes["style"]))


def scan(path: Path) -> set[str]:
    source = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() in {".js", ".mjs", ".json", ".map"}:
        source = source.replace(r"\/", "/").replace(r"\u002f", "/")
    findings = {
        match[0] for match in URL.finditer(source)
        if CDN.search(urlsplit(match[0]).hostname or "")
    }
    if path.suffix.lower() in {".html", ".htm", ".xhtml", ".svg"}:
        links = AssetLinks()
        links.feed(source)
        links.close()
        findings.update(links.remote)
    if path.suffix.lower() in {".css", ".html", ".htm", ".xhtml", ".svg"}:
        findings.update(CSS_URL.findall(source))
        findings.update(CSS_IMPORT.findall(source))
    return findings


def main(site: Path) -> int:
    scanned = 0
    failures = 0
    for path in sorted(site.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        scanned += 1
        findings = scan(path)
        if findings:
            failures += len(findings)
            for finding in sorted(findings):
                print(f"{path.relative_to(site).as_posix()}｜远程引用 {finding}")
    print(f"离线资源检查｜{scanned} 个文本文件，{failures} 个远程引用")
    return int(not scanned or failures > 0)


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site"))
