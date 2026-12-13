# Project 3: Industry RAG App, Fully Deployed

**Starts Session 6 · due January 22** · Lives on your own server, with HTTPS

## Goal

A question-answering app over documents from your industry that cites its sources, says when it does not know, and runs on a server you set up and secured yourself. This is the project to lead with in interviews.

## Must have

1. **Documents** you are allowed to use and publish answers from (public manuals, standards summaries, public regulations or guides). Nothing confidential from work or research.
2. **Ingestion you can rerun:** load, chunk, embed and save the index with one `make ingest`.
3. **Answers with citations** (source and section), and a clear "not stated in the documents" answer.
4. **A UI** with a sources panel, and an **API** (`POST /ask`).
5. **Evaluation:** 15 questions in your own words, each with the expected source, including at least 3 that the documents cannot answer. Report retrieval hit rate and a faithfulness check.
6. **Tests** that need no API key, and CI on every pull request.
7. **Deployed** with Docker Compose on your server, behind Caddy with HTTPS. Only ports 80, 443 and SSH are open.
8. **Protected:** password, call limit, input length limit, an OpenAI monthly usage limit, secrets only in a file on the server.
9. **Operable:** logs you can read, a written "how to deploy and roll back" in the README.

## Which notebook helps

| Need | Notebook |
|---|---|
| Ingestion, chunking, citations | 12, 13 (shared code in `course/ops_rag.py`) |
| Debugging wrong answers | 14 |
| Hit rate and faithfulness | 15 |
| The UI and its sources panel | 16 |

## Stretch

- Deploy automatically from GitHub Actions on merge to `main`.
- Upload a document from the UI and re-index it.
- A comparison of two chunking or retrieval settings with a chart.
- Log cost per question and show a daily total.

## Milestones (make each one an issue)

| # | Issue | By |
|---|---|---|
| 1 | Choose documents; repository from the reference layout | S6 homework |
| 2 | Ingestion and retrieval, with tests | S7 |
| 3 | 15 labelled questions; rent the server | S7 homework |
| 4 | Server secured; the reference app served over HTTPS | S8 |
| 5 | Your app deployed (first version, may be rough) | Jan 12 |
| 6 | Evaluation, citations and limits finished | Jan 19 |
| 7 | README with results; tag `v1.0.0`; demo | Jan 22 |

Deploy a rough version first. Improving a running app beats deploying a finished one on the last evening.

## Submit

Tag `v1.0.0` and open a **Project submission** issue with the URL, repository, hit rate, faithfulness, monthly cost and one question it answers badly.

## Security note

A server on the internet is scanned within minutes. SSH keys only, firewall on, automatic security updates, no secrets in Git or in the image. When the course ends, shut the server down or keep patching it: do not abandon it with your API key on it.
