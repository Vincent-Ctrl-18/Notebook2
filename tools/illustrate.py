"""Reproduce the small PDF figures used in one course, without publishing PDFs."""

import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import re

from PIL import Image
import pymupdf

from pdf_inputs import ROOT, workspace_path
from render_pages import CROP_MAX_WIDTH, parse_clip


def source_path(root: Path, pattern: str) -> Path:
    relative = Path(pattern)
    if relative.is_absolute() or ".." in relative.parts or relative.suffix.lower() != ".pdf":
        raise ValueError(f"需要相对资料目录的 PDF 文件名或模式 {pattern!r}")
    matches = [p.resolve() for p in root.glob(pattern) if p.is_file()]
    if len(matches) != 1 or not matches[0].is_relative_to(root):
        raise ValueError(f"在资料目录内应恰好匹配一份文件 {pattern!r}，匹配到 {len(matches)} 份")
    return matches[0]


def extract(page, coords, width):
    rect = pymupdf.Rect(parse_clip(",".join(map(str, coords))))
    if not page.rect.contains(rect):
        raise ValueError(f"{rect} 超出页面 {page.rect}")
    if not isinstance(width, int) or not 1 <= width <= CROP_MAX_WIDTH:
        raise ValueError(f"图片宽度须在 1 到 {CROP_MAX_WIDTH} 之间")
    height = round(width * rect.height / rect.width)
    if not 1 <= height <= 4096:
        raise ValueError(f"请检查 {rect} 的长宽比")
    # Render fine arrows and small glyphs at twice the final resolution.
    scale = 2 * width / rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=rect,
                          colorspace=pymupdf.csRGB, alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return image.resize((width, height), Image.Resampling.LANCZOS)


def run(course, root, only, check):
    manifest = ROOT / "tools" / "illustrations" / f"{course}.json"
    items = json.loads(manifest.read_text(encoding="utf-8-sig"))
    names = {item["file"] for item in items}
    if len(names) != len(items) or any(not re.fullmatch(r"[a-z0-9_-]+\.webp", n) for n in names):
        raise ValueError("图片文件名必须唯一，并使用小写字母、数字、短横线或下划线及 .webp 后缀")
    if only and not set(only) <= names:
        raise ValueError(f"清单中没有 {sorted(set(only) - names)}")
    docs = {}
    with ExitStack() as stack:
        for item in items:
            filename = item["file"]
            if only and filename not in only:
                continue
            source = source_path(root, item["pdf"])
            if source not in docs:
                docs[source] = stack.enter_context(pymupdf.open(source))
            number = item["page"]
            if not isinstance(number, int) or not 1 <= number <= len(docs[source]):
                raise ValueError(f"{filename} 的 PDF 物理页码有误")
            image = extract(docs[source][number - 1], item["clip"], item.get("width", CROP_MAX_WIDTH))
            target = workspace_path(Path("docs/assets/slides") / course / filename)
            if check:
                with Image.open(target) as saved:
                    if saved.size != image.size or saved.convert("RGB").tobytes() != image.tobytes():
                        raise ValueError(f"{filename} 和 PDF 中的图不一致")
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                image.save(target, format="WEBP", lossless=True, method=5)
            print(f'{filename}  width="{image.width}" height="{image.height}"  '
                  f'{source.name} p.{number}')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course", choices=["networks", "compilers", "databases", "ml"])
    parser.add_argument("--root", type=Path, default=Path("D:/大学/大三上"), help="PDF 资料目录")
    parser.add_argument("--only", nargs="+", help="仅渲染指定的 .webp 文件")
    parser.add_argument("--check", action="store_true", help="核对所选图的像素，不写文件")
    args = parser.parse_args()
    try:
        run(args.course, args.root.resolve(), args.only, args.check)
    except (OSError, ValueError, RuntimeError, argparse.ArgumentTypeError) as exc:
        parser.exit(1, f"渲染失败：{exc}\n")
