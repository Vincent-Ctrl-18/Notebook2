"""Validate published PDF crops without installing a PDF engine on Pages."""

from collections import Counter
import json
from pathlib import Path
import re

from pdf_inputs import ROOT


def dimensions(path: Path):
    """Our generator writes a single lossless VP8L image with no EXIF."""
    with path.open("rb") as image:
        header = image.read(25)
    if header[:4] != b"RIFF" or header[8:16] != b"WEBPVP8L" or header[20:21] != b"\x2f":
        raise ValueError("不是单帧无损 WebP 文件")
    if int.from_bytes(header[4:8], "little") + 8 != path.stat().st_size:
        raise ValueError("WebP 文件大小不符")
    packed = int.from_bytes(header[21:25], "little")
    return 1 + (packed & 0x3fff), 1 + ((packed >> 14) & 0x3fff)


def check_illustrations(site: Path, pages):
    expected, seen, problems = {}, Counter(), []
    indexes = {
        path.parent: {href for _, href in page.links}
        for path, page in pages.items() if path.name == "sources.html"
    }
    for manifest in (ROOT / "tools/illustrations").glob("*.json"):
        for item in json.loads(manifest.read_text(encoding="utf-8-sig")):
            asset = Path("assets/slides") / manifest.stem / item["file"]
            if asset in expected:
                problems.append(f"{asset} 在清单中重复")
            expected[asset] = item
    for path, page in pages.items():
        rel = path.relative_to(site)
        if len(page.illustrations) > 15:
            problems.append(f"{rel} 的课件和教材截图超过 15 张")
        for figure, image, text in page.illustrations:
            asset = (path.parent / image.get("src", "")).resolve()
            name = asset.relative_to(site) if asset.is_relative_to(site) else asset
            item = expected.get(name)
            if not item:
                problems.append(f"{rel} 的原图不在清单内 {name}")
                continue
            seen[name] += 1
            if not figure.get("id") or not figure.get("data-figure-title", "").strip():
                problems.append(f"{rel} 的 {name} 缺少图锚点或目录标题")
            elif f"{path.name}#{figure['id']}" not in indexes.get(path.parent, set()):
                problems.append(f"{rel} 的 {name} 缺少从参考资料页返回原图的链接")
            if not image.get("alt", "").strip() or image.get("loading") != "lazy":
                problems.append(f"{rel} 的 {name} 缺少替代说明或延迟加载")
            caption = "".join(text)
            source = r"课件\s*ch\d+[a-z]?\s*p\.\s*" if "/" in item["pdf"] else r"PDF\s*(?:第\s*|p\.\s*)"
            if not re.search(source + str(item["page"]) + r"(?!\d)", caption):
                problems.append(f"{rel} 的 {name} 应注明 PDF 第 {item['page']} 页，当前图注为 {caption}")
            try:
                w, h = dimensions(asset)
                if w > 1000 or w != item.get("width", 1000) or (str(w), str(h)) != (image.get("width"), image.get("height")):
                    problems.append(f"{rel} 的 {name} 图像尺寸 {w}×{h} 与清单或网页不一致")
            except (ValueError, OSError) as error:
                problems.append(f"{name} {error}")

    for asset in sorted(set(expected) - set(seen)):
        problems.append(f"清单中的原图未在章节中引用 {asset}")
    for asset in (site / "assets/slides").rglob("*.webp"):
        if asset.relative_to(site) not in expected:
            problems.append(f"站点中有未登记的原图 {asset.relative_to(site)}")
    for message in problems:
        print(message)
    print(f"原图检查｜{len(seen)} 个文件，{seen.total()} 处图注，{len(problems)} 个错误")
    return len(problems)
