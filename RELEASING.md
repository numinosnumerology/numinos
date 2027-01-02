# Releasing

Pushing a `vX.Y.Z` tag runs all checks, publishes both SDKs and creates the GitHub Release. No npm or PyPI token is stored in GitHub.

## One-time setup

1. **GitHub**: in Settings → Environments create `npm` and `pypi`. Add yourself as required reviewer if you want to approve each publish.
2. **npm**: a package must exist before npm lets you add a trusted publisher, so publish the first version by hand:

   ```bash
   cd packages/typescript
   npm login
   npm ci && npm run build && npm publish --access public
   ```

   Then open the package settings on npmjs.com and add a trusted publisher: GitHub Actions, owner `numinosnumerology`, repository `numinos`, workflow `release.yml`, environment `npm`.
3. **PyPI**: under Your account → Publishing add a *pending* publisher: project `numinos`, owner `numinosnumerology`, repository `numinos`, workflow `release.yml`, environment `pypi`. The first tag creates the project.

4. **DOI** (optional): sign in to [Zenodo](https://zenodo.org) with GitHub and switch on `numinosnumerology/numinos` *before* the first tag. Zenodo then archives each GitHub release and gives it a DOI. Check the licence on the Zenodo record: it must not say the whole repository is open source, because only `packages/` and `examples/` are. Then add the DOI to `CITATION.cff` and [docs/citing-numinos.md](docs/citing-numinos.md).

## The release gate

No version can be published until every benchmark has passed against the live API. The release workflow and `npm publish` both run `scripts/check-repo.py --release`, which refuses while any vector in `benchmarks/golden-vectors.json` is unverified or has no recorded answer. To pass it, with a key in `NUMINOS_API_KEY`:

```bash
python3 benchmarks/run_eval.py --record --update-verified
```

The command marks each vector as verified or not, in both directions. If a benchmark fails, find out which side is wrong before changing the expected value. Update [docs/verification.md](docs/verification.md) after each live run.

Then check that REST and MCP agree:

```bash
python3 benchmarks/check_parity.py
```

## Each release

1. Set the same version in `packages/typescript/package.json`, `VERSION` in `packages/typescript/src/index.ts`, `packages/python/pyproject.toml` and `__version__` in `packages/python/src/numinos/_core.py`. Run `npm install` in `packages/typescript` to update its lockfile.
2. Move the "Unreleased" notes in `CHANGELOG.md` under the new version.
3. Run `bash scripts/validate.sh`, then merge to `main` with CI green.
4. Tag it:

   ```bash
   git tag v1.0.1 && git push origin v1.0.1
   ```

If one registry fails, fix the cause and re-run the failed jobs. A version that is already published is skipped.

After the first release, remove the "not yet published" notes from the README files, `llms.txt` and `skills/numinos/SKILL.md`.

## MCP Registry

`server.json` uses the name `com.numinosnumerology/mcp`, which requires proving that you own `numinosnumerology.com`. Create an Ed25519 key, publish its public half as a TXT record on the domain itself (`v=MCPv1; k=ed25519; p=<PUBLIC_KEY>`), then:

```bash
mcp-publisher login dns --domain=numinosnumerology.com --private-key-file=<PATH_TO_KEY_FILE>
mcp-publisher publish
```

Keep the key file outside this repository. Full steps: https://modelcontextprotocol.io/registry/authentication
