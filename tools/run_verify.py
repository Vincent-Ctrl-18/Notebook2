"""Run all chapter, supplement, and mock-exam verification scripts."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    files = sorted((ROOT / "verify").glob("*/*.py"))
    failed = []
    for path in files:
        result = subprocess.run([sys.executable, "-X", "utf8", str(path)], cwd=ROOT, capture_output=True,
                                encoding="utf-8")
        if result.returncode:
            failed.append(path.relative_to(ROOT).as_posix())
            print(f"{failed[-1]}｜退出码 {result.returncode}", file=sys.stderr)
            print(result.stdout + result.stderr, file=sys.stderr, end="")
    print(f"例题、补读及模拟卷复算｜{len(files)} 个脚本，{len(failed)} 个失败")
    return int(not files or bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
