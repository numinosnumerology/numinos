import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { NuminosClient, NuminosValidationError } from '../src/index';

// The Python SDK runs the same file, so the two cannot drift apart.
const contract = JSON.parse(readFileSync(new URL('../../contract-cases.json', import.meta.url), 'utf8'));
const KEY = 'nmk_test';
const ORDER: Record<string, string[]> = {
  lifePath: ['birthDate'], destiny: ['fullName'], vortex: ['number'], personalYear: ['birthDate', 'targetYear'],
};

function stub(result: unknown) {
  const fn = vi.fn(async (_url: string, _init: RequestInit) => new Response(JSON.stringify({ result })));
  vi.stubGlobal('fetch', fn);
  return fn;
}
const invoke = (method: string, args: unknown[]) =>
  (new NuminosClient(KEY) as unknown as Record<string, (...a: unknown[]) => Promise<unknown>>)[method]!(...args);

afterEach(() => vi.unstubAllGlobals());

describe('shared contract', () => {
  for (const c of contract.cases) {
    it(`${c.method}(${JSON.stringify(c.args)})`, async () => {
      const fetchMock = stub(c.result ?? { any: 1 });
      expect(await invoke(c.method, c.args)).toEqual(c.result ?? { any: 1 });
      expect(JSON.parse(fetchMock.mock.calls[0]![1].body as string)).toEqual(c.request);
    });
  }
  for (const c of contract.invalid) {
    it(`refuses ${c.method} ${JSON.stringify(c.args).slice(0, 90)}`, async () => {
      const fetchMock = stub({});
      const args = ORDER[c.method] ? ORDER[c.method]!.map((n) => c.args[n]) : [c.args];
      const error = await invoke(c.method, args).catch((e) => e);
      expect(error).toBeInstanceOf(NuminosValidationError);
      expect(error.field).toBe(c.field);
      expect(fetchMock).not.toHaveBeenCalled(); // a refused input never costs a call
    });
  }
});
