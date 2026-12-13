"""Generate the Session C5 notebooks (14-16): failure modes, evaluation, RAG app with a sources panel."""
from nbkit import NB, header, cleanup

NEEDS_C5 = ("Session C4 done, `OPENAI_API_KEY` in `.env`, and the packages from `requirements.txt` installed. "
            "Run the notebooks from the `session_c5` folder.")

SETUP_C5 = r'''
import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

sys.path.append("..")                        # so Python finds course/ops_rag.py
load_dotenv()
model = init_chat_model("openai:gpt-5.4-mini")
'''

# =====================================================================
# 14 Failure modes
# =====================================================================
nb = NB("session_c5", "14_RAG_Failure_Modes.ipynb")
header(nb, "14 · How RAG Fails", "Session C5", 30,
       ["Decide whether a wrong answer came from retrieval or from generation.",
        "Recognise five common failures on your own documents.",
        "Apply a fix and check that it worked."],
       NEEDS_C5)
nb.code(SETUP_C5)
nb.code(r'''
from ops_rag import BASE_RULES, RULES, answer_from, build_store, label, load_docs, split_docs

docs = load_docs()
first_index = build_store(split_docs(docs))          # the plain pipeline from Session C4


def show(store, question, k=4, rules=BASE_RULES):
    hits = store.similarity_search_with_score(question, k=k)
    result, _ = answer_from(model, question, [d for d, _ in hits], rules)
    print(f"Q: {question}  (k={k})\nA: {result.answer}")
    for doc, score in hits:                          # <-- KEY LINE: always look at what was retrieved
        print(f"   {score:.2f}  {label(doc)}")
    print()
''')
nb.md(r'''
## The one question to ask first

A wrong answer has two possible causes. **Retrieval**: the right text never reached the model. **Generation**: it did, and the model still answered badly. Look at the retrieved chunks before you touch the prompt.

## Failure 1: the answer is not in the documents
''')
nb.code(r'''
show(first_index, "How often should the Line 4 sealer jaws be replaced?")
''')
nb.md(r'''
Retrieval **always returns something**, with scores that look like the scores of good matches. No threshold separates them reliably. What protects you here is the rule in the prompt: say NOT STATED.

## Failure 2: the wrong chunk
''')
nb.code(r'''
show(first_index, "What do I set the sealer jaw to on Line 4?", k=1)
''')
nb.md(r'''
The right value for Line 4 is **180 C**. Check what was retrieved: the Line **3** warm-up. The chunk says "Warm-up" and never says which line, so neither the embedding nor the model can tell.

**Fix:** write the document title into every chunk before embedding.
''')
nb.code(r'''
titled = build_store(split_docs(docs, titles=True))          # <-- KEY LINE: each chunk now names its document

show(titled, "What do I set the sealer jaw to on Line 4?", k=1)
show(titled, "What do I set the sealer jaw to on Line 4?", k=3)
''')
nb.md(r'''
## Failure 3: one fact split across sections

The temperature for recycled film needs two sections: the normal setting and the change.
''')
nb.code(r'''
question = "What sealer jaw temperature should I use for recycled film on Line 3?"
show(titled, question, k=1)
show(titled, question, k=4)
''')
nb.md(r'''
**Fix:** retrieve more chunks, or keep related sections together when you chunk. A larger `k` costs tokens on every question.

## Failure 4: a table cut apart
''')
nb.code(r'''
small = build_store(split_docs(docs, chunk_size=200, chunk_overlap=0))

question = "What does fault code E-04 mean and which part fixes it?"
show(small, question, k=1)
show(first_index, question, k=4)
''')
nb.md(r'''
The small chunk that matched best is the table's **header**, with no rows. **Fix:** chunks large enough for the table, or split tables by row and repeat the header in each piece.

## Failure 5: the question leaves something out

There are two lines. The question does not say which.
''')
nb.code(r'''
question = "How long is the warm-up before starting the line?"
show(first_index, question, rules=BASE_RULES)
show(first_index, question, rules=RULES)          # <-- KEY LINE: same chunks, one more rule
''')
nb.md(r'''
Run the cell a few times. Without the extra rule the model sometimes gives one line's value and sounds certain, without saying which line. This is mainly a **generation** failure: chunks for both lines were retrieved.

## Summary

| Symptom | Check | Likely fix |
|---|---|---|
| Invented answer to something not covered | Is there a NOT STATED rule? | Add the exit, test it |
| Confident answer about the wrong thing | Which document did the chunk come from? | Titles or metadata in the chunk |
| Half an answer | Is part of the fact in another chunk? | Larger `k`, better chunk boundaries |
| "Not stated" although it is | Was the table or sentence cut? | Larger chunks, table-aware splitting |
| One reading of an ambiguous question | What did the question omit? | Ask back, or answer each case |

`ops_rag.py` now uses titles (`get_store`) and the longer `RULES`.

## Your turn

1. Ask "Which part do I need for E-03 and how long does it take to arrive?" with `small` and with `titled`. It needs two documents.
2. Find one question the titled index still gets wrong. Is it retrieval or generation?
3. Remove "NOT STATED" from a copy of the rules and repeat failure 1.

## Check yourself

- [ ] Given a wrong answer, I know what to look at first.
- [ ] I can name a fix for a wrong-chunk failure.

**Next:** Notebook 15, measuring instead of looking one question at a time.
''')
nb.save()

