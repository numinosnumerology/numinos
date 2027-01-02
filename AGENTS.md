# AGENTS.md — numinosnumerology/numinos

**Building an app with NUMINOS? Read [docs/build-with-agents.md](docs/build-with-agents.md) instead.** This file is for changing this repository.

## What this repo is

Public engineering artifact for the NUMINOS Numerology & Astrology API:
docs, runnable SDKs, runnable examples, specs, an honest benchmark harness,
and CI. **The calculation engine is NOT in this repo** and must never be.
All code here talks to the live API or to mocked HTTP fixtures.

## Ground rules

1. Never add engine/calculation code. Only HTTP clients, docs, fixtures.
2. Tool count is authoritative in `spec/mcp-tools.json` (currently 46).
   Never hardcode counts in CI; read them from the spec file.
3. TypeScript SDK: zero runtime dependencies, native fetch, Node >= 18, ESM+CJS.
4. Python SDK: exactly one runtime dependency (httpx). Sync + async clients.
5. Never commit, log, or echo API keys. Tests and examples use mocks or
   `--dry-run` modes. Live benchmarks read `NUMINOS_API_KEY` from env only.
6. No fabricated performance claims. Benchmarks report measured pass/fail only.
7. Both SDKs send the same requests. `packages/contract-cases.json` is tested by both and checked against the OpenAPI file: change it first.
8. `spec/openapi.json` must accept every recorded live answer and every SDK request (`packages/python/tests/test_openapi.py`).
9. The mock server replays recorded answers. It must never calculate one.
10. Versioned docs: update `CHANGELOG.md` in the same PR as behavior changes.

## Commands

```bash
bash scripts/validate.sh               # full local validation
python3 scripts/check-repo.py          # JSON, links, licenses, versions, dependencies
python3 scripts/build-llms-full.py     # regenerate llms-full.txt after editing docs
bash scripts/check-drift.sh            # doc/spec count consistency
cd packages/typescript && npm ci && npm run build && npm test
cd packages/python && pip install -e '.[dev]' && pytest
python3 benchmarks/run_eval.py --mocked            # offline benchmark pass
python3 benchmarks/run_eval.py                      # live pass (needs NUMINOS_API_KEY)
cd examples/autonomous-agent && npm install && npm run dry-run
cd examples/reading-app && npm install && npm run dry-run
python3 examples/compatibility/app.py --dry-run
python3 examples/mock-server/server.py               # local API and MCP, no key
```

## Layout

```
spec/          openapi.json, mcp-tools.json (authoritative, exported from live server)
packages/      typescript (npm: numinos), python (PyPI: numinos)
examples/      reading-app, autonomous-agent (402 loop, dry-run), compatibility, mcp-configs,
               recipes (one complete file per framework), mock-server (replays recorded answers)
benchmarks/    golden-vectors.json + run_eval.py (live or mocked HTTP only)
skills/numinos/SKILL.md   agent-skill definition
.claude-plugin/  Claude Code plugin and marketplace (MCP server + the skill)
docs/          endpoint, auth, errors, agent-pay, MCP, compact-mode, traditions/
server.json    MCP Registry entry (remotes: streamable-http)
context7.json  Context7 indexing config
glama.json     Glama directory entry
codemeta.json  software metadata for research catalogs; CITATION.cff for citations
```

## Publishing

Step-by-step guide: `RELEASING.md`. Set versions only with `python3 scripts/bump-version.py X.Y.Z`. Releases are tag-driven via `.github/workflows/release.yml`: npm Trusted
Publishing (provenance) + PyPI Trusted Publisher. No static tokens. Do not
add `NPM_TOKEN`/`PYPI_TOKEN` secrets — they are unused by design.
