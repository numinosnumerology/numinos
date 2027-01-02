#!/usr/bin/env python3
"""Repository consistency checks shared by CI, releases and validate.sh.

    python3 scripts/check-repo.py            # all checks
    python3 scripts/check-repo.py --release  # also require live-verified benchmarks
    python3 scripts/check-repo.py v1.2.3     # the same, and the packages must match this tag
"""
import base64
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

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
    "packages/python/src/numinos/_core.py": find(
        "packages/python/src/numinos/_core.py", r'^__version__ = "([^"]+)"'
    ),
    "packages/typescript/src/index.ts": find("packages/typescript/src/index.ts", r"^export const VERSION = '([^']+)'"),
    "packages/typescript/package-lock.json": find("packages/typescript/package-lock.json", r'"version": "([^"]+)"'),
}
release = sys.argv[1] if len(sys.argv) > 1 else None
if release and release != "--release":
    versions["tag"] = release.removeprefix("v")
    if f"## [SDK {versions['tag']}]" not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
        errors.append(f"CHANGELOG.md has no entry for SDK {versions['tag']}: run scripts/bump-version.py")
if len(set(versions.values())) != 1:
    errors.append(f"package versions disagree: {versions}")

plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
if plugin["version"] != versions["packages/typescript/package.json"]:
    errors.append(f"plugin.json version {plugin['version']} is not the package version")

# An address in a published package cannot be changed, so both SDKs and the benchmarks use the same one.
addresses = {
    find("packages/typescript/src/index.ts", r"^export const DEFAULT_BASE_URL = '([^']+)'"),
    find("packages/python/src/numinos/_core.py", r'^DEFAULT_BASE_URL = "([^"]+)"'),
    find("benchmarks/run_eval.py", r'^API_URL = "([^"]+)"'),
}
payments = {
    find("packages/typescript/src/index.ts", r"^const PAY_URL = '([^']+)'"),
    find("packages/python/src/numinos/_core.py", r'^PAY_URL = "([^"]+)"'),
}
if len(addresses) != 1 or len(payments) != 1:
    errors.append(f"API or payment addresses disagree: {sorted(addresses)} {sorted(payments)}")

# Every way to connect must reach the same server, and no install link may carry a key.
mcp_url = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))["remotes"][0]["url"]
if plugin["mcpServers"]["numinos"]["url"] != mcp_url:
    errors.append("plugin.json points to another MCP server than server.json")
if find("benchmarks/run_eval.py", r'^MCP_URL = "([^"]+)"') != mcp_url:
    errors.append("run_eval.py tests another MCP server than server.json")
for name in ("README.md", "docs/build-with-agents.md"):
    links = re.findall(r"\]\((https://(?:cursor\.com|vscode\.dev)/[^)]+)\)", (ROOT / name).read_text(encoding="utf-8"))
    if len(links) != 2:
        errors.append(f"{name}: expected install links for Cursor and VS Code")
    for link in links:
        config = parse_qs(urlsplit(link).query)["config"][0]
        config = json.loads(base64.b64decode(config) if "cursor.com" in link else config)
        if config["url"] != mcp_url or not config["headers"]["X-API-Key"].startswith("${"):
            errors.append(f"{name}: wrong install link {link[:40]}...")
for name in ("docs/mcp.md", "examples/mcp-configs/README.md"):
    for url in re.findall(r"https://[^\s\"'`,]+/(?:numinos-)?mcp(?=[\s\"'`,]|$)", (ROOT / name).read_text(encoding="utf-8")):
        if url != mcp_url:
            errors.append(f"{name}: {url} is not the server in server.json")

# The numbers on the front page have to be the recorded ones.
benchmarks = json.loads((ROOT / "benchmarks/golden-vectors.json").read_text(encoding="utf-8"))["vectors"]
score = f"{sum(v.get('verified') is True for v in benchmarks)} of {len(benchmarks)}"
for name in ("README.md", "docs/verification.md"):
    if score not in (ROOT / name).read_text(encoding="utf-8"):
        errors.append(f"{name}: the recorded benchmark score is {score}")
if score.replace(" of ", "%2F") not in (ROOT / "README.md").read_text(encoding="utf-8"):
    errors.append(f"README.md: the badge does not show {score}")

openapi = json.loads((ROOT / "spec/openapi.json").read_text(encoding="utf-8"))
api_version = openapi["info"]["version"]
for name, pattern in (
    ("CITATION.cff", r"^version: (\S+)"),
    ("README.md", r"API\*, version ([\d.]+\d)"),
    ("codemeta.json", r'"version": "([^"]+)"'),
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

# Both SDK test suites run packages/contract-cases.json, so it has to match the spec and the docs.
requests, requires = {}, {}
for schema in openapi["components"]["schemas"].values():
    for endpoint in schema.get("properties", {}).get("endpoint", {}).get("enum", []):
        if "required" in schema and "result" not in schema["properties"]:
            requests[endpoint], requires[endpoint] = set(schema["properties"]), set(schema["required"])
cases = json.loads((ROOT / "packages/contract-cases.json").read_text(encoding="utf-8"))["cases"]
sent = {}
for case in cases:
    request = case["request"]
    endpoint = request["endpoint"]
    sent.setdefault(endpoint, set()).update(request)
    if endpoint not in requests:
        errors.append(f"contract-cases.json: {endpoint} is not in the OpenAPI spec")
    elif set(request) - requests[endpoint] or requires[endpoint] - set(request):
        errors.append(f"contract-cases.json: {endpoint} request does not match the OpenAPI spec: {sorted(request)}")
for endpoint in requests:
    missing = requests[endpoint] - {"compact"} - sent.get(endpoint, set())
    if missing:
        errors.append(f"contract-cases.json: no {endpoint} case covers {sorted(missing)}")
documented = {}
for block in re.findall(r"```json\n(.*?)```", (ROOT / "docs/endpoints.md").read_text(encoding="utf-8"), re.S):
    example = json.loads(block)
    if "result" in example:
        documented.setdefault(example["endpoint"], example["result"])
for case in cases:
    endpoint = case["request"]["endpoint"]
    if "result" in case and case["result"] != documented.get(endpoint):
        errors.append(f"contract-cases.json: {endpoint} result differs from docs/endpoints.md")

# A published package promises these numbers, so nothing ships until the live API has confirmed them.
if release:
    vectors = json.loads((ROOT / "benchmarks/golden-vectors.json").read_text(encoding="utf-8"))["vectors"]
    fixtures = json.loads((ROOT / "benchmarks/fixtures.json").read_text(encoding="utf-8"))
    open_ids = [v["id"] for v in vectors if v.get("verified") is not True or v["id"] not in fixtures]
    if open_ids:
        errors.append(
            f"release blocked: {len(open_ids)} of {len(vectors)} benchmarks have no recorded live pass "
            f"(see RELEASING.md): {', '.join(open_ids)}"
        )

for error in errors:
    print(f"ERROR: {error}")
if errors:
    sys.exit(1)
print(f"repository checks passed ({len(files)} files, packages at {versions['packages/typescript/package.json']})")
