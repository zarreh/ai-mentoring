# T7 · CI/CD and the DevOps Loop

**Async, about 60 minutes** · Checked at **Session 8** · **Milestone: every PR is checked by CI, and merging deploys your site automatically**

## Goal

Automate the loop from T4: **continuous integration** (every change is checked the same way, on a clean machine) and **continuous delivery** (every merge to `main` ships). Apply it to your site and your Fridge Chef app.

## Skip if

You have written GitHub Actions workflows with least-privilege permissions and deployed from one. Do the **Exercise** quickly.

## 1. GitHub Actions in five words: event, job, runner, step, action

```yaml
name: CI
on:                       # EVENT: when to run
  pull_request:
permissions:
  contents: read          # what the workflow's token may do (least privilege)
jobs:
  check:                  # JOB
    runs-on: ubuntu-latest            # RUNNER: a fresh Linux machine, thrown away after
    steps:                            # STEPS, in order
      - uses: actions/checkout@v7     # ACTION: someone else's reusable step (get the code)
      - uses: astral-sh/setup-uv@v10.4.2
      - run: make ci                  # your own command
```

Workflows live in `.github/workflows/*.yml`. Results appear on the PR and in the **Actions** tab, with full logs. The runner starts empty every time, which is the point: if it passes there, it does not depend on something lying around on your laptop.

**`make ci` is the whole trick.** The workflow does not know about ruff or pytest; it runs the same `make` target you run locally (`uv sync --locked`, then `make check`). To reproduce a CI failure: run `make ci` yourself.

## 2. CI for your site

Copy `starters/site_ci/.github/workflows/ci.yml` into your site repo. Then make it **required**: in your `protect main` ruleset, add **Require status checks to pass** and pick `check` (it appears after the workflow has run once).

**See it block a PR:** on a branch, break something on purpose (make a summary in `projects.yaml` 300 characters long), push, open a PR. CI goes red and **Merge** is blocked. Read the log, fix it, push again: green. That is the loop working.

## 3. CD for your site: build in CI, stop committing output

Since T5 you commit the generated `docs/` folder. Generated files in Git cause noisy diffs and merge conflicts, and they can drift from the source. Let CI build them instead:

1. Copy `starters/site_ci/.github/workflows/pages.yml`. On every push to `main` it runs `make ci`, then `make build SITE_DIR=_site`, uploads `_site/`, and deploys it.
2. **Settings > Pages > Source: GitHub Actions.**
3. Remove the old output: `git rm -r docs`, add `_site/` and `docs/` to `.gitignore`, and set `SITE_DIR ?= _site` in the `Makefile`.
4. PR, review, merge. Watch the **Deploy site** run, then the site.

Read `pages.yml` line by line. New ideas in it:

| Line | Why |
|---|---|
| `needs: build` | the deploy job waits for the build job |
| `permissions: pages: write, id-token: write` | only this workflow may publish, and only to Pages |
| `concurrency: group: pages` | two quick merges never deploy at the same time |
| `environment: github-pages` | deployments are recorded with their URL (**Deployments** on the repo page) |
| `workflow_dispatch` | a **Run workflow** button to redeploy by hand |

## 4. CI for Fridge Chef

Copy the reference `.github/workflows/ci.yml` into your Fridge Chef repo (it runs `make ci`), and require the `check` status in a ruleset there too. Your tests fake the model, so **CI needs no API key**. Streamlit Community Cloud already redeploys on every push to `main` (its own CD), so a red CI run on a PR now protects your live app.

## 5. Concepts you will meet at work

- **Environments: dev, staging, prod.** Dev is your laptop. **Staging** is a copy of production used to try a release before real users see it (for you: a second Streamlit app deployed from a `staging` branch, with its own secrets). **Prod** is what users touch. GitHub **Environments** can require an approval before a deploy job runs.
- **Secrets in CI.** **Settings > Secrets and variables > Actions**; used as `${{ secrets.OPENAI_API_KEY }}`; masked in logs. Not available to PRs from forks, by design. Prefer tests that do not need them.
- **Pinning actions.** `@v7` is a tag the action's owner can move. Security-sensitive teams pin the full commit hash (`actions/checkout@<40-character sha>`) and let Dependabot propose updates.
- **Dependabot.** **Settings > Code security**: turn on Dependabot alerts and security updates. It opens PRs when a dependency in `uv.lock` has a known vulnerability; your CI then tells you whether the upgrade is safe.
- **Releases.** Tag a version you can point to and roll back to (you tagged `v1.0.0` to submit): `git tag v1.1.0 && git push origin v1.1.0`, then **Releases > Draft a new release** with notes. Bump `version` in `pyproject.toml` to match.
- **Rollback.** The fastest fix for a bad deploy is usually `git revert` on `main`: CI and CD ship the previous behaviour in minutes.

## Security note

A workflow runs code with a token that can act on your repo. Keep `permissions` minimal, use well-known actions only, never `echo` a secret, and never trigger workflows on `pull_request_target` unless you understand why it is dangerous.

## Done when

- [ ] Site: a PR with a deliberate break was blocked by red CI, then fixed.
- [ ] Site: deployed by the **Deploy site** workflow; `docs/` is gone from Git.
- [ ] Fridge Chef: CI runs `make ci` on every PR and is a required check.
- [ ] A `v1.1.0` release on Fridge Chef, with notes on what changed since `v1.0.0`.

## Be ready to answer

1. What is the difference between CI and CD in your two repos?
2. Why does the pages workflow need `id-token: write`, and why does the CI workflow not?
3. Your PR is red but `make check` passes on your laptop. What do you try first? (Hint: `make ci`.)
4. How would you add a staging environment for Fridge Chef?
