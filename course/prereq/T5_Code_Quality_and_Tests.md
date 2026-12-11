# T5 · Code Quality and Tests

**Async, about 60 minutes** · Checked at the start of **C4** · **Milestone: your site is generated from `projects.yaml` by tested Python**

## Goal

Write Python the way reviewers expect: formatted and linted automatically, typed, logged instead of printed, and covered by tests that need no API key. Then use all of it to turn your hand-written page into a generated one.

## Skip if

You write pytest fixtures and parametrised tests routinely, and your editor runs ruff on save. Go straight to the **Exercise**.

## 1. ruff: style and bugs, automatically

```bash
make format     # uv run ruff format . && uv run ruff check --fix .   (changes files)
make lint       # the same checks without changing anything (what CI runs)
```

`ruff format` ends style debates: everyone's code looks the same, so reviews are about logic. `ruff check` finds real bugs: unused imports and variables, undefined names, mutable default arguments, `except:` that swallows everything. The rule sets are chosen in `pyproject.toml` (`select = ["E", "F", "I", "B", "UP"]`). In VS Code install the **Ruff** extension and turn on format on save.

## 2. Type hints

```python
def extract(note: str, model=None) -> IncidentReport: ...
def load_site(path: Path) -> Site: ...
tags: list[str] = []
linkedin: HttpUrl | None = None
```

Hints are documentation the editor checks: autocomplete gets better and many mistakes show up as you type. Pydantic goes further and **enforces** them at run time, which is why the course uses it for LLM output and config.

## 3. Logging, not print

```python
import logging
logger = logging.getLogger(__name__)
logger.info("extracted category=%s in %.2fs", report.category, seconds)
```

Logs carry a level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) you can turn up or down without editing code (`LOG_LEVEL=DEBUG`), a timestamp and the module name, and they go wherever the platform collects them. `print` is for a CLI's actual output. Never log secrets or whole user inputs that may contain personal data.

## 4. pytest

Read the reference tests in `starters/ai_app_reference/tests/` first. The patterns:

| Pattern | Where to see it |
|---|---|
| A plain test: arrange, act, `assert` | `test_extractor.py` |
| One test, many cases: `@pytest.mark.parametrize` | `test_schema.py` |
| Expect an error: `with pytest.raises(ValidationError):` | `test_schema.py` |
| **Fixtures**: shared setup, injected by argument name, defined in `conftest.py` | `fake_model`, `sample_report` |
| `tmp_path`: a fresh temporary folder per test | `tests/test_build.py` (site) |
| `monkeypatch`: set env vars or replace functions for one test only | `conftest.py`, `test_ui.py` |
| **Faking the LLM** | `FakeModel` in `conftest.py`; `app.dependency_overrides` in `test_api.py` |

**What to test in an LLM app.** Not the model's wisdom (that is evaluation, C5): test **your** code around it. That the schema rejects bad values. That the note is sent inside delimiters with the "data, not instructions" rule. That a too-short request is rejected *before* the model is called (`fake_model.calls == []`). That the UI's password gate holds. All of it free, offline and in about a second, so you run it on every change.

```bash
make test                       # all tests
uv run pytest -k schema         # only tests whose name contains "schema"
uv run pytest -x                # stop at the first failure
uv run pytest --lf              # rerun only what failed last time
```

## Exercise: generate your site

Copy from `starters/site_build/` into your site repo, on a branch:

```
build.py               finish the TODOs
projects.yaml          move your content here (profile + projects)
templates/index.html.j2   start from the starter's; bring over anything you added in T3
static/style.css       your current style.css
tests/test_build.py    the specification: do not edit
```

Compare the starter's `pyproject.toml` with yours from T4 and add the missing `[tool.pytest.ini_options]` (`pythonpath = ["."]` lets tests `import build` in a flat project) and `[tool.ruff]` sections.

1. `make test`: 9 failures. Read each test: it tells you exactly what to build.
2. Finish `Project` in `build.py` (fields and limits are in its docstring; copy how `Profile` forbids unknown keys).
3. Finish `load_site` (`yaml.safe_load`, then `Site.model_validate`), `render` (Jinja2 with **autoescape** on, projects newest first) and `build` (write `index.html`, copy `static/`).
4. `make check` green. `make serve` and look at `http://localhost:8000`.
5. Publish: delete the old root `index.html` and `style.css` (they now live in `templates/` and `static/`), commit the generated `docs/` folder, and set **Settings > Pages > Source: Deploy from a branch, `main`, `/docs`**. In T7 CI takes over the building and `docs/` leaves Git for good.
6. PR, review, merge. Your partner checks: does `make check` pass on their machine?

From now on, adding a project means editing `projects.yaml` and running `make build`. A typo in a key, a summary that is too long, or a broken URL fails loudly instead of shipping.

## Security note

Autoescape matters: without it, a project title containing `<script>` would run in every visitor's browser (cross-site scripting). The test `test_render_escapes_html` keeps it switched on. `yaml.safe_load` (never `yaml.load`) refuses YAML that tries to create arbitrary Python objects.

## Done when

- [ ] `make check` passes in your site repo: 9 tests green, lint clean.
- [ ] The live site is generated from `projects.yaml` and served from `/docs`.
- [ ] Your P2 repo's tests run with `make test` and need no API key.

## Be ready to answer

1. What does a fixture give you that a helper function does not?
2. Name three things worth testing in an LLM app that need no model at all.
3. Why is `"<script>" not in html` a test and not just a hope?
