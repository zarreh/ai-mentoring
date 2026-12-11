# T4 · Anatomy of an App Repo (DevOps for App Development)

**Live session, 60 minutes, between C3 and C4** · **Milestone: your site has a `pyproject.toml` and a `Makefile`; your Project 2 app is restructured into a professional layout**

## Goal

Know how a real Python AI application is laid out, configured and run day to day, and why. After this unit you can open any professional repository and find your way around in five minutes, and every project you build from now on starts in this shape.

Course notebooks keep things simple on purpose (one `requirements.txt`, scripts next to notebooks). Real teams do not work that way. This unit is the bridge.

**Reference repo:** `starters/ai_app_reference/` (also published by your mentor as `incident-extractor-reference`). It is the C3 incident extractor rebuilt properly. Open it next to this guide.

## Session plan

| Min | Block |
|---|---|
| 0-10 | Tour of the reference repo: `make`, `make install`, `make check`, `make run-ui` |
| 10-20 | `pyproject.toml` and `uv.lock`, line by line |
| 20-30 | Layouts: flat vs `src/` vs `app/`; packages and imports |
| 30-40 | Settings and secrets; the `Makefile`; pre-commit |
| 40-50 | The DevOps loop |
| 50-60 | Start the exercise; homework |

## 1. The tour

```bash
git clone git@github.com:<mentor>/incident-extractor-reference.git
cd incident-extractor-reference
make                 # lists every target: the README of what you can do
make install         # .venv with exact versions + git hooks
make check           # lint + 10 tests, no API key needed
cp .env.example .env # add your key, then:
make run-cli
make run-ui          # same code, a web front end
make run-api         # same code, an HTTP front end at /docs
```

```
pyproject.toml           what the project is, its dependencies, tool settings
uv.lock                  exact version of every package (generated, committed)
.python-version          the Python version
Makefile                 every common task as `make <target>`
.env.example             settings to copy into .env (committed); .env is git-ignored
.pre-commit-config.yaml  checks that run on every commit
streamlit_app.py         thin entry file for Streamlit
src/incident_extractor/  THE PACKAGE: all real code lives here
  settings.py  schema.py  extractor.py  api.py  ui.py  cli.py
tests/                   the LLM is faked: tests are free, fast and offline
Dockerfile  compose.yaml containers (T8)
.github/workflows/ci.yml CI (T7)
```

The design idea: **one core, thin edges.** `extractor.py` is the only module that talks to the LLM. The API, the UI and the CLI are a few lines each and all call `extract()`. To change the prompt you edit one place; to test the logic you test one function.

## 2. `pyproject.toml`

One file, standardised across the Python world, read by many tools. Open the reference one:

| Section | What it says | Who reads it |
|---|---|---|
| `[project]` | name, version, `requires-python`, **`dependencies`** (what the app needs to run) | uv, pip, every packaging tool |
| `[project.scripts]` | commands to install: `incident-extract = "incident_extractor.cli:main"` | the installer: after `uv sync`, `uv run incident-extract` works |
| `[dependency-groups]` | `dev`: tools only developers need (pytest, ruff, pre-commit). Never shipped to production | uv |
| `[build-system]` | how to turn `src/incident_extractor` into an installable package (`uv_build`) | uv, pip |
| `[tool.ruff]`, `[tool.pytest.ini_options]` | each tool's settings, instead of a dozen config files | ruff, pytest |

**Ranges in `pyproject.toml`, exact versions in `uv.lock`.** `dependencies` says `langchain[openai]>=1.5,<2` ("any compatible version"). `uv lock` resolves that to one exact version of every package, including the ones you never asked for (there are over 100 here), and writes them to `uv.lock`. Commit it: then you, your teammates, CI and Docker all install **exactly** the same thing. Never edit it by hand.

| Command | What it does |
|---|---|
| `uv add httpx` | add a dependency: edits `pyproject.toml`, updates `uv.lock`, installs |
| `uv add --dev pytest` | add a developer-only tool |
| `uv remove httpx` | remove one |
| `uv sync` | make `.venv` match `uv.lock` exactly (installs your project too) |
| `uv sync --locked` | the same, but fail if `uv.lock` is out of date (CI uses this) |
| `uv lock --upgrade` | move to the newest versions the ranges allow (then run the tests!) |
| `uv run <cmd>` | run inside the project's `.venv` without activating it |

