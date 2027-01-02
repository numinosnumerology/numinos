#!/usr/bin/env python3
"""Set one version for both SDKs and the plugin, and date the changelog entry.

    python3 scripts/bump-version.py 1.0.1
"""
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", sys.argv[1]):
    sys.exit("usage: python3 scripts/bump-version.py MAJOR.MINOR.PATCH")
new = sys.argv[1]

# file, pattern around the version, how often it occurs
PLACES = [
    ("packages/typescript/package.json", r'(^  "version": ")[^"]+', 1),
    ("packages/typescript/package-lock.json", r'("name": "numinos",\n\s+"version": ")[^"]+', 2),
    ("packages/typescript/src/index.ts", r"(^export const VERSION = ')[^']+", 1),
    ("packages/python/pyproject.toml", r'(^version = ")[^"]+', 1),
    ("packages/python/src/numinos/_core.py", r'(^__version__ = ")[^"]+', 1),
    (".claude-plugin/plugin.json", r'(^  "version": ")[^"]+', 1),
]
edits = {}
for name, pattern, count in PLACES:
    text, found = re.subn(pattern, rf"\g<1>{new}", (ROOT / name).read_text(encoding="utf-8"), flags=re.M)
    if found != count:
        sys.exit(f"{name}: expected {count} version(s), found {found}. Nothing was changed.")
    edits[name] = text

changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
if f"## [SDK {new}]" in changelog:
    print(f"CHANGELOG.md already has an entry for SDK {new}")
else:
    start = changelog.index("## [Unreleased]\n") + len("## [Unreleased]\n")
    if not changelog[start:].split("\n## ", 1)[0].strip():
        sys.exit("CHANGELOG.md has nothing under [Unreleased]. Nothing was changed.")
    edits["CHANGELOG.md"] = f"{changelog[:start]}\n## [SDK {new}] — {date.today()}\n{changelog[start:]}"

for name, text in edits.items():
    (ROOT / name).write_text(text, encoding="utf-8")
print(f"Set to {new}: {', '.join(edits)}")
