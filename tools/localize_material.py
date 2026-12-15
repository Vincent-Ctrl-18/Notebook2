from pathlib import Path, PurePosixPath

from mkdocs.structure.files import InclusionLevel


FALLBACKS = {
    "https://unpkg.com/resize-observer-polyfill": "../vendor/resize-observer/ResizeObserver.global.js",
    "https://unpkg.com/mermaid@11/dist/mermaid.min.js": "../vendor/mermaid/mermaid.min.js",
}


def localize_search(content: str) -> str:
    """Adapt the pinned Material 9.8.2 search worker for Chinese course terms."""
    # Material's Han segmenter can drop the final character (基数 becomes
    # 基*) or emit overlapping fragments. Keep the original phrase available
    # so results can be narrowed before Material extracts its snippets.
    changes = [
        ('[...fe(s,this.index.invertedIndex)].join("* ")',
         'courseTerms(s,this.index.invertedIndex)'),
        ("search(e){if(e=e.replace", "search(e){const phrase=e.trim();if(e=e.replace"),
        ("this.index.search(e).reduce", "courseMatches(this.index.search(e),this.map,phrase).reduce"),
    ]
    for original, revised in changes:
        if content.count(original) != 1:
            raise ValueError("Material 搜索脚本的实现已变化，请复核中文分词并运行 tools/check_search.mjs")
        content = content.replace(original, revised)
    helper = Path(__file__).with_name("course_search.js").read_text(encoding="utf-8")
    return content.partition("\n//# sourceMappingURL=")[0] + "\n" + helper


def on_files(files, **_):
    """Use the same local assets and term matching on disk and on Pages."""
    for file in files:
        path = PurePosixPath(file.src_uri)
        if path.parent.as_posix() == "assets/javascripts/workers" and path.name.startswith("search."):
            if path.suffix == ".map":
                file.inclusion = InclusionLevel.EXCLUDED
            elif path.suffix == ".js":
                file.content_string = localize_search(file.content_string)
            continue
        if path.parent.as_posix() != "assets/javascripts" or not path.name.startswith("bundle."):
            continue
        if path.suffix == ".map":
            # The rewritten bundle no longer matches the upstream source map.
            file.inclusion = InclusionLevel.EXCLUDED
        elif path.suffix == ".js":
            content = file.content_string
            # Material watches keyup and focus. IME commits, mobile keyboards
            # and mouse paste can update the input without a keyup event.
            # Its distinctUntilChanged already deduplicates identical values.
            content = content.replace(
                'h(e,"keyup"),o).pipe(m(()=>e.value)',
                'h(e,"keyup"),h(e,"input"),o).pipe(m(()=>e.value)'
            )
            for remote, local in FALLBACKS.items():
                content = content.replace(
                    f'"{remote}"', f'new URL("{local}", __notesMaterialAssetBase).href'
                )
            content = content.partition("\n//# sourceMappingURL=")[0]
            file.content_string = (
                'const __notesMaterialAssetBase = new URL(".", document.currentScript.src);\n'
                + content
            )
    return files
