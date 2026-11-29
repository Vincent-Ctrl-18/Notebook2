"""Render PDF pages to 150 dpi PNG, or clip one region to WebP."""

import argparse
from math import isfinite
from pathlib import Path

from PIL import Image
import pymupdf

from pdf_inputs import course_directory, page_numbers, workspace_path

CROP_MAX_WIDTH = 1000


def parse_clip(value: str) -> tuple[float, float, float, float]:
    try:
        coordinates = tuple(float(part) for part in value.split(","))
    except ValueError:
        coordinates = ()
    if len(coordinates) != 4 or not all(isfinite(part) for part in coordinates):
        raise argparse.ArgumentTypeError("裁剪位置应为 x0,y0,x1,y1，单位为 PDF 点")
    x0, y0, x1, y1 = coordinates
    if x0 < 0 or y0 < 0 or x1 <= x0 or y1 <= y0:
        raise argparse.ArgumentTypeError("裁剪区域必须满足 0 ≤ x0 < x1、0 ≤ y0 < y1")
    return x0, y0, x1, y1


def render(pdf: Path, selection: str | None, output_dir: Path, dpi: int,
           clip: tuple[float, float, float, float] | None, output: Path | None) -> None:
    with pymupdf.open(pdf) as document:
        pages = page_numbers(selection, range(1, document.page_count + 1))
        if clip:
            if len(pages) != 1:
                raise ValueError("裁剪时必须指定一页。")
            page = document[pages[0] - 1]
            rect = pymupdf.Rect(clip)
            if not page.rect.contains(rect):
                raise ValueError(f"裁剪区域超出页面边界 {page.rect}。")
            pixmap = page.get_pixmap(dpi=dpi, clip=rect, colorspace=pymupdf.csRGB)
            image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
            if image.width > CROP_MAX_WIDTH:
                height = max(1, round(image.height * CROP_MAX_WIDTH / image.width))
                image = image.resize((CROP_MAX_WIDTH, height), Image.Resampling.LANCZOS)
            output.parent.mkdir(parents=True, exist_ok=True)
            image.save(output, format="WEBP", quality=88)
        else:
            output_dir.mkdir(parents=True, exist_ok=True)
            for number in pages:
                target = workspace_path(output_dir / f"p{number:03}.png")
                document[number - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB).save(target)

    print(f"{pdf.name}｜渲染 {len(pages)} 页 → {output or output_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("pages", nargs="?", help="从 1 开始，如 1-8,12；省略时渲染全部")
    parser.add_argument("--dpi", type=int, default=150)
    parser.add_argument("--clip", type=parse_clip, metavar="X0,Y0,X1,Y1")
    parser.add_argument("--out", type=Path, help="单页裁剪输出 .webp 文件")
    args = parser.parse_args()
    if args.dpi < 1:
        parser.error("--dpi 必须为正整数")
    if bool(args.clip) != bool(args.out):
        parser.error("--clip 和 --out 必须同时使用")
    if args.out and args.out.suffix.lower() != ".webp":
        parser.error("--out 的扩展名须为 .webp")

    try:
        output_dir = course_directory("pages", args.course) / args.pdf.stem
        output = workspace_path(args.out) if args.out else None
        render(args.pdf, args.pages, workspace_path(output_dir), args.dpi, args.clip, output)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"渲染失败：{error}\n")


if __name__ == "__main__":
    main()
