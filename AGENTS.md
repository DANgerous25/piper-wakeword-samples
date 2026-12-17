
<!-- dependency-security:start -->
## Dependency Security (Dependabot)

GitHub Dependabot tracks known vulnerabilities in this repo's dependencies. Check it at the start of every session and before any release.

### Check at session start

```bash
# Open alerts: number, severity, ecosystem, package, manifest, fixed version, scope
gh api --paginate "repos/{owner}/{repo}/dependabot/alerts?state=open&per_page=100" \
  --jq '.[] | [.number, .security_advisory.severity, .dependency.package.ecosystem, .dependency.package.name, .dependency.manifest_path, (.security_vulnerability.first_patched_version.identifier // "no fix"), .dependency.scope] | @tsv'

# Open Dependabot pull requests
gh pr list --author app/dependabot
```

Report the open count by severity to the user in one line (e.g. "Dependabot: 2 critical, 5 high, 11 other"). If the API says alerts are disabled, say so and continue.

### What to do

1. **Critical or high, runtime scope:** propose fixing these before feature work. Fix them in their own commit(s), separate from feature changes: `fix(deps): bump <pkg> to <version> (Dependabot #<n>, <CVE/GHSA>)`.
2. **Development scope (build tools, test libs, dev servers):** lower priority. Batch them into one `chore(deps):` commit when convenient. Exception: a dev server that is started with `--host` or reachable over the network counts as runtime.
3. **Medium/low:** batch with routine maintenance. Don't interrupt the user's task for these.
4. **If a Dependabot PR already exists:** check it out, run the build and tests, and report the result. Don't merge it without the user's OK. If it's broken, fix forward on that branch or make the bump yourself on a feature branch.

### How to bump

- **Python (uv):** `uv lock --upgrade-package <pkg>` then `uv sync`. If a constraint in `pyproject.toml` blocks the fixed version, widen it to the smallest range that allows it. For a transitive dependency, upgrade the parent package that pulls it in; check with `uv tree --invert --package <pkg>`.
- **npm:** `npm install <pkg>@<fixed-version>` for direct deps. For transitive ones, try `npm update <parent>` first, then an `overrides` entry in `package.json` as a last resort. `npm audit fix` is fine; never use `npm audit fix --force` without asking.
- **Cargo:** `cargo update -p <crate> --precise <version>`.
- **GitHub Actions:** bump the action's version tag in `.github/workflows/*.yml`.

After every bump: run the build and the test suite, and check the lockfile changed as expected. Push to the default branch only through the user's normal flow. Dependabot rescans and closes the alert automatically when the fixed version reaches the default branch.

### Rules

- Never cross a major version silently. If the fix needs a major bump, say so, summarise the breaking changes, and ask first.
- Never dismiss alerts, edit `dependabot.yml` to hide them, or turn Dependabot off. If an alert doesn't apply (e.g. code path unused), write that down in `.memory/DECISIONS.md` and tell the user; the user decides whether to dismiss it.
- If there's no fixed version yet, record the alert in `.memory/TODO.md` with the advisory link, and note any mitigation (e.g. keep a dev server on localhost).
- Never paste tokens, keys or `.env` contents into commits, PRs or alerts output.
- At session end, add a line to `.memory/SESSION.md`: alerts fixed, alerts remaining, anything blocked.
<!-- dependency-security:end -->
