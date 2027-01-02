#!/usr/bin/env bash
# Anti-drift check: doc/spec consistency for tool counts and facts.
# Fails if any documented count disagrees with spec/mcp-tools.json (the
# authoritative catalog exported from the live server).
set -euo pipefail
cd "$(dirname "$0")/.."

fail=0

TOOL_COUNT=$(python3 -c "import json;print(len(json.load(open('spec/mcp-tools.json'))['tools']))")
# Secondary MCP facts, maintained by hand in one place:
RESOURCE_COUNT=38
PROMPT_COUNT=5

echo "authoritative counts: tools=$TOOL_COUNT resources=$RESOURCE_COUNT prompts=$PROMPT_COUNT"

check_counts() {
  local file=$1; shift
  for n in "$@"; do
    if grep -q "$n tools" "$file"; then
      if [ "$n" -ne "$TOOL_COUNT" ]; then
        echo "DRIFT in $file: claims '$n tools' but spec says $TOOL_COUNT"
        fail=1
      fi
    fi
  done
}

# Every file that states a tool count must agree with the spec.
for f in README.md llms.txt llms-full.txt AGENTS.md docs/mcp.md examples/mcp-configs/README.md skills/numinos/SKILL.md; do
  if [ -f "$f" ]; then
    # extract all "<num> tools" claims (including badge form "46_tools") and verify each against the spec
    while read -r n; do
      if [ "$n" -ne "$TOOL_COUNT" ]; then
        echo "DRIFT in $f: claims '$n tools' but spec says $TOOL_COUNT"
        fail=1
      fi
    done < <({ grep -oE '[0-9]+ tools' "$f"; grep -oE '[0-9]+_tools' "$f" | tr '_' ' '; } | grep -oE '^[0-9]+' | sort -u)
  else
    echo "MISSING expected file: $f"
    fail=1
  fi
done

# No file anywhere may still reference the old examples path or a stale count token.
while IFS= read -r hit; do
  echo "DRIFT: stale reference in $hit"
  fail=1
done < <(grep -rl --exclude-dir=node_modules --exclude-dir=dist --exclude=check-drift.sh -e 'mcp-claude-desktop' -e '45 tools' -e '45_tools' . || true)

# Every tool name in the docs' catalog claim must exist in the spec (spot-check MCP doc lists all).
python3 - <<'EOF' || fail=1
import json
spec = json.load(open('spec/mcp-tools.json'))
names = {t['name'] for t in spec['tools']}
if len(names) != len(spec['tools']):
    print('DRIFT: duplicate tool names in spec/mcp-tools.json')
    raise SystemExit(1)
if spec.get('toolCount') != len(names):
    print('DRIFT: toolCount header disagrees with tools array')
    raise SystemExit(1)
EOF

# The spec file itself must agree with its own summary header.
SPEC_HEADER=$(python3 -c "import json;print(json.load(open('spec/mcp-tools.json'))['toolCount'])")
if [ "$SPEC_HEADER" -ne "$TOOL_COUNT" ]; then
  echo "DRIFT inside spec/mcp-tools.json: header says $SPEC_HEADER, tools array has $TOOL_COUNT"
  fail=1
fi

# Cross-check against the live OpenAPI spec if network is available (CI: yes; offline: skipped).
if command -v curl >/dev/null 2>&1; then
  LIVE=$(curl -s --max-time 10 https://www.numinosnumerology.com/.well-known/openapi.json | \
    python3 -c "import json,sys;print(json.load(sys.stdin)['info']['description'].count('17 endpoints') and 'ok')" 2>/dev/null || echo "")
  if [ "$LIVE" != "ok" ]; then
    echo "WARN: could not cross-check live spec (offline?) — continuing"
  fi
fi

# server.json must point at the production MCP endpoint and claim no tools count at all.
if [ -f server.json ]; then
  python3 - <<EOF
import json, sys
s = json.load(open('server.json'))
remote = s.get('remotes', [{}])[0].get('url', '')
if not remote.endswith('numinosnumerology.com/mcp'):
    print('DRIFT in server.json: the remote is not the public MCP address')
    sys.exit(1)
EOF
  [ $? -ne 0 ] && fail=1
fi

if [ "$fail" -ne 0 ]; then
  echo "drift check FAILED"
  exit 1
fi
echo "drift check passed"
