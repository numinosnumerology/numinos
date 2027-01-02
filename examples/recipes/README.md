# Recipes

Complete files for common stacks. Each one was run against the [mock server](../mock-server), so you can try them without a key. The TypeScript recipes need no NUMINOS package.

All of them read two environment variables:

```bash
export NUMINOS_API_KEY=nag_your_key_here   # any value works with the mock server
export NUMINOS_API_URL=http://127.0.0.1:4010/numinos-api   # leave this out to use the live API
```

Keep the key on the server. Never call NUMINOS from browser code.

| Stack | Recipe |
|---|---|
| Any TypeScript server | [Typed client in one file](#typed-client-in-one-file) |
| Next.js | [Route handler](#nextjs-route-handler) |
| Vercel AI SDK | [Tool](#vercel-ai-sdk-tool) |
| FastAPI | [Endpoint](#fastapi-endpoint) |
| OpenAI Agents SDK | [MCP server](#openai-agents-sdk) |
| LangChain | [MCP tools](#langchain) |

## Typed client in one file

Generate the types from the OpenAPI file:

```bash
npx openapi-typescript https://raw.githubusercontent.com/numinosnumerology/numinos/main/spec/openapi.json -o numinos-types.ts
```

`endpoint` decides which fields you must send and which fields come back:

```typescript
// numinos.ts
import type { components } from "./numinos-types";

type Request = components["schemas"]["CalculationRequest"];
type Result = components["schemas"]["CalculationResult"];
type Answer<E, R = Result> = R extends { endpoint: infer All; result: infer Values } ? (E extends All ? Values : never) : never;

const URL = process.env.NUMINOS_API_URL ?? "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api";

export async function numinos<R extends Request>(request: R): Promise<Answer<R["endpoint"]>> {
  const response = await fetch(URL, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-API-Key": process.env.NUMINOS_API_KEY ?? "" },
    body: JSON.stringify(request),
    signal: AbortSignal.timeout(30_000),
  });
  const body = await response.json();
  if (!response.ok) throw new Error(`NUMINOS ${response.status} ${body.error}: ${body.message}`);
  return body.result;
}
```

For retries, error classes and input checks, use the [TypeScript SDK](../../packages/typescript) instead.

## Next.js route handler

Uses `numinos.ts` from above.

```typescript
// app/api/life-path/route.ts
import { numinos } from "./numinos";

export async function POST(request: Request) {
  const { birthDate } = await request.json();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(birthDate ?? "")) {
    return Response.json({ error: "birthDate must be YYYY-MM-DD" }, { status: 400 });
  }
  const result = await numinos({ endpoint: "life-path", birthDate });
  return Response.json({ lifePath: result.reduced });
}
```

## Vercel AI SDK tool

Uses `numinos.ts` from above, with `npm install ai zod`.

```typescript
// tools.ts
import { tool } from "ai";
import { z } from "zod";
import { numinos } from "./numinos";

export const lifePath = tool({
  description: "Pythagorean Life Path number for a birth date. Never work it out yourself.",
  inputSchema: z.object({ birthDate: z.string().regex(/^\d{4}-\d{2}-\d{2}$/) }),
  execute: async ({ birthDate }) => numinos({ endpoint: "life-path", birthDate }),
});
```

## FastAPI endpoint

With `pip install fastapi uvicorn "numinos @ git+https://github.com/numinosnumerology/numinos#subdirectory=packages/python"`.

```python
# main.py
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from numinos import DEFAULT_BASE_URL, AsyncNuminosClient, NuminosApiError, NuminosValidationError

@asynccontextmanager
async def lifespan(app: FastAPI):
    url = os.environ.get("NUMINOS_API_URL", DEFAULT_BASE_URL)
    async with AsyncNuminosClient(os.environ["NUMINOS_API_KEY"], base_url=url) as app.state.numinos:
        yield

app = FastAPI(lifespan=lifespan)

@app.get("/life-path/{birth_date}")
async def life_path(birth_date: str):
    try:
        result = await app.state.numinos.life_path(birth_date)
    except NuminosValidationError as error:
        raise HTTPException(400, str(error))
    except NuminosApiError as error:
        raise HTTPException(502, f"NUMINOS {error.status} {error.code}")
    return {"lifePath": result["reduced"]}
```

## OpenAI Agents SDK

With `pip install openai-agents`. The agent sees the NUMINOS tools and chooses between them.

```python
# agent.py
import asyncio
import os

from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

URL = os.environ.get("NUMINOS_MCP_URL", "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp")

def numinos() -> MCPServerStreamableHttp:
    return MCPServerStreamableHttp(
        name="numinos",
        params={"url": URL, "headers": {"X-API-Key": os.environ["NUMINOS_API_KEY"]}},
        cache_tools_list=True,
    )

async def main() -> None:
    async with numinos() as server:
        agent = Agent(name="Numerologist", instructions="Use NUMINOS for every number.", mcp_servers=[server])
        result = await Runner.run(agent, "What is the Life Path for 1990-05-15?")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
```

## LangChain

With `pip install langchain-mcp-adapters`.

```python
# tools.py
import asyncio
import os

from langchain_mcp_adapters.client import MultiServerMCPClient

URL = os.environ.get("NUMINOS_MCP_URL", "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp")

async def numinos_tools():
    client = MultiServerMCPClient({
        "numinos": {
            "transport": "streamable_http",
            "url": URL,
            "headers": {"X-API-Key": os.environ["NUMINOS_API_KEY"]},
        }
    })
    return await client.get_tools()

if __name__ == "__main__":
    print([tool.name for tool in asyncio.run(numinos_tools())])
```
