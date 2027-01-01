/**
 * Reading App Example — minimal personal-readings API in TypeScript.
 *
 * Dry-run (no key, mocked responses):
 *   npm run dry-run
 * Live (requires NUMINOS_API_KEY, nmk_...):
 *   npm start
 *
 * Real apps should call NUMINOS from a server route, not the browser:
 * the API key must never ship in client-side code.
 */

interface ReadingRequest {
  fullName: string;
  birthDate: string;
}

interface ReadingResponse {
  lifePath: number;
  destiny: number;
  soulUrge: number;
  personality: number;
  summary: string;
}

const DRY_RUN = process.argv.includes("--dry-run");
const apiKey = DRY_RUN ? "" : process.env.NUMINOS_API_KEY ?? "";

function requireKey(): string {
  if (!apiKey) {
    console.error("Set NUMINOS_API_KEY (nmk_...) or pass --dry-run.");
    process.exit(1);
  }
  return apiKey;
}

// Mock responses shaped like the production API (see docs/endpoints.md).
function mockReading(): ReadingResponse {
  return {
    lifePath: 7,
    destiny: 6,
    soulUrge: 3,
    personality: 9,
    summary: "Simulated reading (dry-run). Wire the real API for actual values.",
  };
}

async function getReading(req: ReadingRequest): Promise<ReadingResponse> {
  if (DRY_RUN) return mockReading();

  const res = await fetch(
    "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api",
    {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-API-Key": requireKey() },
      body: JSON.stringify({ endpoint: "full-profile", ...req }),
    },
  );
  if (!res.ok) {
    const err = await res.json().catch(() => ({ message: res.statusText }));
    throw new Error(`NUMINOS ${res.status}: ${(err as { message?: string }).message}`);
  }
  const data = await res.json();
  const r = data.result;
  return {
    lifePath: r.lifePath.number,
    destiny: r.destiny.number,
    soulUrge: r.soulUrge.number,
    personality: r.personality.number,
    summary: `Life Path ${r.lifePath.number}, Destiny ${r.destiny.number}, Soul Urge ${r.soulUrge.number}, Personality ${r.personality.number}`,
  };
}

async function main() {
  const reading = await getReading({ fullName: "Ada Lovelace", birthDate: "1815-12-10" });
  console.log(`Reading for Ada Lovelace (born 1815-12-10):\n`);
  console.log(`  Life Path:   ${reading.lifePath}`);
  console.log(`  Destiny:     ${reading.destiny}`);
  console.log(`  Soul Urge:   ${reading.soulUrge}`);
  console.log(`  Personality: ${reading.personality}`);
  console.log(`\n  ${reading.summary}`);
}

main().catch((e) => {
  console.error(`fatal: ${e instanceof Error ? e.message : e}`);
  process.exit(1);
});
