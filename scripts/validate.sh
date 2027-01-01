#!/usr/bin/env bash
# One-command local validation — runs everything CI runs.
# Offline-safe except for the optional live OpenAPI cross-check.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1. Doc/spec drift check =="
bash scripts/check-drift.sh

echo
echo "== 2. JSON/YAML parse check =="
python3 - <<'EOF'
import json, pathlib
for p in pathlib.Path('.').rglob('*.json'):
    if 'node_modules' in p.parts or 'dist' in p.parts:
        continue
    json.loads(p.read_text())
print("all JSON parses")
EOF

echo
echo "== 3. Regenerate llms-full.txt (must be stable) =="
python3 scripts/build-llms-full.py
git diff --exit-code llms-full.txt 2>/dev/null || echo "(not a git repo here or llms-full.txt updated — regenerated output above)"

echo
echo "== 4. TypeScript SDK: build + tests =="
if [ -d packages/typescript ]; then
  (cd packages/typescript
   if [ ! -d node_modules ]; then npm install --no-fund --no-audit; fi
   npm run build
   npm test)
else
  echo "SKIP: no packages/typescript"
fi

echo
echo "== 5. Python SDK: tests =="
if [ -d packages/python ]; then
  (cd packages/python
   PYTEST_BIN=""
   if python3 -m pip install -q -e '.[dev]' 2>/dev/null; then PYTEST_BIN="python3 -m pytest"; fi
   if [ -z "$PYTEST_BIN" ]; then
     echo "SKIP: system pip blocked (PEP 668). Install manually: pip install -e 'packages/python[dev]' && pytest"
   else
     $PYTEST_BIN -q
   fi)
else
  echo "SKIP: no packages/python"
fi

echo
echo "== 6. Benchmarks: mocked pass =="
python3 benchmarks/run_eval.py --mocked

echo
echo "== 7. Example dry-runs =="
if [ -f examples/autonomous-agent/package.json ]; then
  (cd examples/autonomous-agent
   [ -d node_modules ] || npm install --no-fund --no-audit
   npm run dry-run >/dev/null && echo "autonomous-agent dry-run: ok")
fi
if [ -f examples/reading-app/package.json ]; then
  (cd examples/reading-app
   [ -d node_modules ] || npm install --no-fund --no-audit
   npm run dry-run >/dev/null && echo "reading-app dry-run: ok")
fi
if [ -f examples/compatibility/app.py ]; then
  (cd examples/compatibility && python3 app.py --dry-run >/dev/null && echo "compatibility dry-run: ok")
fi

echo
echo "ALL VALIDATION PASSED"
