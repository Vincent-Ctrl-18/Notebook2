"""Shared page selection and workspace paths for the PDF tools."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def workspace_path(path: Path) -> Path:
    """Resolve a tool output inside this checkout."""
    target = (ROOT / path).resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError(f"输出路径必须位于项目根目录内：{target}")
    return target


def course_directory(kind: str, course: str) -> Path:
    course_path = Path(course)
    if course in {"", ".", ".."} or course_path.name != course:
        raise ValueError(f"课程目录名无效：{course}")
    return workspace_path(Path("work", kind, course))


def page_numbers(selection: str | None, available: range | list[int]) -> list[int]:
    if not selection:
        return list(available)

    allowed = set(available)
    selected = set()
    for part in selection.split(","):
        bounds = part.strip().split("-")
        if len(bounds) not in {1, 2} or any(not bound.strip().isdigit() for bound in bounds):
            raise ValueError(f"页码格式无效：{part}。示例：1-4,7")
        start, end = int(bounds[0]), int(bounds[-1])
        if start > end or start not in allowed or end not in allowed:
            raise ValueError(f"页码范围越界：{part}")
        pages = set(range(start, end + 1))
        if not pages <= allowed:
            missing = ", ".join(map(str, sorted(pages - allowed)))
            raise ValueError(f"缺少所选页面：{missing}")
        selected.update(pages)
    return sorted(selected)


def write_utf8(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
