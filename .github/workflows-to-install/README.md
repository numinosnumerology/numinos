# Workflows to install

These two files are finished but inactive: the GitHub app that pushed this branch is not allowed to add workflow files. GitHub only runs them from `.github/workflows/`.

With an account that may edit workflows, run:

```bash
mkdir -p .github/workflows
git mv .github/workflows-to-install/ci.yml .github/workflows-to-install/release.yml .github/workflows/
git rm .github/workflows-to-install/README.md
git commit -m "ci: activate the workflows"
```

Do not bring back `build-llms-full.yml`. `ci.yml` fails when `llms-full.txt` is stale, which replaces it.
