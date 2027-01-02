#!/usr/bin/env python3
"""Generates llms-full.txt by concatenating repo docs in reading order.

Run from repo root: python3 scripts/build-llms-full.py
Commit the result with your docs change: CI fails if the file is stale.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ORDER = [
    "README.md",
    "docs/build-with-agents.md",
    "docs/get-a-key.md",
    "docs/quickstart.md",
    "docs/authentication.md",
    "docs/endpoints.md",
    "docs/errors-and-limits.md",
    "docs/agent-payments.md",
    "docs/mcp.md",
    "docs/compact-mode.md",
    "docs/data-handling.md",
    "docs/citing-numinos.md",
    "docs/verification.md",
    "examples/mock-server/README.md",
    "examples/recipes/README.md",
]

TRADITIONS = sorted((ROOT / "docs" / "traditions").glob("*.md"))


def section(path: Path) -> str:
    rel = path.relative_to(ROOT)
    body = path.read_text(encoding="utf-8").strip()
    return f"## {rel}\n\n{body}\n"


def main() -> None:
    parts = [
        f"# NUMINOS — full documentation (llms-full.txt)\n\n"
        f"Generated from github.com/numinosnumerology/numinos. "
        f"Live API: https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api — "
        f"MCP: .../numinos-mcp (46 tools, JSON-RPC 2.0, protocol 2025-03-26). "
        f"Site: https://www.numinosnumerology.com\n"
    ]
    for rel in ORDER:
        p = ROOT / rel
        if p.exists():
            parts.append(section(p))
    for p in TRADITIONS:
        parts.append(section(p))
    out = ROOT / "llms-full.txt"
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
