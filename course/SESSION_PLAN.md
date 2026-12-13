# Session and notebook plan

Three tiers: core (C1 to C7; notebooks 01 to 20 and 07b built), [intermediate](#intermediate-tier-session-plan-planned-not-built) (I1 to I7) and [advanced](#advanced-tier-session-plan-planned-not-built) (A1 to A8), both planned, plus an optional [extension track](#extension-track-optional) (E1 to E6).

# Core tier

Pre-work, C1, C2 confirmed Dec 9 (built). C3 to C7 confirmed Dec 10; on Dec 12 C6 and C7 were reordered (hand-built agent first, then `create_agent`). Notebook 07 (images and OCR) added to C2 on Dec 12. Notebook 07b (audio) added to C2 on Dec 12. Built: notebooks 01 to 20 and 07b.

Setup is done once, in notebook 01 (`.venv` and `pip install -r requirements.txt`); notebooks have no install cell. Run that command again when `requirements.txt` changes.

Session length: 60 to 90 minutes. Pattern: 5 to 10 min homework check, notebooks, 5 min wrap and homework.

## Calendar: two sessions a week from Dec 14 (confirmed Dec 12)

Three projects drive the homework; the student-facing calendar, briefs and rubric are in `projects/`. Tier 0 guides are in `prereq/`.

| Session | Week of | Content | Homework |
|---|---|---|---|
| S1 | Dec 14 | C2 (notebooks 05, 06, 07); check T0 to T2 | HW2 (short); finish 07 |
| S2 | Dec 14 | T3 live (60 min); P1 kickoff | P1 content and reviewed PRs; 07b (async) |
| S3 | Dec 21 | C3 (08, 09, 10); deployment rehearsal | finish P1; read T4 |
| S4 | Dec 21 | P1 demos; T4 live; P2 kickoff | T5; 10 fridge photos |
| S5 | Dec 28 | P2 lab (build the chef app); check T5 and 07b; T6 workflow | P2 deployed; start twist |
| S6 | Dec 28 | C4 (11 to 13); check T6; P3 kickoff | finish P2; choose documents |
| S7 | Jan 4 | P2 demos; C5 (14 to 16) | T7, T8, 15 questions, rent server |
| S8 | Jan 4 | check T7, T8; T9 live (server, HTTPS) | P3, due and demoed Jan 22 |

After S8, one session a week: C6 in the week of Jan 11, C7 in the week of Jan 18 (proposed), then the intermediate tier from Jan 25, the advanced tier from Mar 15, and the optional extensions from May 10. If a session slips, drop stretch goals and the site container first, never a project demo.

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

## Session C2: reliable output, cost and multimodal input (S1, plus async 07b)
| Min | Block |
|---|---|
| 0-10 | Homework 1 review: one surprising failure each |
| 10-35 | Notebook 04 if not finished in C1; otherwise **Notebook 05, Structured output:** Pydantic schema (Literal, nullable, list), `with_structured_output`, `include_raw`, validation catches shape not truth, `batch` with `max_concurrency` |
| 35-65 | **Notebook 06, Streaming, cost and comparison:** streaming and time to first token; tokens to dollars; call log CSV; `get_usage_metadata_callback`; small graded harness comparing local fast, local reasoning, hosted low and hosted high on accuracy, latency and cost, with a table and chart |
| 65-85 | **Notebook 07, Images and OCR**, as far as time allows (sections 1, 2 and 4 first) |
| 85-90 | Wrap; Homework 2 (the last cells of notebook 06 write the starter script and test) |

**Notebook 07 covers** (about 30 min): send an image block, `model.profile["image_inputs"]`, image to a Pydantic object, image size against tokens and accuracy, OCR with RapidOCR (local), OCR text into a hosted and a local text model, OCR compared with vision models, EXIF and instructions inside a picture. What is not covered live is homework, finished before S5. Source: `archive/tools/gen_images.py`.

**Notebook 07b, Audio: speech in and out** (about 30 min, async in the pilot, checked at S5). Recorded clips only; the live voice agent is E6, after agents and approval. Source: `archive/tools/gen_audio.py`.
- Clips made by a free local voice (Piper), so the true words are known; one with factory noise.
- Speech to text with local Whisper (`tiny.en`, `base.en`) and hosted `gpt-transcribe`; word error rate; vocabulary hints, which can also hurt.
- Transcript into a validated object; which wrong word breaks which field.
- Audio sent straight to `gpt-audio-1.5` (the course's `gpt-5.4-mini` takes no audio), against transcribe-then-text on accuracy, time and cost.
- Speaking the reply, local and hosted; tell people the voice is artificial.
- Voice is personal data; a spoken instruction that changes the record, a rule that stops it, and a check in code.
- **Proof check:** shows a transcription error and the field it broke.

**Homework 2 (short):** a script (not a notebook) turning messy industry text into validated JSON: own schema, retry on validation error (max 3), call log with tokens, latency and cost, one pytest test, README.
**Proof check:** fixes a malformed output unaided; defends the model choice with numbers from notebook 06.

## Session C3: a front end, an API and a first deployment (S3)
| Min | Block |
|---|---|
| 0-10 | P1 progress check |
| 10-35 | **Notebook 08, Streamlit chat app:** reruns and `st.session_state`; `%%writefile` an `app.py` with `st.chat_input`, `st.chat_message`, `st.write_stream`; `@st.cache_resource`; hosted/local picker; tokens and cost per reply |
| 35-55 | **Notebook 09, FastAPI endpoint:** notebook 05 schema behind `POST /extract`; request/response models; `422` before the model; `TestClient`; `test_api.py`; `fastapi dev` and `/docs` |
| 55-85 | **Notebook 10, deploy to Streamlit Community Cloud:** deployable folder, app `requirements.txt`, `st.secrets`, password gate, call limit, `AppTest`, GitHub push, deploy, security checklist |
| 85-90 | Wrap, homework |

**Before C3:** GitHub account, Git installed, Streamlit Community Cloud account (sign in with GitHub).
**Homework 3:** deploy the notebook 10 rehearsal app from their own repository (then delete it), finish Project 1, read T4.
**Proof check:** explains where the key lives in each place and what stops a stranger from running up the bill.

## P2 lab (S5)
No new notebook: images were taught in notebook 07. Build `photo.py` and `vision.py` of Fridge Chef live, then measure precision and recall on the mentees' own 10 photos. The mentee brief is `projects/P2_Fridge_Chef.md`.

One example runs through C4 to C7: a fictional packaging plant. Documents and 15 test questions are in `course/data/`; shared code in `course/ops_rag.py` (C4) and `course/ops_tools.py` (C6).

## Session C4: RAG fundamentals (S6)
| # | Notebook | Covers |
|---|---|---|
| 11 | Embeddings and similarity | hosted (`text-embedding-3-small`) and local (`nomic-embed-text`) embeddings, cosine similarity, meaning vs keyword search, cost |
| 12 | Load and chunk documents | Markdown and PDF text layer into documents with metadata, `RecursiveCharacterTextSplitter`, chunk size and overlap, a table cut apart |
| 13 | Retrieve and answer with citations | `InMemoryVectorStore` saved and loaded, NOT STATED exit, structured answer whose sources are checked in code |

**Before C4:** `pip install -r requirements.txt` again, `ollama pull nomic-embed-text`.
**Homework (P3):** choose documents and start the repository from the reference layout; ingestion and retrieval with tests.
**Proof:** shows one question answered from the wrong chunk, and why.

## Session C5: RAG quality, Project 3 (S7)
| # | Notebook | Covers |
|---|---|---|
| 14 | How RAG fails | not in the documents, wrong chunk, split fact, table cut apart, ambiguous question; retrieval or generation |
| 15 | Evaluating RAG | hit rate@k, chunk size x k x titles grid, LLM judge checked on known cases, whole-system report |
| 16 | RAG app with a sources panel | `rag_app.py`: cached index, cited chunks in expanders, `AppTest`; runs locally, P3 deploys it |

**Homework (P3):** 15 labelled questions, then the deployed app per `projects/P3_Industry_RAG.md`. **Proof:** defends chunk size and k with numbers.

## Session C6: an agent from its parts (after S8)
| # | Notebook | Covers |
|---|---|---|
| 17 | Tools and the agent loop by hand | `@tool`, `bind_tools`, `tool_calls`, `ToolMessage`, a loop with a step limit, a local model in the loop |
| 18 | The agent as a LangGraph graph | `StateGraph`, agent node, `ToolNode`, `tools_condition`, streaming, recursion limit, tool errors, checkpointer and thread id |

**Homework 6:** a graph agent with 2 or 3 industry tools, one test per tool and one of the routing. **Proof:** explains each tool call in one trace.

## Session C7: `create_agent` and Studio
| # | Notebook | Covers |
|---|---|---|
| 19 | Agents with `create_agent` | the C6 agent in one call, middleware limits, `response_format`, memory, a test with a scripted model, when to build the graph yourself |
| 20 | LangGraph Studio | `agent.py` with both agents and one planted bug, `langgraph.json`, `langgraph dev`, state, re-run and fork |

**Before C7:** a free LangSmith account; `LANGSMITH_API_KEY` and `LANGSMITH_TRACING=false` in `.env`.
**Homework 7:** rebuild the Homework 6 agent with `create_agent`, compare, and explain one failed run using Studio. Ends the core; the intermediate tier opens with better retrieval.

## Core notebook files
| Notebook | File |
|---|---|
| 01 (pre-work) | session_c1/01_Getting_Access.ipynb |
| 02 | session_c1/02_LangChain_Calls_and_Messages.ipynb |
| 03 | session_c1/03_Model_Settings_Temperature_Tokens_Reasoning.ipynb |
| 04 + Homework 1 | session_c1/04_Prompt_Engineering_Patterns.ipynb |
| 05 | session_c2/05_Structured_Output.ipynb |
| 06 + Homework 2 | session_c2/06_Streaming_Cost_and_Model_Comparison.ipynb |
| 07 | session_c2/07_Images_and_OCR.ipynb |
| 07b | session_c2/07b_Audio_Speech_In_and_Out.ipynb |
| 08 | session_c3/08_Streamlit_Chat_App.ipynb |
| 09 | session_c3/09_FastAPI_Endpoint.ipynb |
| 10 + Homework 3 | session_c3/10_Deploy_to_Streamlit_Cloud.ipynb |
| 11 | session_c4/11_Embeddings_and_Similarity.ipynb |
| 12 | session_c4/12_Load_and_Chunk_Documents.ipynb |
| 13 | session_c4/13_Retrieve_and_Answer_with_Citations.ipynb |
| 14 | session_c5/14_RAG_Failure_Modes.ipynb |
| 15 | session_c5/15_Evaluating_RAG.ipynb |
| 16 | session_c5/16_RAG_App_with_Sources.ipynb |
| 17 | session_c6/17_Tools_and_the_Agent_Loop.ipynb |
| 18 | session_c6/18_The_Agent_as_a_LangGraph_Graph.ipynb |
| 19 | session_c7/19_Agents_with_create_agent.ipynb |
| 20 | session_c7/20_LangGraph_Studio.ipynb |

Notebooks 21 to 49 are planned; files are added here when they are built.

# Intermediate tier: session plan (planned, not built)

Order and dates planned Dec 12; context engineering and a full memory session added the same day. One session a week, two notebooks each. Topics are confirmed again, and the library APIs rechecked, before each session is built. The packaging plant example continues.

| Session | Week of | Content | Project 4 homework |
|---|---|---|---|
| I1 | Jan 25 | Better retrieval (21, 22); **P4 kickoff** | choose the problem |
| I2 | Feb 1 | Trace and evaluate an agent (23, 24) | one-page spec, first 10 test cases |
| I3 | Feb 8 | MCP (25, 26) | tools and your MCP server |
| I4 | Feb 15 | Control the agent (27, 28) | approval on every risky action |
| I5 | Feb 22 | Context engineering (29, 30) | 20 test cases; fix the worst failure |
| I6 | Mar 1 | Memory (31, 32) | memory for your agent, or a paragraph on why it needs none |
| I7 | Mar 8 | Cost and serving (33, 34); P4 check | cost per task; deploy and finish; demos at A1 |

## Session I1: better retrieval
| # | Notebook | Covers |
|---|---|---|
| 21 | Hybrid search and reranking | keyword search (BM25) with embeddings, merging two rankings, reranking the top results, the cost in time and money |
| 22 | Query rewriting and agentic search | rewriting a vague question, splitting a two-part one, search as an agent's tool against the fixed pipeline |

Both are scored on the 15 questions from notebook 15. **Proof:** shows which change raised the hit rate, and one that did not pay off.

## Session I2: see and measure an agent
| # | Notebook | Covers |
|---|---|---|
| 23 | Tracing with LangSmith | reading a trace, time and tokens per step, finding a failure, what leaves your laptop and how to hide it |
| 24 | Evaluating an agent | a test set for agents: right tool, right arguments, right final state; comparing two versions; a pass mark that stops a bad change |

**Before I2:** set `LANGSMITH_TRACING=true`. From here on, traces leave your laptop: use fictional or public data only, and turn tracing off for anything else. **Proof:** finds the failing step from a trace alone.

## Session I3: MCP
| # | Notebook | Covers |
|---|---|---|
| 25 | Write an MCP server | the plant tools as a server, local and over HTTP, testing it without a model |
| 26 | Use MCP servers from an agent | connecting one and several servers, allowing only the tools needed, what to check before trusting someone else's server |

Uses `langchain.mcp`, which is in beta. **Proof:** explains when a plain `@tool` is better than an MCP server.

## Session I4: control the agent
| # | Notebook | Covers |
|---|---|---|
| 27 | Your own middleware | hooks around the model and the tools; retry, fallback model, hiding personal data, a rule checked in code |
| 28 | Human approval | pausing before `create_work_order`; approve, edit or reject; resuming later |

**Proof:** shows that no path reaches the action without approval.

## Session I5: context engineering
The umbrella for what the course has done piecemeal (retrieval, limits, conversation history): deciding what goes into the window at each step.
| # | Notebook | Covers |
|---|---|---|
| 29 | The context budget | where the tokens go: measure every part of the plant agent's input (system prompt, tool descriptions, tool results, retrieved chunks, history); shrink large tool outputs, fetch just in time instead of up front, offer fewer tools per step, placement and ordering, quality loss in long contexts; score with the notebook 24 test set before and after |
| 30 | Long conversations | trimming, summarizing, what a summary loses, a checkpointer in a database that survives a restart |

**Proof:** cuts the agent's input tokens and shows the test score did not drop.

## Session I6: memory
Notebook 30 keeps one conversation going; this session is about what lasts after it ends.
| # | Notebook | Covers |
|---|---|---|
| 31 | Long-term memory | three kinds: facts about a user, past events, learned rules; a LangGraph store with one namespace per user; saving and searching by meaning; giving the agent only the memories that matter for this question; store against checkpointer against RAG |
| 32 | Managing memory | what is worth saving, and who decides: the agent during the chat, or a step after it; updating a fact that changed instead of adding a second one; expiry; showing, correcting and deleting a user's memories; a false memory planted by a message; a memory test set: remembered, updated, forgotten, never shared |

Example: the plant agent remembers a technician's line and shift, and past faults on a machine, across days. **Proof:** changes a fact and shows the agent uses the new one, then shows that one user can never read another user's memory.

## Session I7: cost, serving, and P4 check
| # | Notebook | Covers |
|---|---|---|
| 33 | Agent cost and latency | prompt caching, a cheaper model for easy steps, parallel tools, a budget per task |
| 34 | Serve an agent | FastAPI with streaming, threads, and approval through the API |

The last 20 minutes are a P4 check: each mentee shows what blocks their deployment. **Proof:** lowers the cost per task without lowering the test score, and approves and rejects an action through the API.

## Project 4: a new industry agent (kickoff I1, demos A1)
An agent that does a job in your industry, **on a different problem from Project 3**. Must have:
1. Three or more tools, one of which performs a real action.
2. One MCP server you wrote.
3. Human approval before the action.
4. 20 test cases, scored before and after a change you made.
5. Traces, and the cost per task.
6. Deployed on your Project 3 server, protected as in Project 3.

# Advanced tier: session plan (planned, not built)

| Session | Week of | Content | Project 5 (capstone) homework |
|---|---|---|---|
| A1 | Mar 15 | **P4 demos**; security (35, 36) | attack your partner's P4 agent, fix your own |
| A2 | Mar 22 | Multi-agent systems (37, 38); **P5 kickoff** | draft the proposal |
| A3 | Mar 29 | Standards intro; Deep Agents and skills (39, 40) | one-page proposal approved; `AGENTS.md` in the capstone repo |
| A4 | Apr 5 | Framework tour and A2A (41, 42) | first working slice |
| A5 | Apr 12 | Production (43, 44) | version 1 deployed |
| A6 | Apr 19 | Harnesses case study; capstone clinic | evaluation and security check done |
| A7 | Apr 26 | Mock interviews; portfolio and resume review | write-up draft |
| A8 | May 3 | **Capstone demos** | public write-up |

## Session A1: security and responsible AI
| # | Notebook | Covers |
|---|---|---|
| 35 | Attack an agent | instructions hidden in a document, a tool result or a saved memory; data leaking through a tool call, why a stricter prompt is not a defense |
| 36 | Defend an agent | least privilege, checks in code, limits, an audit log, privacy, and testing for unfair results |

Attack only your own agent, or your partner's with their agreement. **Proof:** repeats an attack that worked before and shows what stops it now.

## Session A2: multi-agent systems
| # | Notebook | Covers |
|---|---|---|
| 37 | Subagents as tools | one agent calling specialists, what each one sees |
| 38 | Parallel work and a reviewer | a LangGraph graph with parallel branches, a reviewer and a limited retry loop |

Each design is compared with a single agent on quality, cost and time. **Proof:** argues, with numbers, whether the second agent was worth it.

## Session A3: Deep Agents and skills
Opens with a 10-minute framing: MCP, AGENTS.md and Agent Skills are open standards under the Linux Foundation's Agentic AI Foundation, so instructions and skills written once work across agents. Mentees already wrote an AGENTS.md for Fridge Chef in T6; the homework is one for the capstone repository. E4 goes further with local models.
| # | Notebook | Covers |
|---|---|---|
| 39 | Deep Agents | planning, files as working memory, memory files that last, subagents, built on the same graph |
| 40 | Skills and a sandbox | writing a skill (a folder with `SKILL.md`), loading it only when needed, running generated code safely |

Needs its own environment. **Proof:** names a task that needs a deep agent, and one that does not.

## Session A4: framework tour and A2A
| # | Notebook | Covers |
|---|---|---|
| 41 | One agent, three frameworks | the same small agent in the OpenAI Agents SDK and Google ADK beside ours; a comparison table that also covers Microsoft Agent Framework, AutoGen (in maintenance mode) and LlamaIndex, without code |
| 42 | Two agents over A2A | an agent card, sending a task, A2A against MCP |

Needs its own environment. **Proof:** recommends a framework for a given team and defends it.

## Session A5: production
| # | Notebook | Covers |
|---|---|---|
| 43 | State and users | a Postgres checkpointer and memory store, several users at once, background jobs, rate limits |
| 44 | Run it and change it safely | monitoring, scoring live traffic, releasing a new prompt or model, rolling back |

**Proof:** rolls back a bad release and shows it in the logs.

## Session A6: harnesses, and capstone clinic
No notebook. Hermes Agent and OpenClaw as a case study: how they handle memory, skills, channels and permissions, and their published security problems. The demo runs in a throwaway container with no real accounts or keys beyond a limited one. The second half is the clinic. **Proof:** lists what must be locked down before giving such an agent an account.

## Session A7: interviews
No notebook. A mock interview on each mentee's own projects, one system design question, then portfolio and resume review. **Builder option:** accounts, payments and usage tracking instead.

## Session A8: capstone demos
15 minutes each: the problem, a live run, a failure, the numbers, questions.

## Project 5: capstone (kickoff A2, demos A8)
For a real user or a realistic brief in your target industry. Must have:
1. A one-page proposal that justifies using an agent, or not using one.
2. An evaluation set agreed before building.
3. A security review, with the attacks you tried.
4. A deployed version with monitoring, and a known cost per use.
5. A public write-up, linked from your portfolio.

# Extension track (optional)

After A8, one session a week, in the order the mentee picks (default below). Each builds on something from the main path. Several of these tools are only weeks or months old: test each one before building, and recheck versions at build time.

| Session | Week of | Content | Builds on |
|---|---|---|---|
| E1 | May 10 | Fine-tuning (45, 46) | 05, 06, Homework 2 |
| E2 | May 17 | System One models and routing (47) | E1, 06, 33 |
| E3 | May 24 | Local serving with Strata (48) | 01, 06, E1 |
| E4 | May 31 (Memorial Day week) | Coding agents on local models (no notebook) | T6, A3, A6, E3 |
| E5 | Jun 7 | No-code automation with n8n (no notebook) | P3 server, P4 agent |
| E6 | Jun 14 | Live voice agents (49) | 07b, I4, I7 |

**Where E1 and E2 run:** the same notebooks run locally (an NVIDIA GPU, 8 GB or more for E1) **or on Google Colab**. A first cell detects Colab, installs the packages and reads the key from Colab's secrets; locally they use their own environment, separate from `.venv`. Files are saved to a folder you can download, because a Colab session is deleted when it ends. This is the one exception to the "no install cell" rule.

## Session E1: fine-tuning
Uses the notebook 05 and Homework 2 extraction task (messy plant text to validated JSON), scored with the same tests.
| # | Notebook | Covers |
|---|---|---|
| 45 | Prepare data and train | a training set labelled by a hosted model and checked by the Pydantic schema, a hand-checked sample, a held-out test set never used in training; LoRA and QLoRA on a small open model with Unsloth; rank, epochs and learning rate; signs of overfitting |
| 46 | Evaluate and run it | base vs fine-tuned vs prompted hosted model on the same tests (the 06 harness): accuracy, latency, cost; export to GGUF and run in Ollama (on Colab: download the file, then run it on your laptop); when prompting or RAG should come first |

If the plant data is too thin, fall back to a tested public Unsloth example. **Proof:** says, with numbers, whether the small fine-tuned model can replace the hosted one for this task.

## Session E2: System One models and routing
It follows fine-tuning because these models need teaching too: untrained, Laya's base model is close to guessing on typed decisions (its own model page reports 0.36 accuracy, where guessing gets 0.32).
| # | Notebook | Covers |
|---|---|---|
| 47 | System One models and routing | typed decisions with probabilities instead of generated text; Laya before and after teaching it labelled plant examples; the same questions to a prompted LLM and to the E1 model, on accuracy, latency and cost (the 06 harness); confidence against correctness, and a threshold; a router that sends low confidence to a bigger model |

The notebook must run with Laya alone (about 6 to 7 GB of memory while learning). Optional comparisons: Jev (hosted, needs a key) and Nimble (in Ollama, over 9 GB). **Proof:** shows a confidently wrong decision, and the threshold that would have sent it to the bigger model.

## Session E3: local serving with Strata
| # | Notebook | Covers |
|---|---|---|
| 48 | Big mixture-of-experts models on a normal GPU | mixture of experts in one picture (35B total, about 3B active per token); Strata packs and which fits which GPU; experts streamed from RAM or disk; tokens per second against a dense model in Ollama; Strata's OpenAI-compatible local API called from our LangChain code; when local serving is the wrong choice (steady low latency, heavy batching) |

Use [Niko1221/Strata](https://github.com/Niko1221/Strata) and pin the version; unrelated projects share the name. Its 35B packs start on a 6 GB graphics card, and the smallest is made for 12 GB. **Proof:** picks a pack for a given GPU and backs the choice with measured speed.

## Session E4: coding agents on local models
No notebook; a repository exercise. Mentees already use Claude Code and Codex.
- OpenCode pointed at a local model (Ollama, or Strata from E3).
- Extend the capstone's AGENTS.md; write one skill and watch the local agent load it.
- Plan before executing: one real task done twice, once by plain prompting, once with a written plan, AGENTS.md and a fresh context for each step. Compare the diffs, passing tests and tokens.
- Where a small local model breaks, compared with Claude Code or Codex on the same task.

**Proof:** the two-way comparison, with numbers.

## Session E5: no-code automation with n8n
No notebook.
- Self-host n8n in Docker on the Project 3 server.
- Rebuild one plant workflow (a new incident email, classify it, create a work order with approval).
- Call the P4 agent's API from n8n.
- When no-code is faster, and what it costs in testing, versioning and review.

**Proof:** argues which parts belong in n8n and which in code.

## Session E6: live voice agents
The recorded-audio basics are in core notebook 07b; this session makes it live.
| # | Notebook | Covers |
|---|---|---|
| 49 | A live voice agent | streaming speech in and out, turn-taking and interruptions, the latency budget end to end, the plant agent by voice, the action read back for confirmation before it runs (the I4 approval) |

Realtime libraries are chosen at build time. **Proof:** shows end-to-end latency, and one misheard command caught before it acted.