**And `requirements.txt`?** The older way: a flat list, no dev/prod split, no lock unless you pin by hand (the course's `requirements.txt` pins by hand). You will still meet it everywhere, and some platforms want it. `uv export --format requirements.txt` produces one from the lock.

## 3. Project layouts

| Layout | Looks like | Use it for |
|---|---|---|
| **Flat** | `app.py`, `utils.py` at the top | Scripts, notebooks, small one-file tools, the course folders, your portfolio's `build.py` |
| **`src/` layout** | `src/<package>/...` + `tests/` | Most applications and every library. The default of `uv init --package` |
| **`app/` layout** | `app/main.py`, `app/api/`, `app/core/`, `app/models/` | The common convention for FastAPI services (you will see it in FastAPI's docs and templates) |

**Why `src/`?** With a flat layout, `import mypackage` works only because Python happens to look in the current folder. Tests then pass on your machine and fail in CI, Docker or for a teammate who runs from another folder. With `src/`, the code is importable **only once installed** (`uv sync` installs it in editable mode: your edits apply immediately). If an import is broken, you find out at once, everywhere. It also stops `tests/` or scripts from accidentally importing half-finished files.

**Packages and imports:**

- A **module** is one `.py` file. A **package** is a folder of modules with an `__init__.py`.
- Use **absolute imports**: `from incident_extractor.schema import IncidentReport`. They work from anywhere once the package is installed.
- The distribution name has dashes (`incident-extractor`, on `pyproject.toml` and PyPI); the import name has underscores (`incident_extractor`).
- **Entry points** are how you start it: `[project.scripts]` for a CLI, `fastapi dev src/.../api.py` for the API, a thin `streamlit_app.py` for Streamlit (which needs a file to run).

`app/` and `src/` are not rivals: a FastAPI service is often `src/myservice/` with `api/`, `core/`, `models/` subpackages inside. What matters is one importable package, thin entry points, and tests outside the package.

## 4. Settings and secrets

`settings.py` gathers **all** configuration in one typed class (`pydantic-settings`). Each field is read from the environment variable of the same name, with a default:

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    openai_api_key: SecretStr | None = None      # SecretStr: shows as '**********' in logs and errors
    llm_model: str = "openai:gpt-5.4-mini"       # change models without touching code: LLM_MODEL=ollama:llama3.2
    max_note_chars: int = 4000                   # MAX_NOTE_CHARS=2000 is converted to an int and validated
```

The same code runs everywhere; only the environment changes:

| Where | Settings come from |
|---|---|
| Your laptop | `.env` (git-ignored) |
| Tests | fixed values set in `tests/conftest.py`; never your real key |
| CI | GitHub **Secrets** (T7) |
| Streamlit Cloud | the app's **Secrets** box (root-level secrets become environment variables) |
| Docker | `env_file: .env` or `-e` at run time, never baked into the image (T8) |

`.env.example` is committed and lists every setting with a fake value, so a new teammate knows what to fill in. This is the "config in the environment" rule from the widely quoted **Twelve-Factor App** (12factor.net).

## 5. The `Makefile`: the project's front door

```make
test:  ## Run the tests (no API key needed)
	uv run pytest
```

A **target** (`test`), a description after `##` (shown by `make`), and the commands, indented with a **tab** (spaces cause `missing separator`). `make test` runs it; `make check` runs `lint` then `test`; `make` alone lists everything.

Why bother when `uv run pytest` is short? Because:

- **One vocabulary** for every project: `make install`, `make check`, `make run-ui`. A new teammate (or you, in six months) needs no README archaeology.
- **CI runs the same thing you run.** The workflow in T7 is literally `make ci`. "Works on my machine" and "works in CI" stop being different claims.
- The long commands live in one place: `docker build -t incident-extractor .` becomes `make docker-build`.

`make` is a 1970s build tool; we use only its "named shortcuts" feature. On Windows it runs in WSL. Alternatives you may meet: `just` (a modern `make`-like runner), `nox`/`tox` (Python test automation), task sections in `pyproject.toml`. The idea is the same.

## 6. pre-commit: checks before every commit

`make install` runs `pre-commit install`, which hooks `.pre-commit-config.yaml` into Git. Now every `git commit` first:

- fixes trailing whitespace and missing final newlines, and validates TOML and YAML;
- runs `ruff` (lint with auto-fix, then format);
- runs **gitleaks**, which refuses commits containing things that look like API keys.

A failed hook stops the commit and often fixes the file for you: look at the change, `git add` it, commit again. `uv run pre-commit run --all-files` runs every hook on demand. The same checks run in CI anyway; pre-commit just tells you 3 minutes earlier and costs nothing.

## 7. The DevOps loop

Everything above, plus the next three units, exists to make this loop fast and safe:

```
  plan (issue) ─> branch ─> code ─> make check ─> commit (pre-commit) ─> push ─> PR
       ^                                                                          │
       │                                                                          v
  watch: logs,     <─  deploy  <─  build artifact  <─  merge  <─  review  <─  CI (make ci)
  errors, cost         (T7)        (site files or
                                   Docker image, T8)
```

| Stage | Tool in this course | Unit |
|---|---|---|
| Plan | GitHub issues | T3 |
| Code, in a standard layout | `pyproject.toml`, `src/`, settings | T4 |
| Check locally | `make check`, pre-commit | T4, T5 |
| Review | pull requests, rulesets | T3 |
| Integrate (CI) | GitHub Actions running `make ci` | T7 |
| Build | site files, Docker images | T7, T8 |
| Deploy (CD) | GitHub Pages, Streamlit Cloud, a VPS | T7, T9 |
| Operate | logs (`LOG_LEVEL`), usage limits, cost logs (C2) | T8, later tiers |

**DevOps** is the practice of one team owning this whole loop: the people who write the code also ship and run it. The measures that matter: how often you can ship, how long a change takes to reach users, how often a change breaks something, and how fast you recover. Automation (`make`, CI, containers) is what makes all four better.

## Exercise (start in the session, finish as homework)

**A. Your site gets a project file.** In your site repo, on a branch:

```bash
uv init --bare --name portfolio-site --python 3.12
uv add jinja2 pydantic pyyaml
uv add --dev pytest ruff
```

Add `[tool.uv]` `package = false` to `pyproject.toml` (the site is a script project, not a package), copy `Makefile` from `starters/site_build/`, and commit `pyproject.toml`, `uv.lock` and `Makefile` (`.venv/` must stay ignored). `make install` and `make lint` work now; `test` and `build` come alive in T5. Open a PR; your partner reviews.

**B. Restructure your Project 2 app** into the reference shape, in a PR on your P2 repo:

1. `uv init --package <your-app-name> --python 3.12` in a scratch folder and look at what it makes. Then in your P2 repo create `src/<your_package>/` and move the code in: `schema.py`, `extractor.py` (the only module that calls the model), `settings.py`, `ui.py`.
2. `pyproject.toml` with `[project]`, `dependencies`, a `dev` group, `[build-system]`, `[tool.ruff]`, `[tool.pytest.ini_options]` (use `uv add`, do not type versions). Delete `requirements.txt`.
3. A thin `streamlit_app.py` at the root calling `ui.main()`.
4. `.env.example`, `Makefile` (start from the reference one), `.pre-commit-config.yaml`, then `make install`.
5. Your old test from Homework 3 moves to `tests/` and must pass with `make check`.
6. Redeploy on Streamlit Community Cloud (same main file path `streamlit_app.py`; it installs from `uv.lock`) and check the live app still works. If the deploy log shows `ModuleNotFoundError: No module named '<your_package>'`, the platform installed the dependencies but not your package: add `import sys; sys.path.insert(0, "src")` as the first line of `streamlit_app.py`, push, and tell your mentor.

## Security note

The layout is also a security tool: secrets come only from settings, `.env` is ignored, `.env.example` holds fakes, gitleaks guards every commit, `SecretStr` keeps keys out of logs, and tests never see your real key.

## Done when

- [ ] Your site repo has `pyproject.toml`, `uv.lock` and a `Makefile`, merged through a reviewed PR.
- [ ] Your P2 repo uses the `src/` layout, `make check` passes, pre-commit runs on commit, and the deployed app still works.

## Be ready to answer

1. What is in `pyproject.toml` that is not in `uv.lock`, and the other way round? Which do you edit?
2. Why does the `src/` layout catch import bugs that a flat layout hides?
3. Where does `OPENAI_API_KEY` come from on your laptop, in tests, in CI and on Streamlit Cloud?
4. Why does CI run `make ci` instead of its own list of commands?
5. Draw the DevOps loop and say which unit covers each step.
