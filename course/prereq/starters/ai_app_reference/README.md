# Incident Extractor (reference app repo)

Paste a messy shift note, get a validated incident report. The same code serves three front ends: an HTTP API (FastAPI), a web UI (Streamlit) and a command line.

This repo is the **shape** every course project from here on follows. Read it with Tier 0 guide T4.

## Quick start

```bash
cp .env.example .env      # then put your OpenAI key in .env
make install              # .venv + exact versions from uv.lock + git hooks
make check                # lint + tests (no API key needed)
make run-ui               # http://localhost:8501
make run-api              # http://127.0.0.1:8000/docs
make                      # list every target
```

## Layout

```
pyproject.toml           what the project is, its dependencies, tool settings
uv.lock                  exact version of every package (commit it; never edit by hand)
.python-version          Python version uv uses
Makefile                 every common task as `make <target>`
.env.example             settings to copy into .env (committed); .env itself is git-ignored
.pre-commit-config.yaml  checks that run on every commit
streamlit_app.py         thin entry file for Streamlit (local and Community Cloud)
src/incident_extractor/  the package: all real code lives here
  settings.py            configuration from environment variables
  schema.py              the IncidentReport data contract
  extractor.py           the only module that talks to the LLM
  api.py  ui.py  cli.py  three thin front ends over extractor.extract()
tests/                   pytest; the LLM is faked, so tests are free and offline
Dockerfile  compose.yaml container image; API + UI together
.github/workflows/ci.yml GitHub Actions: `make ci` on every PR
```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `OPENAI_API_KEY` | none | Hosted model key. Local: `.env`. Cloud: the platform's secrets box |
| `LLM_MODEL` | `openai:gpt-5.4-mini` | Any `init_chat_model` name, e.g. `ollama:llama3.2` |
| `APP_PASSWORD` | none | If set, the UI asks for it. Always set it on a public deployment |
| `MAX_NOTE_CHARS` | `4000` | Longest note accepted (API and UI) |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` |

## Deploy the UI to Streamlit Community Cloud

Main file path: `streamlit_app.py`. Community Cloud finds `uv.lock` and installs from it. In **Advanced settings > Secrets** put `OPENAI_API_KEY = "..."` and `APP_PASSWORD = "..."`; root-level secrets also become environment variables, which is where `settings.py` reads them.

## Run in containers

```bash
make docker-up          # builds the image, runs the API on :8000 and the UI on :8501, reads .env
make docker-down
```
