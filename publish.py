"""Check finished concept pages and copy them into this repository.

Usage: python3 publish.py SOURCE [FOLDER ...]
SOURCE holds one folder per concept, each with an index.html.
Nothing is copied for a concept that fails a check.
"""
import re
import shutil
import sys
from pathlib import Path

ALLOWED = {".html", ".css", ".js", ".svg", ".png", ".jpg", ".jpeg", ".webp",
           ".avif", ".gif", ".ico", ".woff", ".woff2"}
ROOT = Path(__file__).resolve().parent


def problems(folder):
    found = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name):
        found.append("folder name must be lowercase words joined by hyphens")
    if not (folder / "index.html").is_file():
        return found + ["no index.html"]
    for f in folder.rglob("*"):
        if f.is_symlink():
            found.append(f"link not allowed: {f.name}")
        elif f.is_file() and f.suffix.lower() not in ALLOWED:
            found.append(f"file type not allowed: {f.name}")
    for page in folder.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        checks = {
            "doctype": r"^\s*<!doctype html>",
            "title": r"<title>[^<]+</title>",
            "viewport tag": r"<meta[^>]+name=[\"']viewport[\"']",
            "noindex tag": r"<meta(?=[^>]+name=[\"']robots[\"'])[^>]+noindex",
        }
        found += [f"{page.name}: missing {name}" for name, rx in checks.items()
                  if not re.search(rx, html, re.I)]
        text = re.sub(r"<!--.*?-->|<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
        text = " ".join(re.sub(r"<[^>]+>", " ", text).split())
        if "unofficial design concept" not in text.lower():
            found.append(f"{page.name}: missing the unofficial design concept note")
        if re.search(r"(?:src|href)=[\"']/(?!/)", html, re.I):
            found.append(f"{page.name}: path starts with /, which breaks on this site")
    return found


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    source, names = Path(sys.argv[1]), sys.argv[2:]
    folders = [source / n for n in names] or sorted(p for p in source.iterdir() if p.is_dir())
    failed = 0
    for folder in folders:
        found = problems(folder)
        if found:
            failed += 1
            print(f"SKIPPED {folder.name}: " + "; ".join(found))
            continue
        target = ROOT / folder.name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(folder, target)
        print(f"copied {folder.name}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
