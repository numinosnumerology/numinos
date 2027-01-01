# MCP Client Configuration

NUMINOS speaks standard MCP over HTTP (JSON-RPC 2.0, protocol `2025-03-26`). Configure it in any MCP-capable client.

Get an agent key (`nag_`) at https://www.numinosnumerology.com/account — 5 free calls per account (shared across its keys), then $0.04/call from the prepaid balance.

## Claude Desktop

`Settings → Developer → Edit Config` opens `claude_desktop_config.json`. That file only launches local servers, so connect through the `mcp-remote` bridge (needs Node.js):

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

Restart Claude Desktop. Ask: *"Use NUMINOS to calculate the life path for a birth date of May 15, 1990."*

## Cursor

`.cursor/mcp.json` in the project (or `~/.cursor/mcp.json` globally):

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

Enable in `Cursor Settings → MCP`. Then ask Cursor's agent to verify: *"list the NUMINOS tools"*.

## VS Code (GitHub Copilot agent mode)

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

## Windsurf

`~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "numinos": {
      "serverUrl": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp",
      "headers": { "X-API-Key": "nag_your_key_here" }
    }
  }
}
```

## Raw JSON-RPC (any client)

```bash
# Initialize
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nag_your_key_here" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"my-client","version":"1.0"}}}'

# List all 46 tools
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nag_your_key_here" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'

# Call a tool
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nag_your_key_here" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculate_life_path","arguments":{"birthDate":"1990-05-15"}}}'
```

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| HTTP 401 on every call | Missing/invalid `X-API-Key` header | Check the header name and key prefix (`nag_` or `nmk_`) |
| HTTP 402 mid-session | Prepaid balance exhausted | See [agent-payments](../../docs/agent-payments.md) — the agent can self-recharge |
| `protocolVersion` mismatch | Client pinned to an older spec | Server speaks `2025-03-26`; update the client or pin the same version |
| Tools list empty | Key has no MCP access | Agent keys include MCP by default; for plan keys check your tier at /account |
