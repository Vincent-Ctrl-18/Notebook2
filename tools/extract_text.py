"""Extract page-aligned text and counts from read-only course PDFs."""

import argparse
import json
from pathlib import Path

import pymupdf

from pdf_inputs import ROOT, course_directory, workspace_path, write_utf8

IMAGE_PAGE_THRESHOLD = 40


def extract(pdf: Path, output: Path) -> dict:
    sections = [f"# {pdf.name}", ""]
    pages = []
    with pymupdf.open(pdf) as document:
        for page in document:
            number = page.number + 1
            text = page.get_text("text", sort=True).strip()
            count = sum(not character.isspace() for character in text)
            image_page = count < IMAGE_PAGE_THRESHOLD
            label = "图片页/扫描页" if image_page else "文字页"
            sections.extend((
                f"<!-- p.{number} -->",
                f"<!-- 字符数：{count}｜{label} -->",
                "",
                text,
                "",
            ))
            pages.append({"number": number, "characters": count, "image_page": image_page})

    write_utf8(output, "\n".join(sections))
    image_pages = sum(page["image_page"] for page in pages)
    return {
        "pdf": pdf.name,
        "output": output.relative_to(ROOT).as_posix(),
        "page_count": len(pages),
        "text_pages": len(pages) - image_pages,
        "image_pages": image_pages,
        "pages": pages,
    }


def resolve_pdfs(inputs: list[Path]) -> list[Path]:
    pdfs = []
    for path in inputs:
        if path.is_dir():
            matches = sorted(
                item for item in path.iterdir()
                if item.is_file() and item.suffix.lower() == ".pdf"
            )
            if not matches:
                raise ValueError(f"目录中没有 PDF：{path}")
            pdfs.extend(matches)
        elif path.suffix.lower() == ".pdf" and path.is_file():
            pdfs.append(path)
        else:
            raise ValueError(f"找不到 PDF 或目录：{path}")
    return list(dict.fromkeys(pdf.resolve() for pdf in pdfs))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course")
    parser.add_argument("inputs", metavar="PDF或目录", type=Path, nargs="+")
    parser.add_argument("--group", type=Path, help="课程目录内的子组")
    parser.add_argument("--out-dir", type=Path, help="替换默认输出目录")
    parser.add_argument("--json", action="store_true", help="在 stdout 返回逐页统计 JSON")
    args = parser.parse_args()

    try:
        output_dir = workspace_path(args.out_dir) if args.out_dir else course_directory("text", args.course)
        if args.group:
            group = workspace_path(output_dir / args.group)
            if not group.is_relative_to(output_dir):
                raise ValueError(f"子组须在输出目录内：{args.group}")
            output_dir = group
        pdfs = resolve_pdfs(args.inputs)
        targets = [workspace_path(output_dir / f"{pdf.stem}.md") for pdf in pdfs]
        if len({str(path).casefold() for path in targets}) != len(targets):
            raise ValueError("PDF 文件名重复，请用 --group 分次提取。")
        manifest = [extract(pdf, target) for pdf, target in zip(pdfs, targets)]
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"提取失败：{error}\n")

    if args.json:
        print(json.dumps(manifest, ensure_ascii=False))
        return
    for item in manifest:
        print(
            f"{item['pdf']} → {item['output']}｜{item['page_count']} 页｜"
            f"文字 {item['text_pages']} 页｜图片/扫描 {item['image_pages']} 页"
        )


if __name__ == "__main__":
    main()
