#!/usr/bin/env python3
"""Build static site into _site/ by expanding <!-- include:name --> partials."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTIALS_DIR = ROOT / "partials"
DEFAULT_OUTPUT_DIR = ROOT / "_site"

EXCLUDED_TOP_LEVEL = {
    ".git",
    ".github",
    ".gitignore",
    ".DS_Store",
    "README.md",
    "partials",
    "scripts",
    "_site",
}

EXCLUDED_NAMES = {".DS_Store"}

INCLUDE_RE = re.compile(r"^(?P<indent>[ \t]*)<!--\s*include:(?P<name>[a-zA-Z0-9_-]+)\s*-->[ \t]*$", re.MULTILINE)


def load_partials(partials_dir: Path) -> dict[str, str]:
    partials: dict[str, str] = {}
    if not partials_dir.is_dir():
        return partials
    for path in sorted(partials_dir.glob("*.html")):
        partials[path.stem] = path.read_text(encoding="utf-8").rstrip("\r\n")
    return partials


def render_html(source: str, partials: dict[str, str], source_path: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        indent = match.group("indent")
        name = match.group("name")
        if name not in partials:
            raise KeyError(f"Unknown partial '{name}' referenced in {source_path}")
        lines = partials[name].splitlines()
        return "\n".join(f"{indent}{line}" if line else "" for line in lines)

    rendered = INCLUDE_RE.sub(replace, source)
    if re.search(r"<!--\s*include:", rendered):
        raise ValueError(f"Unresolved include directive found in {source_path}")
    return rendered


def build(output_dir: Path) -> int:
    partials = load_partials(PARTIALS_DIR)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    html_count = 0
    for entry in sorted(ROOT.iterdir()):
        if entry.name in EXCLUDED_TOP_LEVEL or entry.name in EXCLUDED_NAMES:
            continue
        if entry.resolve() == output_dir.resolve():
            continue

        dest = output_dir / entry.name
        if entry.is_dir():
            shutil.copytree(
                entry,
                dest,
                ignore=shutil.ignore_patterns(*EXCLUDED_NAMES),
            )
            for html_file in sorted(dest.rglob("*.html")):
                raw = html_file.read_text(encoding="utf-8")
                html_file.write_text(render_html(raw, partials, html_file), encoding="utf-8")
                html_count += 1
        elif entry.suffix.lower() == ".html":
            raw = entry.read_text(encoding="utf-8")
            dest.write_text(render_html(raw, partials, entry), encoding="utf-8")
            html_count += 1
        else:
            shutil.copy2(entry, dest)

    print(f"Built {html_count} HTML page(s) into {output_dir}")
    return html_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the static website into an output directory.")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for built site (default: _site)",
    )
    args = parser.parse_args()
    output_dir = args.output if args.output.is_absolute() else (ROOT / args.output)
    try:
        build(output_dir)
    except (KeyError, ValueError) as exc:
        print(f"Build error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
