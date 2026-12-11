# Core tier: session and notebook plan

Pre-work, C1, C2 confirmed Dec 9 (built). C3 to C7 confirmed Dec 10; C3 built, C4 to C7 next, one session at a time.

Session length: 60 to 90 minutes. Pattern: 5 to 10 min homework check, notebooks, 5 min wrap and homework.

## Tier 0 (prerequisites), run alongside the core (confirmed Dec 10; built in `prereq/`)

Async guides (45 to 60 min each) checked in the first 15 minutes of a core session, plus two full live sessions. Project 1 is each mentee's portfolio at `<username>.github.io`, on their own GitHub account, changed only through PRs reviewed by a peer (rotation A to B to C to A). Details: `prereq/README.md`.

| Unit | Covers | Site milestone | When |
|---|---|---|---|
| T0 Setup | WSL (Windows), Git, make, uv, GitHub with 2FA, SSH key | — | checked C2 |
| T1 Terminal and Linux | paths, files, grep and pipes, env vars, permissions, processes and ports | — | checked C2 |
| T2 Git basics | commit, diff, branch, merge, undo, .gitignore; site from the template | site live | checked C2 |
| T3 GitHub collaboration | issues, PRs, review, rulesets, merge-conflict drill in `tier0-practice` | reviewed PRs only | **live, before C3** |
| T4 Anatomy of an app repo | `pyproject.toml` and `uv.lock`; flat vs `src/` vs `app/`; packages, imports, entry points; settings and `.env`; Makefile; pre-commit; the DevOps loop | `pyproject.toml` + Makefile; P2 restructured | **live, between C3 and C4** |
| T5 Code quality and tests | ruff, type hints, logging, pytest fixtures and fakes; finish `build.py` | generated from `projects.yaml` | checked C4 |
| T6 AI-assisted coding | spec, plan, generate, review, test; `AGENTS.md` | one AI-built feature | checked C5 |
| T7 CI/CD | GitHub Actions `make ci`, required checks, Pages deploy, environments, secrets, releases | CI + Actions deploy | checked C6 |
| T8 Docker | images, containers, multi-stage, Compose | site and P2 in containers | checked C7 |
| T9 Cloud and VPS (optional) | platform vs server, server hardening demo, custom domain | optional domain | after C7 |

