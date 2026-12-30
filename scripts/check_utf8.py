"""Verify every text file in the project is valid UTF-8 (for clean uploads)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"__pycache__", "node_modules", ".git"}

def main():
    bad = []
    checked = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or SKIP & set(path.parts):
            continue
        try:
            path.read_text(encoding="utf-8")
            checked += 1
        except (UnicodeDecodeError, ValueError):
            bad.append(str(path.relative_to(ROOT)))
    print(f"Checked {checked} files; non-UTF-8: {bad or 'none'}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
