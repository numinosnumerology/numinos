# Support

## Documentation

- API reference: https://www.numinosnumerology.com/api
- MCP guide: https://www.numinosnumerology.com/mcp
- OpenAPI spec: https://www.numinosnumerology.com/.well-known/openapi.json
- This repo's docs: [docs/](docs/)

## GitHub issues

[Open an issue](https://github.com/numinosnumerology/numinos/issues/new/choose) and pick a form:

- **Documentation fix**: the docs do not match what the API returns
- **SDK or example problem**: an SDK or example fails
- **Feature request**: an endpoint, tool or page you need

Never post API keys or real birth data in an issue.

## Email

**info@numinosnumerology.com** — general support, API access, and billing.

## Status

The API and MCP server run on Supabase Edge Functions. Health is published in the MCP manifest (`health.checkUrl`). A GET to `https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api` returns the service documentation and confirms reachability without consuming a call.

## Commercial licensing

Commercial use requires an Architect plan or agent key credits: https://www.numinosnumerology.com/pricing