## Pre-work before C1 (async, about 30 to 45 min on the student's own time)
**Notebook 01, Getting access**
- Hosted vs local models (table: where it runs, cost, privacy, strength).
- OpenAI key: account at platform.openai.com, add credits and a usage limit, create a key.
- `.env` from `.env.example`, `load_dotenv()`, `.env` in `.gitignore`.
- Ollama: install from ollama.com/download, `ollama pull llama3.2` (and `qwen3:4b` for C1's knobs notebook), `ollama list`.
- One call to each model.
- Done when: both calls print a reply. The C1 opening check confirms it.

## Session C1: talking to models (60 to 90 min)
| Min | Block |
|---|---|
| 0-10 | Setup check: both models answer on each student's machine |
| 10-35 | **Notebook 02, Basic LangChain call and message stack:** `init_chat_model`, `invoke`, `.text`, `usage_metadata`, `content_blocks`; tokens and context window; system/user/assistant messages; the model is stateless; growing input tokens; swap hosted to local in one line |
| 35-60 | **Notebook 03, The knobs on a call:** temperature 0 vs high (on the local model); max tokens and a truncated answer; reasoning on/off (`reasoning_effort` hosted, `reasoning=True` local); reasoning tokens in `usage_metadata`; markdown note that many hosted reasoning models reject temperature; empty-answer trap when max tokens is too low for a reasoning model; latency and cost tradeoff |
| 60-85 | **Notebook 04, Prompt engineering patterns** (start here if time; otherwise it opens C2): specific, role and rules, delimiters with an injection demo, few-shot, output format, "NOT STATED" exit, step by step, a labelled test of two prompt versions |
| 85-90 | Wrap, homework |

**Homework 1:** pick a task from your industry (classify, summarize or extract). Write two prompt versions using at least three patterns, build 5 to 10 labelled cases, report each version's score and token counts, and run the better version on one local and one hosted model. Commit to Git with `.env` ignored.
**Proof check:** explains why one call cost what it did, and why the better prompt scored higher.

## Session C2: reliable output and measuring cost (60 to 90 min)
| Min | Block |
|---|---|
| 0-10 | Homework 1 review: one surprising failure each |
| 10-35 | Notebook 04 if not finished in C1; otherwise **Notebook 05, Structured output:** Pydantic schema (Literal, nullable, list), `with_structured_output`, `include_raw`, validation catches shape not truth, `batch` with `max_concurrency` |
| 35-65 | **Notebook 06, Streaming, cost and comparison:** streaming and time to first token; tokens to dollars; call log CSV; `get_usage_metadata_callback`; small graded harness comparing local fast, local reasoning, hosted low and hosted high on accuracy, latency and cost, with a table and chart |
| 65-85 | Homework 2 kickoff: generate the starter script and test, run pytest once |
| 85-90 | Wrap |

**Homework 2:** a script (not a notebook) turning messy industry text into validated JSON: own schema, retry on validation error (max 3), call log with tokens, latency and cost, one pytest test, README. Plus a three-setup comparison table for that task with a 10,000-run cost estimate and a 5-sentence "what I would ship".
**Proof check:** fixes a malformed output unaided; defends the model choice with numbers.

## Session C3: a front end and an API (Project 2) (60 to 90 min)
| Min | Block |
|---|---|
| 0-10 | Homework 2 review: run their pytest, read their comparison table |
| 10-35 | **Notebook 07, Streamlit chat app:** reruns and `st.session_state`; `%%writefile` an `app.py` with `st.chat_input`, `st.chat_message`, `st.write_stream`; `@st.cache_resource`; hosted/local picker; tokens and cost per reply |
| 35-55 | **Notebook 08, FastAPI endpoint:** notebook 05 schema behind `POST /extract`; request/response models; `422` before the model; `TestClient`; `test_api.py`; `fastapi dev` and `/docs` |
| 55-85 | **Notebook 09, deploy to Streamlit Community Cloud:** deployable folder, app `requirements.txt`, `st.secrets`, password gate, call limit, `AppTest`, GitHub push, deploy, security checklist |
| 85-90 | Wrap, homework |

**Before C3:** GitHub account, Git installed, Streamlit Community Cloud account (sign in with GitHub).
**Homework 3 (P2):** Homework 2 extractor as a deployed Streamlit app (own schema, password, call limit), one `AppTest` test, README with URL, screenshot, example and cost per call. Optional FastAPI endpoint.
**Proof check:** explains where the key lives in each place and what stops a stranger from running up the bill.

## Session C4: RAG fundamentals (planned)
| # | Notebook | Covers |
|---|---|---|
| 10 | Embeddings and similarity | hosted and local embeddings, vector size, cosine similarity, semantic vs keyword search, embedding cost |
| 11 | Load and chunk documents | synthetic ops corpus in `course/data/ops_docs/`, `RecursiveCharacterTextSplitter`, chunk size and overlap, metadata |
| 12 | Retrieve and answer with citations | `InMemoryVectorStore` saved to a file, retriever `k`, grounded prompt with NOT STATED exit, structured answer with sources |

**Homework 4:** own-industry corpus plus 15 test questions labelled with the expected source. **Proof:** one question answered from the wrong chunk, and why.

## Session C5: RAG quality (Project 3) (planned)
| # | Notebook | Covers |
|---|---|---|
| 13 | RAG failure modes | not in docs, wrong chunk, fact split across chunks, numbers and tables, vague question |
| 14 | Evaluating RAG | hit rate@k, LLM-as-judge faithfulness, chunk size x k grid with table and chart |
| 15 | RAG app with a sources panel | `rag_app.py` from notebook 07, saved index, sources panel, deploy as in 09 |

**Homework 5 (P3):** deployed industry RAG app with eval results in the README. **Proof:** defends chunk size and k with numbers.

## Session C6: agents and tools (planned)
| # | Notebook | Covers |
|---|---|---|
| 16 | Tool calling by hand | `@tool`, `bind_tools`, `tool_calls`, `ToolMessage`, a hand-written loop with a step cap, tool docstrings, errors as text |
| 17 | Agents with LangChain | `create_agent`, streaming steps, reading the trace, the C4 retriever as a tool, local tool calling, a test with a fake model |

**Homework 6:** agent with 2 to 3 industry tools and one test. **Proof:** explains each tool call in one trace.

## Session C7: LangGraph and Studio (planned)
| # | Notebook | Covers |
|---|---|---|
| 18 | LangGraph basics | `StateGraph`, nodes, edges, conditional edge, the C6 agent as a graph (`ToolNode`, `tools_condition`), checkpointer and thread id |
| 19 | LangGraph Studio | `agent.py` + `langgraph.json`, `langgraph dev`, graph view, state inspection, replay and fork, one failed run |

**Homework 7:** explain and fix one failed run of the Homework 6 agent using Studio replay. Ends the core; memory and MCP open the intermediate tier.

## Notebook files
| Notebook | File |
|---|---|
| 01 (pre-work) | session_c1/01_Getting_Access.ipynb |
| 02 | session_c1/02_LangChain_Calls_and_Messages.ipynb |
| 03 | session_c1/03_Model_Settings_Temperature_Tokens_Reasoning.ipynb |
| 04 + Homework 1 | session_c1/04_Prompt_Engineering_Patterns.ipynb |
| 05 | session_c2/05_Structured_Output.ipynb |
| 06 + Homework 2 | session_c2/06_Streaming_Cost_and_Model_Comparison.ipynb |
| 07 | session_c3/07_Streamlit_Chat_App.ipynb |
| 08 | session_c3/08_FastAPI_Endpoint.ipynb |
| 09 + Homework 3 | session_c3/09_Deploy_to_Streamlit_Cloud.ipynb |
