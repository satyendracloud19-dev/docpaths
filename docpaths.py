"""Check relative Markdown links without making network requests."""
import argparse
import difflib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK = re.compile(r'!?\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+"[^"]*")?\)')
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def links(lines):
    fence = None
    for number, line in enumerate(lines, 1):
        if fence:
            if line.strip().rstrip(fence[0]) == "" and len(line.strip()) >= len(fence):
                fence = None
            continue
        marker = FENCE.match(line)
        if marker:
            fence = marker[1]
            continue
        for match in LINK.finditer(re.sub(r"`[^`]*`", "", line)):
            yield number, match[1] or match[2]


def check(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    for source in sorted(root.rglob("*.md")):
        relative = source.relative_to(root)
        if source.is_symlink() or not source.is_file() or ".git" in relative.parts:
            continue
        with source.open(encoding="utf-8") as lines:
            for number, href in links(lines):
                try:
                    url = urlsplit(href)
                except ValueError:
                    continue
                if url.scheme or url.netloc or not url.path or href.startswith("/"):
                    continue
                path = unquote(url.path)
                target = (source.parent / path).resolve()
                hint = None
                if root not in target.parents and target != root:
                    reason = "outside root"
                elif target.exists():
                    continue
                else:
                    reason = "missing"
                    if target.parent.is_dir():
                        names = sorted(p.name for p in target.parent.iterdir())
                        matches = difflib.get_close_matches(target.name, names, n=1)
                        if matches:
                            hint = str(Path(path).with_name(matches[0]))
                yield dict(file=relative.as_posix(), line=number, link=href,
                           reason=reason, suggestion=hint)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true", help="print a JSON array")
    args = parser.parse_args()
    try:
        issues = list(check(args.root))
    except (OSError, UnicodeError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for item in issues:
            hint = f" (try {item['suggestion']})" if item["suggestion"] else ""
            print("{file}:{line}: {reason} {link}".format(**item) + hint)
        print(f"{len(issues)} broken link(s)")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
