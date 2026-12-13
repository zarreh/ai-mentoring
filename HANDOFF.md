# Handoff: Private AI Engineering Mentoring Program (v4)

Date: 2026-12-12. Owner: Al (Ali Zarreh, Ph.D.).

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
    session_c2/    05 Structured Output, 06 Streaming, Cost and Model Comparison (+ Homework 2 starter), 07 Images and OCR
    session_c3/    08 Streamlit Chat App, 09 FastAPI Endpoint, 10 Deploy to Streamlit Cloud (+ Homework 3 / P2)
    session_c4/    11 Embeddings, 12 Load and Chunk, 13 Retrieve and Cite
    session_c5/    14 Failure Modes, 15 Evaluation, 16 RAG App
    session_c6/    17 Tools and the Loop, 18 LangGraph Graph
    session_c7/    19 create_agent, 20 LangGraph Studio
    ops_rag.py, ops_tools.py, data/   shared code and the fictional plant documents
    projects/      README (calendar, workflow, rubric) and the P1, P2, P3 briefs
    prereq/        Tier 0: README, guides T0-T9, portfolio_template/, starters/ (practice_repo, ai_app_reference, site_build, AGENTS.md, site_ci, site_docker, deploy_vps)
  archive/         not for students
    drafts_v1/     superseded drafts (reference only)
    solutions/     site_build/build.py (T5), fridge_chef/ (Project 2): mentor only
    tools/         nbkit.py (shared generator pieces), gen_final.py (01-06), gen_images.py (07), gen_audio.py (07b), gen_c3.py to gen_c7.py (08-20), make_ops_pdf.py, sim_final.py (stub-model test runner), older draft tools
