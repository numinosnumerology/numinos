#!/usr/bin/env bash
# One-command local validation. CI runs the same checks, plus clean-install tests
# of both packages and a secret scan (run here too if gitleaks is installed).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1. Doc/spec drift check =="
bash scripts/check-drift.sh

echo
echo "== 2. JSON, links, licenses, versions, dependencies =="
python3 scripts/check-repo.py

echo
echo "== 3. Regenerate llms-full.txt =="
python3 scripts/build-llms-full.py
git diff --quiet llms-full.txt || echo "NOTE: llms-full.txt changed. Commit it, or CI will fail."

echo
echo "== 4. TypeScript SDK: build + tests =="
if [ -d packages/typescript ]; then
  (cd packages/typescript
   if [ ! -d node_modules ]; then npm ci --no-fund --no-audit; fi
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
   [ -d node_modules ] || npm ci --no-fund --no-audit
   npm run typecheck && npm run dry-run >/dev/null && echo "autonomous-agent dry-run: ok")
fi
if [ -f examples/reading-app/package.json ]; then
  (cd examples/reading-app
   [ -d node_modules ] || npm ci --no-fund --no-audit
   npm run typecheck && npm run dry-run >/dev/null && echo "reading-app dry-run: ok")
fi
if [ -f examples/compatibility/app.py ]; then
  (cd examples/compatibility && python3 app.py --dry-run >/dev/null && echo "compatibility dry-run: ok")
fi

echo
echo "== 8. Secret scan =="
if command -v gitleaks >/dev/null 2>&1; then
  gitleaks git . --redact --no-banner
else
  echo "SKIP: gitleaks is not installed (CI runs it on the full history)"
fi

echo
echo "ALL VALIDATION PASSED"
