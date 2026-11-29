"""Transcribe PDF pages or rendered pNNN.png images with local RapidOCR."""

import argparse
import re
from pathlib import Path

import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR

from pdf_inputs import course_directory, page_numbers, workspace_path, write_utf8

PAGE_FILENAME = re.compile(r"p(\d+)\.(?:png|jpe?g|webp)", re.IGNORECASE)


def image_paths(directory: Path) -> dict[int, Path]:
    images = {}
    for path in directory.iterdir():
        match = PAGE_FILENAME.fullmatch(path.name)
        if path.is_file() and match:
            number = int(match[1])
            if number < 1 or number in images:
                raise ValueError(f"页图编号无效或重复：{path.name}")
            images[number] = path
    if not images:
        raise ValueError(f"找不到 pNNN.png 等编号页图：{directory}")
    return images


def ocr_page(ocr: RapidOCR, source: str | np.ndarray, number: int) -> str:
    result, _elapsed = ocr(source)
    lines = [f"<!-- p.{number} -->", ""]
    if result:
        lines.extend(text for _box, text, _score in result)
    else:
        lines.append("（OCR 未识别到文字，须查看页图）")
    return "\n".join(lines) + "\n"


def page_images(source: Path, selection: str | None, dpi: int):
    if source.is_dir():
        images = image_paths(source)
        for number in page_numbers(selection, sorted(images)):
            yield number, str(images[number])
        return

    with pymupdf.open(source) as document:
        for number in page_numbers(selection, range(1, document.page_count + 1)):
            pixmap = document[number - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB)
            rgb = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(pixmap.height, pixmap.width, 3)
            yield number, np.ascontiguousarray(rgb[:, :, ::-1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course")
    parser.add_argument("source", type=Path, help="PDF 或含 pNNN.png 的目录")
    parser.add_argument("pages", nargs="?", help="从 1 开始，如 1-8,12；省略时识别全部")
    parser.add_argument("--dpi", type=int, default=150)
    parser.add_argument("--threads", type=int, default=2, help="每个 OCR 会话的线程数")
    parser.add_argument("--out", type=Path, help="替换默认输出 work/ocr/<course>/<文件名>.md")
    parser.add_argument("--progress", action="store_true", help="每完成一页输出一行状态")
    args = parser.parse_args()
    if args.dpi < 1 or args.threads < 1:
        parser.error("--dpi 和 --threads 必须为正整数")

    try:
        filename = args.source.name if args.source.is_dir() else args.source.stem
        output = workspace_path(args.out or course_directory("ocr", args.course) / f"{filename}.md")
        if output.suffix.lower() != ".md":
            raise ValueError("OCR 输出文件须使用 .md 扩展名。")
        ocr = RapidOCR(intra_op_num_threads=args.threads, inter_op_num_threads=1)
        sections = [
            f"# {args.source.name} OCR",
            "",
            "自动识别底稿。题号、分值、图表、数学符号和水印须对照页图校对。",
            "",
        ]
        for number, image in page_images(args.source, args.pages, args.dpi):
            sections.append(ocr_page(ocr, image, number))
            if args.progress:
                print(f"{args.source.name} p.{number}", flush=True)
        write_utf8(output, "\n".join(sections))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"OCR 失败：{error}\n")
    print(f"{args.source.name}｜识别 {len(sections) - 4} 页 → {output}")


if __name__ == "__main__":
    main()
