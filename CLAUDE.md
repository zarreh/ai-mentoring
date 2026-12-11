# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Project: Private AI Engineering Mentoring Program (Al Zarreh)

Read HANDOFF.md first (status, next steps, live-run checklist), then course/SESSION_PLAN.md (what each notebook must cover).

## Layout
- `business/`: PRIVATE (master plan, pricing, pilot). Never copy into `course/` or a student repo.
- `course/`: student-facing. Notebooks in `session_c1/` (01-04), `session_c2/` (05-06), `session_c3/` (07-09). Tier 0 (prerequisites) in `prereq/`: markdown guides T0-T9 plus starter repos, not generated; the reference app and site starter are tested with their own `make check`. Notebooks install from `../requirements.txt`, so run them from their session folder.
- `archive/`: old drafts, generator/test tools, and `solutions/` (mentor answers, e.g. T5 `build.py`). Not for students. Keep `tools/` and `solutions/`; delete the drafts once the notebooks are verified live.
- Not a git repo.

## Commands
- Environment: `.venv/` at the root (uv, Python 3.12, seeded with pip so the notebooks' `%pip` cell works). Rebuild: `uv venv --seed --python 3.12 .venv && uv pip install --python .venv -r course/requirements.txt nbformat`. Run tools with `.venv/bin/python`.
- Regenerate notebooks: `python archive/tools/gen_final.py course` (01-06), `python archive/tools/gen_c3.py course` (07-09); run from `archive/tools` or with it on `PYTHONPATH` (they import `nbkit.py`). Needs `nbformat`; with no argument they write to `./out`. Careful: 01 and 02 in `course/` carry Al's hand edits not yet in `gen_final.py`.
- Test one notebook against stub models (no API key or Ollama needed): `python archive/tools/sim_final.py course/session_c2/05_Structured_Output.ipynb`. It fakes the hosted model, ChatOllama, structured output and tiktoken, then executes every cell; needs the `course/requirements.txt` packages installed.
- Live run: real `OPENAI_API_KEY` in `course/.env`, plus `ollama pull llama3.2` and `ollama pull qwen3:4b`.

## How the notebooks are built
- `archive/tools/gen_final.py` is the source for notebooks 01-06 and `gen_cN.py` for each later session; shared pieces live in `nbkit.py`. Each notebook is a block of `nb.md(...)` / `nb.code(...)` calls ending in `nb.save()`. Shared pieces (`header()`, `INSTALL`, `SETUP` with the model names) are defined once in `nbkit.py`. App files are written with `%%writefile` cells; `sim_final.py` handles those.
- Regenerating overwrites the .ipynb files, so a hand edit to a notebook is lost unless it is also made in `gen_final.py`. Keep the two in sync.
- Notebook 06 writes a Homework 2 starter script and pytest test (strings inside `gen_final.py`); `sim_final.py` also runs that test.
- When the live APIs behave differently, update the fakes in `sim_final.py` too, or the stub run stops reflecting reality.

## Working rules
- Change notebooks only when Al asks. New sessions (C3 onward): confirm topics with Al before building.
- Sessions are 60 to 90 minutes and cover two or three notebooks of 20 to 30 minutes each.
- VS Code (local Jupyter), not Colab. First code cell: `%pip install -q -r ../requirements.txt` (pinned; no `-U`).
- Keys in `course/.env` (template `.env.example`), loaded with `load_dotenv()`. `.env` is git-ignored.
- LangChain 1.x current APIs only (`init_chat_model("provider:model")`, `langchain.messages`, `with_structured_output`, `content_blocks`, `usage_metadata`, `reasoning_effort`). Check current docs before building.
- Minimal clutter: no try/except or branching unless the cell is about errors. Mark the important line `# <-- KEY LINE`. 12 to 20 cells per notebook.
- Prices are placeholders until verified. Check model names live.
- Al prefers concise, direct answers and often dictates by voice (expect transcription noise).
