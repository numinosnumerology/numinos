# Contributing

Thanks for your interest in improving the NUMINOS documentation and examples.

## What this repo contains

Documentation, runnable examples, and discovery files for the NUMINOS Numerology & Astrology API and MCP server. The calculation engine itself is proprietary and closed-source; issues and pull requests here apply to docs, examples, and metadata only.

## Reporting a documentation error

Accuracy is the highest priority. If an example, response, or count doesn't match live API behavior, open an issue with the template **Documentation fix** and include:

1. The file and line
2. What the doc claims
3. What the live API actually returns (curl output or screenshot)
4. Date/time of the check (results are deterministic; the API surface is not frozen)

## Improving examples

- Examples must run against the live API without modification except for the API key.
- TypeScript and Python are the priority languages; additions in other languages are welcome alongside one of those two.
- Every example must handle at minimum: non-200 responses, the 402 recharge flow (for agent examples), and rate-limit `Retry-After`.
- No hardcoded API keys. Use environment variables (`NUMINOS_API_KEY` / `NUMINOS_AGENT_KEY`).

## Style

- Plain, direct language. No marketing superlatives in technical docs — the comparison pages handle positioning.
- Every endpoint claim needs a real request/response pair, not an invented one.
- Keep line width readable in raw text (roughly 80–100 characters).

## License of contributions

Code you contribute under `packages/` and `examples/` is released under the MIT License.

## Security

Never commit API keys, tokens, or personal birth data. See [SECURITY.md](SECURITY.md) for disclosure procedures.
