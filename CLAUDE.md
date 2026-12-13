# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Project: Private AI Engineering Mentoring Program (Al Zarreh)

Read HANDOFF.md first (status, next steps, live-run checklist), then course/SESSION_PLAN.md (what each notebook must cover).

## Layout
- `business/`: PRIVATE (master plan, pricing, pilot). Never copy into `course/` or a student repo.
- `course/`: student-facing. Notebooks in `session_c1/` (01-04), `session_c2/` (05-07, 07b), `session_c3/` (08-10), `session_c4/` to `session_c7/` (11-20). Shared code for C4 to C7: `ops_rag.py`, `ops_tools.py`, `data/`. Project briefs, calendar and rubric in `projects/`. Tier 0 (prerequisites) in `prereq/`: markdown guides T0-T9 plus starter repos, not generated; the reference app and site starter are tested with their own `make check`. Run notebooks from their session folder.
- `archive/`: old drafts, generator/test tools, and `solutions/` (mentor answers, e.g. T5 `build.py`). Not for students. Keep `tools/` and `solutions/`; delete the drafts once the notebooks are verified live.
- Git repo, remote `github.com/zarreh/ai-mentoring`. It holds `business/`, so it must stay private; commit or push only when Al asks.

## Commands
- Environment: `.venv/` at the root (uv, Python 3.12, seeded with pip). Rebuild: `uv venv --seed --python 3.12 .venv && uv pip install --python .venv -r course/requirements.txt nbformat`. Run tools with `.venv/bin/python`.
- Regenerate notebooks: `python archive/tools/gen_final.py course` (01-06), `python archive/tools/gen_images.py course` (07), `python archive/tools/gen_audio.py course` (07b), `python archive/tools/gen_c3.py course` (08-10), likewise `gen_c4.py` to `gen_c7.py` (11-20); run from `archive/tools` or with it on `PYTHONPATH` (they import `nbkit.py`). Needs `nbformat`; with no argument they write to `./out`. Careful: 01 and 02 in `course/` carry Al's hand edits not yet in `gen_final.py`.
- Test one notebook against stub models (no API key or Ollama needed): `python archive/tools/sim_final.py course/session_c2/05_Structured_Output.ipynb`. It runs on a temporary copy of `course/` and fakes embeddings, agents, the hosted model, ChatOllama, structured output and tiktoken, then executes every cell; needs the `course/requirements.txt` packages installed.
- Live run: real `OPENAI_API_KEY` in `course/.env`, plus `ollama pull llama3.2` and `ollama pull qwen3:4b`.

## How the notebooks are built
- `archive/tools/gen_final.py` is the source for notebooks 01-06, `gen_images.py` for 07, `gen_audio.py` for 07b and `gen_cN.py` for each later session; shared pieces live in `nbkit.py`. Each notebook is a block of `nb.md(...)` / `nb.code(...)` calls ending in `nb.save()`. Shared pieces (`header()`, `SETUP` with the model names) are defined once in `nbkit.py`. App files are written with `%%writefile` cells; `sim_final.py` handles those.
- Regenerating overwrites the .ipynb files, so a hand edit to a notebook is lost unless it is also made in `gen_final.py`. Keep the two in sync.
- Notebook 06 writes a Homework 2 starter script and pytest test (strings inside `gen_final.py`); `sim_final.py` also runs that test.
- When the live APIs behave differently, update the fakes in `sim_final.py` too, or the stub run stops reflecting reality.

## LangChain Academy: check it first
`~/langchain_academy/` (local clones of LangChain's official course repos, MIT license) is an important resource. **Whenever we come up with code, a notebook or a project, look there first** and use its code and samples where they fit.
- `lca-lc-foundations/notebooks/`: module-1 models, prompting, tools, web search, memory, multimodal messages (1.4), personal chef (1.5); module-2 MCP, state, multi-agent, RAG and SQL (`bonus_rag`, `bonus_sql`); module-3 message management, human-in-the-loop, dynamic models/prompts/tools, email agent.
- `lca-deepagents/python/`: Deep Agents, modules m1 to m6, scripts with homework and filled solutions.
- Adapt, don't paste: follow the working rules below and the pins in `course/requirements.txt` (their versions and model names may differ). Code copied into `course/` keeps a short credit with LangChain's MIT copyright notice. Never copy a `.env`.
- Mentees can take these courses too, so our homework and projects must ask for more than the Academy sample.

## Working rules
- Change notebooks only when Al asks. New sessions (C3 onward): confirm topics with Al before building.
- Sessions are 60 to 90 minutes and cover two or three notebooks of 20 to 30 minutes each; two a week from Dec 14, 2026.
- VS Code (local Jupyter), not Colab. No install cell in notebooks: packages are installed once, at setup (notebook 01), from the pinned `course/requirements.txt`. Exception: extension notebooks E1 and E2 (fine-tuning, System One) must run both locally and on Colab, so they start with a cell that installs only on Colab.
- Keys in `course/.env` (template `.env.example`), loaded with `load_dotenv()`. `.env` is git-ignored.
- LangChain 1.x current APIs only (`init_chat_model("provider:model")`, `langchain.messages`, `with_structured_output`, `content_blocks`, `usage_metadata`, `reasoning_effort`). Check current docs before building.
- Minimal clutter: no try/except or branching unless the cell is about errors. Mark the important line `# <-- KEY LINE`. 12 to 20 cells per notebook.
- A notebook that writes files ends with a clean-up cell (`cleanup()` in `nbkit.py`, off by default). Never delete homework files.
- Prices are placeholders until verified. Check model names live.
- Al prefers concise, direct answers and often dictates by voice (expect transcription noise).
