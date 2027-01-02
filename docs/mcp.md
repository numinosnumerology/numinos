# MCP Server

NUMINOS runs a Model Context Protocol server so AI agents can discover and invoke numerology tools dynamically.

- **URL:** https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp
- **Protocol:** JSON-RPC 2.0, MCP protocol version `2025-03-26`
- **Capabilities:** 46 tools, 38 resources, 5 prompts
- **Discovery manifest:** https://www.numinosnumerology.com/.well-known/mcp.json
- **Server card:** https://www.numinosnumerology.com/.well-known/mcp/server-card.json
- **Auth:** `X-API-Key` header (`nmk_` or `nag_` key). Listing tools is open, but every tool call needs a key: [get one](get-a-key.md)

## Client configuration

### Claude Desktop

`claude_desktop_config.json` only launches local servers, so connect through the `mcp-remote` bridge (needs Node.js):

```json
{
  "mcpServers": {
    "numinos": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp", "--header", "X-API-Key:${NUMINOS_KEY}"],
      "env": { "NUMINOS_KEY": "nag_your_key_here" }
    }
  }
}
```

### Cursor

`.cursor/mcp.json` (project) or `~/.cursor/mcp.json` (global):

```json
{
  "mcpServers": {
    "numinos": {
      "url": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp",
      "headers": { "X-API-Key": "nag_your_key_here" }
    }
  }
}
```

### VS Code (GitHub Copilot)

`.vscode/mcp.json`:

```json
{
  "servers": {
    "numinos": {
      "type": "http",
      "url": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp",
      "headers": { "X-API-Key": "nag_your_key_here" }
    }
  }
}
```

### Claude Code

With `NUMINOS_API_KEY` set in your shell. The single quotes matter: they keep the key itself out of the saved configuration.

```bash
claude mcp add --transport http numinos https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp \
  --header 'X-API-Key: ${NUMINOS_API_KEY}'
```

Or install the plugin, which adds the server and the [NUMINOS skill](../skills/numinos/SKILL.md) and asks for the key:

```text
/plugin install numinos --marketplace numinosnumerology/numinos
```

### Codex

`~/.codex/config.toml`, reads the key from `NUMINOS_API_KEY`:

```toml
[mcp_servers.numinos]
url = "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp"
env_http_headers = { "X-API-Key" = "NUMINOS_API_KEY" }
```

### Gemini CLI

`~/.gemini/settings.json`, reads the key from `NUMINOS_API_KEY`:

```json
{
  "mcpServers": {
    "numinos": {
      "httpUrl": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp",
      "headers": {
        "X-API-Key": "$NUMINOS_API_KEY"
      }
    }
  }
}
```

### Any other MCP client

The server speaks standard JSON-RPC 2.0 over HTTP. Send a body of:

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
```

with the `X-API-Key` header. `initialize` returns `protocolVersion 2025-03-26` and a `sessionId`.

## Tool catalog (46 tools)

### Core numerology
`calculate_life_path`, `calculate_destiny`, `calculate_soul_urge`, `calculate_personality`, `calculate_birthday_number`, `calculate_personal_year`, `calculate_maturity`, `calculate_bridges`, `calculate_cornerstone_capstone`, `calculate_inclusion_table`, `calculate_western`

### Per-tradition calculators
`calculate_chaldean`, `calculate_kabbalistic`, `calculate_chinese`, `calculate_tibetan`, `calculate_jain`, `calculate_jyotisha`, `calculate_abjad`, `calculate_isopsephy`, `calculate_agrippan`, `calculate_katapayadi`, `calculate_zoroastrian`, `calculate_vortex`, `calculate_mayan`, `calculate_runic`, `calculate_gematria`

### Astrology and ephemeris
`calculate_ephemeris`, `calculate_panchanga`, `calculate_chart_d1`

### Unified profile and synthesis
`calculate_full_profile`, `get_imprint`

### Timing and compatibility
`get_personal_timing`, `calculate_compatibility`, `calculate_pinnacles`, `detect_karmic_debt`, `find_master_numbers`

### Verification and audit
`verify_calculation`, `compare_readings`, `cross_check_traditions`, `find_pattern_resonances`

### Astro helpers
`get_cosmic_clock`

### Discovery and validation
`validate_birth_data`, `get_capabilities`, `get_tool_schema`, `get_engine_metadata`, `get_citation`

### JSON-RPC examples

List tools:

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
```

Call a tool:

```json
{
  "jsonrpc": "2.0", "id": 2, "method": "tools/call",
  "params": {
    "name": "calculate_life_path",
    "arguments": {"birthDate": "1990-05-15"}
  }
}
```

List resources (38 tradition and calculation-specification documents):

```json
{"jsonrpc": "2.0", "id": 3, "method": "resources/list", "params": {}}
```

Get a guided prompt (5 available: `full-profile-analysis`, `compatibility-report`, `personal-timing-forecast`, `imprint-analysis`, `cross-tradition-comparison`):

```json
{"jsonrpc": "2.0", "id": 4, "method": "prompts/list", "params": {}}
```

## Self-verification

Two tools check results:

- **`verify_calculation`** runs a calculation again and says whether your copy is the same. Send the complete, unchanged output of the tool: a single number from it is answered with `match: false`.
- **`compare_readings`** compares two readings and lists where they differ.

## Agent payment

Agent keys (`nag_`) work identically over MCP: 5 free calls per account (shared across its keys), then $0.04/call, with HTTP 402 autonomous recharge. See [agent-payments.md](agent-payments.md).

## Rate limits

Same tier limits as the REST API (see [errors-and-limits.md](errors-and-limits.md)); the manifest at /.well-known/mcp.json publishes them for machine reading.
