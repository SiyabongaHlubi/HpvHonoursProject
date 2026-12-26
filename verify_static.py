#!/usr/bin/env python3
"""Check local HTML/CSS asset references; never contact external hosts."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

CSS_REF = re.compile(r"""url\(\s*(?:'([^']*)'|"([^"]*)"|([^)'"]*?))\s*\)|@import\s+['"]([^'"]+)['"]""", re.I)


class References(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src", "poster"} and value:
                self.refs.append(value)


def relative_target(root, source, ref):
    parts = urlsplit(ref.strip())
    if parts.scheme or parts.netloc or not parts.path:
        return None
    path = unquote(parts.path)
    target = root if path.startswith("/") else source.parent
    for segment in PurePosixPath(path.lstrip("/")).parts:
        if segment == "..":
            target = target.parent
            if not target.is_relative_to(root):
                raise ValueError("path outside checkout")
        elif segment not in {"", "."}:
            # Exact case matters even on case-insensitive filesystems.
            if not target.is_dir() or segment not in {p.name for p in target.iterdir()}:
                raise ValueError("missing or case-mismatched asset")
            target = target / segment
        if not target.resolve().is_relative_to(root):
            raise ValueError("path outside checkout")
    if target.is_dir():
        target /= "index.html"
    if not target.is_file():
        raise ValueError("missing local file")
    return target


def verify(root):
    root = root.resolve(strict=True)
    pending = [root / "index.html"]
    seen = set()
    checked = 0
    errors = []
    while pending:
        source = pending.pop()
        if source in seen:
            continue
        seen.add(source)
        try:
            if not source.is_file() or not source.resolve().is_relative_to(root):
                raise ValueError("missing entrypoint or path outside checkout")
            body = source.read_text(encoding="utf-8")
        except (OSError, ValueError) as exc:
            errors.append(f"{source.name}: {exc}")
            continue
        if source.suffix.lower() in {".html", ".htm"}:
            parser = References()
            parser.feed(body)
            refs = parser.refs
        else:
            # Ignore CSS block comments.
            body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
            refs = [next(x for x in match if x) for match in CSS_REF.findall(body) if any(match)]
        for ref in refs:
            try:
                target = relative_target(root, source, ref)
                if target is not None:
                    checked += 1
                    if target.suffix.lower() in {".html", ".htm", ".css"}:
                        pending.append(target)
            except (OSError, ValueError) as exc:
                errors.append(f"{source.relative_to(root)}: {ref}: {exc}")
    return checked, errors


def main():
    root = Path(__file__).resolve().parent
    count, errors = verify(root)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"Static verification passed: {count} local references.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
