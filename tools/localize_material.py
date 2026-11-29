from pathlib import PurePosixPath

from mkdocs.structure.files import InclusionLevel


FALLBACKS = {
    "https://unpkg.com/resize-observer-polyfill": "../vendor/resize-observer/ResizeObserver.global.js",
    "https://unpkg.com/mermaid@11/dist/mermaid.min.js": "../vendor/mermaid/mermaid.min.js",
}


def on_files(files, **_):
    """Bind Material's optional fallbacks to the vendored scripts in this build."""
    for file in files:
        path = PurePosixPath(file.src_uri)
        if path.parent.as_posix() != "assets/javascripts" or not path.name.startswith("bundle."):
            continue
        if path.suffix == ".map":
            # The rewritten bundle no longer matches the upstream source map.
            file.inclusion = InclusionLevel.EXCLUDED
        elif path.suffix == ".js":
            content = file.content_string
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
