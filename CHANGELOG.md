# Changelog

All notable changes to the NUMINOS API, MCP server, and this documentation. Dates are ISO format. The API follows semantic versioning via the OpenAPI spec version.

## [1.1.0] — 2026-12

### Added
- HTTP 402 agentic payment protocol: autonomous recharge via `agent-pay`, balance endpoint, payment status reconciliation, auto-recharge with saved Stripe payment methods, 3D Secure support.
- Agent keys (`nag_` prefix) with prepaid balance, 5 free calls, $0.04/call, spending limits.
- `Idempotency-Key` header support on calculation and recharge requests.
- Compact mode: `"compact": true` for 40–52% token reduction.
- MCP server card at `/.well-known/mcp/server-card.json`.
- Knowledge graph endpoint (`/numinos-knowledge`, public).
- Vedic endpoints: `ephemeris`, `panchanga`, `chart-d1` with ayanamsa, house system, and node-type options.

### Verified
- MCP surface: 46 tools, 38 resources, 5 prompts (protocol 2025-03-26), live-verified 2027-01-01.
- All 16 traditions computed in `full-profile`.

## [1.0.0] — 2026

### Added
- 17 REST endpoints covering Western, Chaldean, Kabbalistic, Chinese, Tibetan, Jain, Jyotisha, Abjad, Isopsephy, Agrippan, Katapayadi, Zoroastrian, Vortex, and Mayan traditions plus Timing.
- MCP server (JSON-RPC 2.0) with tools, tradition resources, and guided prompts.
- Typed SDK generation from the OpenAPI 3.1 spec (TypeScript, Python, PHP, Go, C#).