```

## 3. Status
- Confirmed by Al: pre-work + C1 + C2 plan; folder layout.
- Built: six notebooks. Checked with nbformat validation and a full run against stub models (`python archive/tools/sim_final.py <notebook>`); the Homework 2 starter test passes.
- C1 run live with the pilot mentee (Dec 2026): no problems. Al hand-edited 01 (install cell commented out) and 02 (extra `response` cell); those edits are not in gen_final.py, so do not regenerate 01-02 into `course/` without porting them.
- Tier 0 confirmed and built Dec 10 (course/prereq/): interleaved with the core, P1 = portfolio site on each mentee's own GitHub account, peer-reviewed PRs, T4 = DevOps / anatomy of an app repo. Verified: reference app `make check` (10 tests, no key), pre-commit incl. gitleaks catching a fake key, one live CLI call, API and UI start and answer; site starter tests fail on the skeleton (9) and pass on the solution; workflows pass actionlint; Docker build steps simulated with uv (Docker daemon was not running, so no real `docker build`).
- C3 to C7 topics confirmed Dec 10 (see course/SESSION_PLAN.md). C3 built (now notebooks 08-10) and stub-tested: sim run, AppTest on both Streamlit apps, pytest on test_api.py. Not run live yet.
- Master plan updated for 60 to 90 minute sessions (core tier = pre-work + C1 to C7; new session estimates; pricing note).

- Notebook 07 (images and OCR, added to C2 Dec 12): stub-tested and run live with `gpt-5.4-mini` (6 of 6 fields down to 300 px wide, errors at 120 px). Its OCR section uses RapidOCR (local, about 290 MB installed with its dependencies; Intel Macs get an older onnxruntime pin).

- C4 to C7 (notebooks 11-20) built Dec 12: stub-tested and run live once; the Studio dev server was tested through its local API (run, re-run, fork), not through the web page.

- Intermediate (I1 to I7, notebooks 21-34) and advanced (A1 to A8, notebooks 35-44) tiers and an optional extension track (E1 to E6, notebooks 45-49, sold separately) **planned** Dec 12 in course/SESSION_PLAN.md, one session a week from Jan 25 to the week of May 3, extensions from May 10. None of these is built; confirm topics with Al before each session. P4 is a new agent project, P5 the capstone.

- Decisions on Dec 12 (evening): System One models (Laya) moved out of C2 to E2, after fine-tuning, because Laya's base model is near chance until taught; S2 is T3 and the P1 kickoff only. Context engineering is its own session (I5). Memory is its own session (I6, 31 and 32); cost moved to I7 beside serving. E1 and E2 notebooks must run both locally and on Colab.

- Core completed Dec 12: notebook 07b (audio), run live; Fridge Chef reference answer (19 tests, app starts, live photo and recipe); `prereq/starters/deploy_vps/` and T9 rewritten. Notebooks 05, 06, 08 run live with no errors (06: the local reasoning model took about 40 s per task, so allow for it in S1).
- **Not tested:** the server kit on a real server. The compose file and Caddyfile have never run; only `deploy.sh` and `rollback.sh` logic was tested, with a stand-in for docker (and shellcheck). No Docker image was built (Docker Desktop was off).
- OpenAI retires older audio models (Jan 6 to Feb 26, 2027). 07b uses `gpt-transcribe` and `gpt-audio-1.5`. LangChain Academy's audio lesson still uses `gpt-audio` (off Jan 20).
- `av` is pinned at 18.1.1: version 19 breaks `faster-whisper` 1.2.1.

## 4. Next steps
Calendar: two sessions a week from Dec 14 (course/SESSION_PLAN.md, course/projects/README.md). Three projects: P1 portfolio (S2 to S4), P2 Fridge Chef on Streamlit Cloud (S4 to S7), P3 RAG app on each mentee's own server (S6 to Jan 22).

1. Al, now: send T0 to T2 (checked at S1) and publish `prereq/portfolio_template` as a template repo. Before S2: publish `starters/practice_repo` as `tier0-practice` and add the 3 mentees. Before S4: publish `starters/ai_app_reference`. Keep `ai-mentoring` private before sharing anything (it holds `business/` and solutions). Tell mentees the costs (course/projects/README.md).
2. Before S2: send mentees the new `requirements.txt` (07b is their homework). Before S3: run 09 and 10, and do a real Streamlit Cloud deploy of `deploy_demo`.
3. Before S5: deploy `archive/solutions/fridge_chef/` to Streamlit Cloud (copy it to its own repo first), and run `evaluate.py` on 10 of your own photos. Read its `MENTOR.md`.
4. Before S8: do T9 yourself once on a rented server, with the kit. Also build the Docker images once with Docker Desktop on.
5. Before C4: mentees rerun `pip install -r requirements.txt` and `ollama pull nomic-embed-text`. Before C7: LangSmith accounts; Al clicks through notebook 20 in Studio once.
6. Before I1 (week of Jan 25): build notebooks 21 and 22, write `course/projects/P4_*.md`. Before A2 (week of Mar 22): the P5 brief. C6 and C7 dates (weeks of Jan 11 and 18) are proposed, not confirmed.
7. Later: diagnostic rubric, intake chatbot flow. Delete `archive/drafts_v1/` once everything has run live (keep tools and solutions).

### Starting material for the planned sessions (mentor only)
| Session | LangChain Academy (`~/langchain_academy`) | Al's folders (`~/greatlearning`) |
|---|---|---|
| I1 | foundations `bonus_rag` | JHU certificate week 3 `W6_Adv_RAG_Rec_NB` |
| I2 | (nothing on agent evaluation; `m2.4_eval_agent.py` is about running code) | `secure_service_agent/evals`, `incident_copilot/evals` |
| I3 | foundations `2.1_mcp` and its server; deepagents `m1.6` | JHU week 10 `create_agent_Middleware_MCP`; Insurance Claims part 1 |
| I4 | foundations `3.3_hitl`, `3.4_*`; deepagents `m1.8` | JHU week 10 `W10_Human_in_the_Loop` |
| I5 | foundations `3.2_managing_messages`, `3.4_dynamic_tools`; deepagents `m3.1` | |
| I6 | deepagents `m3.3_memory_agent.py` | |
| I7 | foundations `3.4_dynamic_models` | `zarreh_agentkit` (cost tracking, streaming) |
| A1 | | `secure_service_agent`; JHU week 9 Responsible AI |
| A2 | foundations `2.3_multi_agent`, `2.4_wedding_planners` | Insurance Claims part 3 |
| A3 | deepagents `m2` to `m4` | |
| A4 | | Insurance Claims part 2 (A2A) |
| A5 | deepagents `m5` | `lexagent` (production compose with Caddy) |

Great Learning and JHU notebooks: ideas only, unless Al confirms he may reuse them in a paid program.

Memory (checked Dec 12): `create_agent` takes a `store`, and `InMemoryStore` in our pins supports one namespace per user, search by meaning and expiry. Build on the store directly; `langmem` has had no release since Oct 2025.

Extensions: Al's laptop GPU has 8 GB. Laya needs about 6.4 GB of RAM to learn from 300 examples and installs PyTorch; Nimble is over 9 GB in Ollama. Both stay out of `course/requirements.txt`. 07b uses `faster-whisper` and `piper-tts` (no PyTorch).

Packages (dry run against our pins, Dec 12): `a2a-sdk`, `langgraph-checkpoint-sqlite`, `rank-bm25` and `openai-agents` only add packages. `deepagents` and `google-adk` replace installed versions, and `agent-framework` conflicts with our FastAPI, so A3 and A4 get their own environment. MCP: install `langchain[mcp]`, not `langchain-mcp-adapters` (needs `mcp` below 2; we have 2.3.0).

## 5. Check during the live run
- Model names: `openai:gpt-5.4-mini`, `llama3.2`, `qwen3:4b`.
- Prices (0.75 / 4.50 USD per 1M tokens) are placeholders in notebooks 03 and 06.
- Notebook 03: hosted `max_tokens=40` with high effort should show an empty or cut-off answer (`finish_reason` = `length`); confirm the parameter name maps correctly in langchain-openai. Confirm `reasoning_effort` levels for the chosen model.
- ChatOllama: `reasoning=True` thinking in `additional_kwargs["reasoning_content"]`; stop reason in `response_metadata["done_reason"]`; token counts may be missing.
- Notebook 02 uses `langchain.messages` (HumanMessage, SystemMessage).
- Versions in `course/requirements.txt` were tested only in a sandbox.
- C3: Streamlit 1.68 and FastAPI 0.167 pins; `st.write_stream` with the `stream_text` generator; `stream_usage` gives token counts while streaming; Community Cloud steps (Create app, Advanced settings: Python 3.12 and Secrets) match docs checked Dec 10.
- Tier 0, before the mentees reach each unit: real `docker build` of both Dockerfiles (T8); Streamlit Community Cloud deploying a `src/` layout app from `uv.lock` (T4 step B6 has a `sys.path` fallback); rulesets with required approvals on a free personal public repo, and the exact menu name (T3); Copilot student access wording (T6); action versions pinned Dec 10 (checkout v7, configure-pages v6, upload-pages-artifact v5, deploy-pages v5, setup-uv v10.4.2 since it has no major tag).
