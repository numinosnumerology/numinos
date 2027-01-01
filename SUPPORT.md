# Support

## Documentation

- API reference: https://www.numinosnumerology.com/api
- MCP guide: https://www.numinosnumerology.com/mcp
- OpenAPI spec: https://www.numinosnumerology.com/.well-known/openapi.json
- This repo's docs: [docs/](docs/)

## GitHub issues

Use the issue templates:

- **Documentation fix** — anything in these docs that doesn't match live behavior
- **Example broken** — a runnable example fails against the live API
- **Feature request** — endpoint, tool, or documentation additions

## Email

**info@numinosnumerology.com** — general support, API access, and billing.

## Status

The API and MCP server run on Supabase Edge Functions. Health is published in the MCP manifest (`health.checkUrl`). A GET to `https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api` returns the service documentation and confirms reachability without consuming a call.

## Commercial licensing

Commercial use requires an Architect plan or agent key credits: https://www.numinosnumerology.com/pricing
