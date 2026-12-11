# Handoff: Private AI Engineering Mentoring Program (v4)

Date: 2026-12-10. Owner: Al (Ali Zarreh, Ph.D.).

## 1. What this is
A niche, premium private AI engineering mentoring program: 1-on-1 or groups of 3 to 5, sold as packages. Sessions are 60 to 90 minutes and cover two or three short notebooks. Pilot mentee: Al's nephew (industrial engineering PhD student targeting an industry job).

Master plan: `business/master-plan.md` (export of rev 17). Live doc: https://claude.ai/artifact/T35hUvgKxEH64YG7Gu8Mjp.

## 2. Folder layout
```
ai-mentoring/
  HANDOFF.md, CLAUDE.md
  business/        PRIVATE: master-plan.md, README
  course/          student-facing
    requirements.txt, .gitignore, .env.example, SESSION_PLAN.md
    session_c1/    01 Getting Access (pre-work), 02 Calls and Messages, 03 Temperature/Max tokens/Reasoning, 04 Prompt Engineering (+ Homework 1)
    session_c2/    05 Structured Output, 06 Streaming, Cost and Model Comparison (+ Homework 2 starter)
    session_c3/    07 Streamlit Chat App, 08 FastAPI Endpoint, 09 Deploy to Streamlit Cloud (+ Homework 3 / P2)
    prereq/        Tier 0: README, guides T0-T9, portfolio_template/, starters/ (practice_repo, ai_app_reference, site_build, AGENTS.md, site_ci, site_docker)
  archive/         not for students
    drafts_v1/     superseded drafts (reference only)
    solutions/     site_build/build.py: reference answer for T5 (mentor only)
    tools/         nbkit.py (shared generator pieces), gen_final.py (01-06), gen_c3.py (07-09), sim_final.py (stub-model test runner), older draft tools
```

## 3. Status
- Confirmed by Al: pre-work + C1 + C2 plan; folder layout.
- Built: six notebooks. Checked with nbformat validation and a full run against stub models (`python archive/tools/sim_final.py <notebook>`); the Homework 2 starter test passes.
- C1 run live with the pilot mentee (Dec 2026): no problems. Al hand-edited 01 (install cell commented out) and 02 (extra `response` cell); those edits are not in gen_final.py, so do not regenerate 01-02 into `course/` without porting them.
- Tier 0 confirmed and built Dec 10 (course/prereq/): interleaved with the core, P1 = portfolio site on each mentee's own GitHub account, peer-reviewed PRs, T4 = DevOps / anatomy of an app repo. Verified: reference app `make check` (10 tests, no key), pre-commit incl. gitleaks catching a fake key, one live CLI call, API and UI start and answer; site starter tests fail on the skeleton (9) and pass on the solution; workflows pass actionlint; Docker build steps simulated with uv (Docker daemon was not running, so no real `docker build`).
- C3 to C7 topics confirmed Dec 10 (see course/SESSION_PLAN.md). C3 built (notebooks 07-09) and stub-tested: sim run, AppTest on both Streamlit apps, pytest on test_api.py. Not run live yet.
- Master plan updated for 60 to 90 minute sessions (core tier = pre-work + C1 to C7; new session estimates; pricing note).

## 4. Next steps
1. Run all six notebooks live (OpenAI key + Ollama with llama3.2 and qwen3:4b). Fix model names, prices, and anything the live APIs do differently.
2. Re-cut package sizes and prices for the shorter sessions (master plan open item).
3. Tier 0 GitHub setup (Al): publish `course/prereq/portfolio_template` as a template repo, `starters/practice_repo` as `tier0-practice` (add the 3 mentees), `starters/ai_app_reference` as `incident-extractor-reference`. Send T0-T2 to the mentees now (checked at C2); schedule the T3 live session before C3 and T4 between C3 and C4.
4. Run C3 live before class: chat app (`streamlit run app.py`), API (`fastapi dev api.py`, `/docs`), and a real deploy of `p2_app` to Streamlit Community Cloud. Mentee needs GitHub, Git and a Streamlit Cloud account before C3.
5. Build C4 (notebooks 10-12, `gen_c4.py`, synthetic corpus in `course/data/ops_docs/`), then C5, C6, C7, one at a time; verify current APIs first (embeddings model names, `InMemoryVectorStore.dump/load`, `create_agent`, `langgraph-cli[inmem]`, Studio login needs).
6. Later: diagnostic rubric, intake chatbot flow.
7. Once everything has run live: delete `archive/drafts_v1/` and the draft tools, but keep `archive/tools/nbkit.py`, `gen_*.py`, `sim_final.py` and `archive/solutions/` (they are the notebook source).

## 5. Check during the live run
- Model names: `openai:gpt-5.4-mini`, `llama3.2`, `qwen3:4b`.
- Prices (0.75 / 4.50 USD per 1M tokens) are placeholders in notebooks 03 and 06.
- Notebook 03: hosted `max_tokens=40` with high effort should show an empty or cut-off answer (`finish_reason` = `length`); confirm the parameter name maps correctly in langchain-openai. Confirm `reasoning_effort` levels for the chosen model.
- ChatOllama: `reasoning=True` thinking in `additional_kwargs["reasoning_content"]`; stop reason in `response_metadata["done_reason"]`; token counts may be missing.
- Notebook 02 uses `langchain.messages` (HumanMessage, SystemMessage).
- Versions in `course/requirements.txt` were tested only in a sandbox.
- C3: Streamlit 1.68 and FastAPI 0.167 pins; `st.write_stream` with the `stream_text` generator; `stream_usage` gives token counts while streaming; Community Cloud steps (Create app, Advanced settings: Python 3.12 and Secrets) match docs checked Dec 10.
- Tier 0, before the mentees reach each unit: real `docker build` of both Dockerfiles (T8); Streamlit Community Cloud deploying a `src/` layout app from `uv.lock` (T4 step B6 has a `sys.path` fallback); rulesets with required approvals on a free personal public repo, and the exact menu name (T3); Copilot student access wording (T6); action versions pinned Dec 10 (checkout v7, configure-pages v6, upload-pages-artifact v5, deploy-pages v5, setup-uv v10.4.2 since it has no major tag).