# =====================================================================
# 15 Evaluation
# =====================================================================
nb = NB("session_c5", "15_Evaluating_RAG.ipynb")
header(nb, "15 · Evaluating RAG", "Session C5", 30,
       ["Measure retrieval with hit rate at k.",
        "Check faithfulness with a model as judge, and check the judge.",
        "Choose chunk size and k from a table of results."],
       NEEDS_C5)
nb.code(SETUP_C5)
nb.md(r'''
## The test set

Fifteen questions in `data/ops_questions.json`. Each answerable one names a short piece of text that **must be retrieved** (`evidence`). Three have no answer in the documents.
''')
nb.code(r'''
import json
from pathlib import Path

import pandas as pd

pd.set_option("display.max_colwidth", 90)

from ops_rag import answer_from, build_store, get_store, load_docs, split_docs

questions = json.loads(Path("../data/ops_questions.json").read_text(encoding="utf-8"))
answerable = [q for q in questions if q["source"]]
print(len(questions), "questions,", len(answerable), "answerable")
pd.DataFrame(questions)[["question", "source", "answer"]].head()
''')
nb.md(r'''
## 1. Retrieval: hit rate at k

The share of questions whose evidence is in the top `k` chunks. No chat model is involved, so it is fast and cheap to run.
''')
nb.code(r'''
def normalise(text):
    return " ".join(text.split()).lower()


def hit_rate(store, k):
    hits = [any(normalise(q["evidence"]) in normalise(d.page_content) for d in store.similarity_search(q["question"], k=k))
            for q in answerable]
    return sum(hits) / len(hits)                                   # <-- KEY LINE


store = get_store()
for k in [1, 3, 5]:
    print(f"hit rate @{k}: {hit_rate(store, k):.0%}")
''')
nb.md("## 2. Compare settings\n\nSame questions, different chunking.")
nb.code(r'''
docs = load_docs()
rows = []
for size in [200, 500, 1000]:
    for titles in [False, True]:
        index = build_store(split_docs(docs, chunk_size=size, chunk_overlap=size // 5, titles=titles))
        for k in [1, 3, 5]:
            rows.append({"chunk_size": size, "titles": titles, "k": k, "hit_rate": hit_rate(index, k)})

grid = pd.DataFrame(rows).pivot(index=["chunk_size", "titles"], columns="k", values="hit_rate").round(2)
grid
''')
nb.code(r'''
import matplotlib.pyplot as plt

ax = grid.T.plot(marker="o", figsize=(8, 4))
ax.set_xlabel("k (chunks retrieved)")
ax.set_ylabel("hit rate")
ax.set_ylim(0, 1.05)
ax.legend(title="(chunk size, titles)", bbox_to_anchor=(1, 1))
plt.tight_layout()
plt.show()
''')
nb.md(r'''
Compare `titles` False and True. The fix from notebook 14 helps some questions and can cost others: **measure a fix on the whole set**, not on the one question that prompted it.

Pick the **cheapest** setting that is good enough: a large `k` with large chunks finds almost anything and sends a lot of text with every question. Fifteen questions is a small sample, so one question is worth 8 points.

## 3. Faithfulness: is the answer supported?

A second model call reads the context and the answer and judges whether every claim is backed by the context.
''')
nb.code(r'''
from pydantic import BaseModel, Field


class Verdict(BaseModel):
    supported: bool = Field(description="True only if every claim in the answer follows from the context")
    reason: str = Field(description="One sentence")


def judge(context: str, answer: str) -> Verdict:
    return model.with_structured_output(Verdict).invoke([
        {"role": "system", "content": "You check an answer against its context. Simple arithmetic on stated values is allowed. Anything else that is not in the context is unsupported."},
        {"role": "user", "content": f"<context>\n{context}\n</context>\n<answer>\n{answer}\n</answer>"},    # <-- KEY LINE
    ])
''')
nb.md("**Check the judge** on cases where you already know the verdict.")
nb.code(r'''
CONTEXT = "Set the sealer jaw to 165 C and wait 12 minutes. For recycled film, lower the temperature by 15 C."

cases = [("Wait 12 minutes after setting 165 C.", True),
         ("Use 150 C for recycled film.", True),
         ("Wait 20 minutes after setting 165 C.", False),
         ("Set 165 C and replace the jaws monthly.", False)]

for answer, expected in cases:
    verdict = judge(CONTEXT, answer)
    print(f"{'agrees' if verdict.supported == expected else 'DISAGREES':<10} {answer}  ({verdict.reason})")
''')
nb.md("## 4. The whole system\n\nRetrieve, answer, then score every question.")
nb.code(r'''
rows = []
for q in questions:
    found_docs = store.similarity_search(q["question"], k=4)
    result, _ = answer_from(model, q["question"], found_docs)
    supported = judge("\n".join(d.page_content for d in found_docs), result.answer).supported if result.found else None
    rows.append({"question": q["question"], "expected": q["answer"] or "NOT STATED", "answer": result.answer,
                 "answerable": bool(q["source"]), "found": result.found, "supported": supported})

report = pd.DataFrame(rows)
report[["question", "expected", "answer"]]
''')
nb.code(r'''
answered = report[report.found]
print(f"answerable questions answered: {report[report.answerable].found.mean():.0%}")
print(f"unanswerable ones refused:     {(~report[~report.answerable].found).mean():.0%}")
print(f"faithful answers:              {answered.supported.astype(bool).mean():.0%}")      # <-- KEY LINE
report[report.answerable != report.found][["question", "expected", "answer"]]     # the ones to investigate
''')
nb.md(r'''
**Read the answers against the expected column.** "Faithful" means supported by the retrieved text, not correct: an answer built faithfully on the wrong chunk still passes.

## Your turn

1. Take one row from the last table and diagnose it with notebook 14: retrieval or generation? Then add three questions to a copy of the file and rerun the grid.
2. Change the judge to a case it gets wrong. What instruction fixes it?
3. Write the first five of your 15 questions for Project 3.

## Check yourself

- [ ] I can explain the difference between hit rate and faithfulness.
- [ ] I can defend my chunk size and `k` with a number.

**Next:** Notebook 16, put it behind a UI that shows its sources.
''')
cleanup(nb, ["../data/ops_index.json"])
nb.save()

