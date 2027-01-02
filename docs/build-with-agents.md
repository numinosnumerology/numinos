# Build with a coding agent

For coding agents, and for people who use one. It takes you from nothing to a working call without a key, then to live answers.

## Give this to your agent

```text
Build with the NUMINOS numerology and astrology API. Read these first:
https://raw.githubusercontent.com/numinosnumerology/numinos/main/docs/build-with-agents.md
https://raw.githubusercontent.com/numinosnumerology/numinos/main/spec/openapi.json

Rules:
- Every number comes from the API. Never calculate or guess one.
- Read the key from NUMINOS_API_KEY, on the server only.
- Develop against the mock server; use the real key for the final check.
- Never buy credit without asking me.

What I want to build: <describe your app>
```

## The fast path

**1. Start the mock server.** It replays answers recorded from the live API: no key, no cost, Python 3.9+ and nothing to install.

```bash
git clone --depth 1 https://github.com/numinosnumerology/numinos
python3 numinos/examples/mock-server/server.py
```

**2. Build against it.** Copy a complete file from the [recipes](../examples/recipes) (Next.js, Vercel AI SDK, FastAPI, OpenAI Agents SDK, LangChain), or call it directly:

```bash
curl -X POST http://127.0.0.1:4010/numinos-api \
  -H "Content-Type: application/json" -H "X-API-Key: any" \
  -d '{"endpoint":"life-path","birthDate":"1990-05-15"}'
```

**3. Go live.** Create a key at https://www.numinosnumerology.com/account (5 free calls per account, then [prepaid](get-a-key.md)), put it in `NUMINOS_API_KEY`, and change the URL to `https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api`.

## Connect your agent

[![Add to Cursor](https://img.shields.io/badge/Cursor-Add_NUMINOS-black)](https://cursor.com/install-mcp?name=numinos&config=eyJ1cmwiOiJodHRwczovL2Vqb2JjcHNxdXJzbnVjbWh6enpmLnN1cGFiYXNlLmNvL2Z1bmN0aW9ucy92MS9udW1pbm9zLW1jcCIsImhlYWRlcnMiOnsiWC1BUEktS2V5IjoiJHtlbnY6TlVNSU5PU19BUElfS0VZfSJ9fQ%3D%3D)
[![Add to VS Code](https://img.shields.io/badge/VS_Code-Add_NUMINOS-0078d4)](https://vscode.dev/redirect/mcp/install?name=numinos&inputs=%5B%7B%22type%22%3A%22promptString%22%2C%22id%22%3A%22numinos_key%22%2C%22description%22%3A%22NUMINOS%20API%20key%22%2C%22password%22%3Atrue%7D%5D&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fejobcpsqursnucmhzzzf.supabase.co%2Ffunctions%2Fv1%2Fnuminos-mcp%22%2C%22headers%22%3A%7B%22X-API-Key%22%3A%22%24%7Binput%3Anuminos_key%7D%22%7D%7D)

| Client | How |
|---|---|
| Claude Code, plugin | `/plugin install numinos --marketplace numinosnumerology/numinos` |
| Claude Code, server only | [Command](mcp.md#claude-code) |
| Codex | [Configuration](mcp.md#codex) |
| Gemini CLI | [Configuration](mcp.md#gemini-cli) |
| Claude Desktop, Windsurf, others | [All clients](mcp.md#client-configuration) |
| Any agent that reads skills | `npx skills add numinosnumerology/numinos` |

The Cursor button reads the key from the `NUMINOS_API_KEY` environment variable. VS Code asks for it once and stores it.

## Choose REST or MCP

| You are building | Use |
|---|---|
| An app or a backend | REST, or an [SDK](../README.md#sdks) |
| An assistant that decides which calculation to run | MCP |
| All 16 traditions in one answer | MCP `calculate_full_profile` |

## Rules that prevent mistakes

| Rule | Why |
|---|---|
| Never calculate a number yourself | Each tradition has its own letter values and exceptions |
| Keep the key on the server | Anyone who has it can spend your credit |
| `birthTimezone` is required with a birth time | A wrong zone moves the whole chart |
| Dates are `YYYY-MM-DD`, times `HH:MM` | Anything else is refused |
| Keep 11, 22 and 33 as they come | They are master numbers, not unfinished sums |
| On 402, stop and ask, unless a spending limit was agreed | A recharge costs real money |
| Repeat a failed call with the same `Idempotency-Key` | A new one can be billed again |

## Files to read

| File | Use it for |
|---|---|
| [spec/openapi.json](../spec/openapi.json) | Every request and answer; `endpoint` selects the type |
| [spec/mcp-tools.json](../spec/mcp-tools.json) | All MCP tools with their input schemas |
| [docs/endpoints.md](endpoints.md) | An example for each endpoint |
| [docs/errors-and-limits.md](errors-and-limits.md) | What to do for each error |
| [llms-full.txt](../llms-full.txt) | The whole documentation in one file |
