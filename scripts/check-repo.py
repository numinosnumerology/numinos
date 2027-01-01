#!/usr/bin/env python3
"""Repository consistency checks shared by CI, releases and validate.sh.

    python3 scripts/check-repo.py            # all checks
    python3 scripts/check-repo.py v1.2.3     # also require the packages to match this tag
"""
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)[^)]*\)")
errors = []

tracked = subprocess.run(
    ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
    cwd=ROOT, capture_output=True, text=True, check=True,
).stdout.split("\0")
files = [ROOT / name for name in tracked if name and (ROOT / name).is_file()]

for path in files:
    rel = path.relative_to(ROOT)
    if path.suffix == ".json":
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.append(f"{rel}: invalid JSON: {exc}")
    # llms-full.txt is not checked: it repeats these pages with their original relative links.
    elif path.suffix == ".md":
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for target in LINK.findall(text):
            if re.match(r"[a-z][a-z0-9+.-]*:|#", target):
                continue
            if not (path.parent / unquote(target.split("#")[0])).exists():
                errors.append(f"{rel}: broken link {target}")

# packages/ and examples/ are MIT; the root LICENSE keeps the API proprietary.
mit = (ROOT / "examples/LICENSE").read_bytes()
if not mit.startswith(b"MIT License"):
    errors.append("examples/LICENSE is not the MIT License")
for package in ("typescript", "python"):
    copy = ROOT / "packages" / package / "LICENSE"
    if not copy.is_file() or copy.read_bytes() != mit:
        errors.append(f"packages/{package}/LICENSE differs from examples/LICENSE")


def find(path: str, pattern: str) -> str:
    match = re.search(pattern, (ROOT / path).read_text(encoding="utf-8"), re.M)
    return match.group(1) if match else "missing"


versions = {
    "packages/typescript/package.json": find("packages/typescript/package.json", r'"version": "([^"]+)"'),
    "packages/python/pyproject.toml": find("packages/python/pyproject.toml", r'^version = "([^"]+)"'),
    "packages/python/src/numinos/__init__.py": find(
        "packages/python/src/numinos/__init__.py", r'^__version__ = "([^"]+)"'
    ),
}
if len(sys.argv) > 1:
    versions["tag"] = sys.argv[1].removeprefix("v")
if len(set(versions.values())) != 1:
    errors.append(f"package versions disagree: {versions}")

api_version = json.loads((ROOT / "spec/openapi.json").read_text(encoding="utf-8"))["info"]["version"]
for name, pattern in (
    ("CITATION.cff", r"^version: (\S+)"),
    ("README.md", r"API\*, version ([\d.]+\d)"),
    ("docs/citing-numinos.md", r"^  version = \{([^}]+)\}"),
):
    if find(name, pattern) != api_version:
        errors.append(f"{name}: cited version {find(name, pattern)} is not the API version {api_version}")

package = json.loads((ROOT / "packages/typescript/package.json").read_text(encoding="utf-8"))
if package.get("license") != "MIT" or find("packages/python/pyproject.toml", r'^license = "([^"]+)"') != "MIT":
    errors.append("package metadata must declare the MIT license")
if package.get("dependencies"):
    errors.append(f"TypeScript SDK must have zero runtime dependencies: {package['dependencies']}")
python_deps = find("packages/python/pyproject.toml", r"^dependencies = (\[[^\]]*\])")
if python_deps != '["httpx>=0.24"]':
    errors.append(f"Python SDK must depend on httpx only: {python_deps}")

for error in errors:
    print(f"ERROR: {error}")
if errors:
    sys.exit(1)
print(f"repository checks passed ({len(files)} files, packages at {versions['packages/typescript/package.json']})")