# =====================================================================
# 16 RAG app
# =====================================================================
nb = NB("session_c5", "16_RAG_App_with_Sources.ipynb")
header(nb, "16 · A RAG App with a Sources Panel", "Session C5", 25,
       ["Put retrieval and answering behind a chat UI.",
        "Show the reader where each answer came from.",
        "Test the app without a browser."],
       NEEDS_C5)
nb.md(r'''
## The app

It is the chat app of notebook 08 with two changes: it **retrieves** before it answers, and it **shows the sources**. The pipeline is already in `course/ops_rag.py`, so the app stays small.

**Part 1: setup.** The index is loaded once with `@st.cache_resource`.
''')
nb.code(r'''
%%writefile rag_app.py
# Session C5 RAG app. Run from the session_c5 folder:  streamlit run rag_app.py
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

sys.path.append(str(Path(__file__).resolve().parents[1]))     # course/, for ops_rag
from ops_rag import answer_from, get_store, label

load_dotenv()
st.set_page_config(page_title="Ops Documents", page_icon="📚")
st.title("Ask the plant documents")


@st.cache_resource
def resources():
    return get_store(), init_chat_model("openai:gpt-5.4-mini")       # <-- KEY LINE: built once


store, model = resources()
k = st.sidebar.slider("Chunks retrieved (k)", 1, 8, 4)
if "turns" not in st.session_state:
    st.session_state.turns = []
''')
nb.md("**Part 2: one turn on screen.** The cited chunks open in place, so a reader can check the answer.")
nb.code(r'''
%%writefile -a rag_app.py


def show(turn):
    with st.chat_message("user"):
        st.write(turn["question"])
    with st.chat_message("assistant"):
        st.write(turn["answer"])
        for doc in turn["sources"]:
            with st.expander(label(doc)):                  # <-- KEY LINE: source and section
                st.text(doc.page_content)


for turn in st.session_state.turns:
    show(turn)
''')
nb.md("**Part 3: a new question.** A length limit, retrieve, answer, remember.")
nb.code(r'''
%%writefile -a rag_app.py

if question := st.chat_input("Ask about procedures, faults, parts...", max_chars=300):
    with st.spinner("Searching the documents..."):
        docs = store.similarity_search(question, k=k)
        result, cited = answer_from(model, question, docs)          # <-- KEY LINE
    turn = {"question": question, "answer": result.answer, "sources": cited}
    st.session_state.turns.append(turn)
    show(turn)
''')
nb.md("## Test it without a browser")
nb.code(r'''
from pathlib import Path

from streamlit.testing.v1 import AppTest

at = AppTest.from_file(str(Path("rag_app.py").resolve()), default_timeout=60).run()
at.chat_input[0].set_value("What does fault code E-03 mean?").run()      # <-- KEY LINE: type and submit
print([m.value for m in at.markdown])
print("sources:", [e.label for e in at.expander])
''')
nb.code(r'''
at.chat_input[0].set_value("Who supplies the shrink film?").run()
reply = at.chat_message[-1]                            # the newest assistant bubble
print(reply.markdown[0].value, "| sources shown:", len(reply.expander))
''')
nb.md(r'''
## Run it

In the VS Code terminal:

```bash
cd course/session_c5          # if you are not there already
streamlit run rag_app.py
```

Ask a question, open a source, and check the answer against it. Then ask something the documents do not cover.

**What Project 3 adds** before strangers can use it: your documents, an API, a password and call limit (notebook 10), your 15 questions, and a server with HTTPS.

## Your turn

1. Show the chunks that were retrieved but **not** cited, in a second expander.
2. Add the cost of each answer under it, as in notebook 08.
3. A follow-up like "and for Line 4?" fails. Why? (Retrieval sees only the new question.) How would you rewrite it first?

## Check yourself

- [ ] I can explain why the index is cached and the chat history is not.
- [ ] I can say what a user sees when the documents do not have the answer.

**Homework (Project 3):** 15 labelled questions, then the deployed app. See `projects/P3_Industry_RAG.md`.

**Next:** Session C6, agents and tools.
''')
cleanup(nb, ["rag_app.py", "__pycache__", "../data/ops_index.json"], "Stop the app in the terminal first.")
nb.save()
