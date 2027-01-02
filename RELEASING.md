# Releasing

Both SDKs share one version. Pushing a `vX.Y.Z` tag runs every check, publishes `numinos` to npm and PyPI, and creates the GitHub Release. The registries trust this repository's workflow directly (OIDC), so no token is stored anywhere and every file gets signed provenance.

## Each release

1. Collect notes under "Unreleased" in `CHANGELOG.md` as changes are merged.
2. Set the version and check everything:

   ```bash
   python3 scripts/bump-version.py 1.0.1
   bash scripts/validate.sh
   ```

3. Open a pull request and merge it when CI is green.
4. Tag `main`:

   ```bash
   git checkout main && git pull
   git tag v1.0.1 && git push origin v1.0.1
   ```

5. Approve the `npm` and `pypi` jobs on the Actions page.
6. Check the result from outside:

   ```bash
   npm view numinos version
   pip index versions numinos
   ```

Which number to raise:

| Change | Version |
|---|---|
| Fix, docs, types that only get more exact | patch |
| New method, option or endpoint | minor |
| Anything that breaks working code, including dropping a Node or Python version | major |

The API has its own version, in `spec/openapi.json`.

## First release

Do these once, in this order. npm cannot trust a workflow for a package that does not exist yet, so a release candidate goes up by hand first. Version 1.0.0 itself is then built and signed by GitHub.

1. **GitHub**: in [Settings → Environments](https://github.com/numinosnumerology/numinos/settings/environments) create `npm` and `pypi`. In each, add yourself as required reviewer and limit deployment to tags matching `v*`.
2. **PyPI**: with two-factor sign-in on, open [Publishing](https://pypi.org/manage/account/publishing/) and add a pending publisher: project `numinos`, owner `numinosnumerology`, repository `numinos`, workflow `release.yml`, environment `pypi`. This does not reserve the name.
3. **npm**: with two-factor sign-in on, and the file `numinos-1.0.0-rc.1.tgz` in the current folder:

   ```bash
   npm install -g npm@latest
   npm login
   npm publish ./numinos-1.0.0-rc.1.tgz --access public --tag next
   npm trust github numinos --file release.yml --repo numinosnumerology/numinos --env npm --allow-publish
   ```

   Go on to step 4 the same day: npm removes a new trusted publisher that has not published within 2 days.
4. Merge the release pull request, then tag `v1.0.0` as above and approve both jobs.
5. **npm**: in the package settings, under Publishing access, choose "Require two-factor authentication and disallow tokens". From then on only the workflow, or you with two-factor sign-in, can publish.

To build the release candidate again: copy `packages/typescript`, change `1.0.0` to `1.0.0-rc.1` in `package.json` and `VERSION`, then run `npm ci && npm run build && npm pack`.

## The release gate

No version can be published until every benchmark has passed against the live API. The release workflow and `npm publish` both run `scripts/check-repo.py --release`, which refuses while any vector in `benchmarks/golden-vectors.json` is unverified or has no recorded answer. To pass it, with a key in `NUMINOS_API_KEY`:

```bash
python3 benchmarks/run_eval.py --record --update-verified
python3 benchmarks/check_parity.py
```

The first command marks each vector as verified or not, in both directions. If a benchmark fails, find out which side is wrong before changing the expected value. The second checks that REST and MCP agree. Update [docs/verification.md](docs/verification.md) after each live run.

## When something goes wrong

- **One registry failed:** fix the cause and re-run the failed jobs. A version that is already published is skipped.
- **The tag was wrong and nothing was published:** delete the tag, fix, and tag again.
- **A bad version is out:** publish a fixed patch version first. Then run `npm deprecate numinos@1.0.1 "Use 1.0.2"` and yank the version on PyPI. Never delete a version: that breaks installed projects, and its number cannot be used again.
- **The API address has to move:** keep the old address working. Installed versions keep calling it.

## MCP Registry

`server.json` uses the name `io.github.numinosnumerology/numinos`, so a GitHub sign-in is the only proof needed. Install [mcp-publisher](https://github.com/modelcontextprotocol/registry/releases), then from the root of this repository:

```bash
mcp-publisher login github
mcp-publisher publish
```

Publish again only when `server.json` changes, with a higher `version` in it.

## DOI

Optional. Sign in to [Zenodo](https://zenodo.org) with GitHub and switch on `numinosnumerology/numinos` *before* a tag. Zenodo then archives each GitHub Release and gives it a DOI. Check the license on the Zenodo record: only `packages/` and `examples/` are open source. Then add the DOI to `CITATION.cff` and [docs/citing-numinos.md](docs/citing-numinos.md).
