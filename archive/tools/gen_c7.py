"""Generate the Session C7 notebooks (19-20): agents with create_agent, and LangGraph Studio."""
from nbkit import NB, header, cleanup

NEEDS_C7 = ("Session C6 done, `OPENAI_API_KEY` in `.env`, and the packages from `requirements.txt` installed. "
            "Run the notebooks from the `session_c7` folder.")

SETUP_C7 = r'''
import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

sys.path.append("..")                        # so Python finds the modules in course/
load_dotenv()
model = init_chat_model("openai:gpt-5.4-mini")
'''

# =====================================================================
# 19 create_agent
# =====================================================================
nb = NB("session_c7", "19_Agents_with_create_agent.ipynb")
header(nb, "19 · Agents with `create_agent`", "Session C7", 30,
       ["Build the Session C6 agent in one call.",
        "Add limits, a structured final answer and memory.",
        "Test an agent without a model, and say when to build the graph yourself."],
       NEEDS_C7)
nb.md(r'''
## The graph you built is the common one

A model that calls tools until it is done is often called a **ReAct agent** (reason, act). LangChain ships it as `create_agent`. Under it is a LangGraph graph like yours.

The older name, `create_react_agent` from `langgraph.prebuilt`, is deprecated. You will still meet it in tutorials.
''')
nb.code(SETUP_C7)
nb.code(r'''
from langchain.agents import create_agent
from langchain.messages import HumanMessage

from ops_tools import SYSTEM, TOOLS, check_stock, search_docs

agent = create_agent(model, TOOLS, system_prompt=SYSTEM)          # <-- KEY LINE: notebook 18 in one line
''')
nb.code(r'''
from IPython.display import Image, display

display(Image(agent.get_graph().draw_mermaid_png()))     # drawn by mermaid.ink: needs internet
''')
nb.code(r'''
result = agent.invoke({"messages": [HumanMessage("Line 3 conveyor shows E-03. What does it mean and do we have the part?")]})
for message in result["messages"]:
    message.pretty_print()
''')
nb.md(r'''
Same nodes, same messages. `invoke` and `stream` work as before, because it **is** a compiled graph.

## 1. Limits with middleware

**Middleware** adds behaviour around the loop without rewriting it.
''')
nb.code(r'''
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware

limited = create_agent(model, TOOLS, system_prompt=SYSTEM, middleware=[
    ModelCallLimitMiddleware(run_limit=5),                                        # <-- KEY LINE: cost cap
    ToolCallLimitMiddleware(tool_name="create_work_order", run_limit=1),          # one order per request
])

result = limited.invoke({"messages": [HumanMessage("Open three work orders for Line 3: jam, noise, sensor.")]})
print(result["messages"][-1].text)
''')
nb.md("## 2. A structured final answer\n\nWhen code reads the result, ask for a schema, as in notebook 05.")
nb.code(r'''
from typing import Literal

from pydantic import BaseModel, Field


class StockReport(BaseModel):
    part_number: str
    on_hand: int
    action: Literal["none", "reorder"] = Field(description="reorder if stock is below the minimum in the documents")


reporter = create_agent(model, [check_stock, search_docs], system_prompt=SYSTEM, response_format=StockReport)

result = reporter.invoke({"messages": [HumanMessage("Report on part BLT-200.")]})
result["structured_response"]                                                     # <-- KEY LINE
''')
nb.md("## 3. Memory\n\nThe same checkpointer as before.")
nb.code(r'''
from langgraph.checkpoint.memory import InMemorySaver

chat = create_agent(model, TOOLS, system_prompt=SYSTEM, checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "1"}}

chat.invoke({"messages": [HumanMessage("We are working on Line 4 today.")]}, config)
print(chat.invoke({"messages": [HumanMessage("What do I set the sealer jaw to?")]}, config)["messages"][-1].text)
''')
nb.md(r'''
## 4. Test it without a model

A **scripted model** returns what you tell it to. The test then checks **your** part: that the tool ran and its result went back.
''')
nb.code(r'''
%%writefile test_agent.py
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))      # course/, for ops_tools

from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from ops_tools import TOOLS


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def test_agent_runs_the_tool_the_model_asks_for():
    call = {"name": "check_stock", "args": {"part_number": "BRG-6204"}, "id": "1"}
    model = ScriptedModel(messages=iter([AIMessage(content="", tool_calls=[call]), AIMessage(content="We have 8.")]))

    result = create_agent(model, TOOLS).invoke({"messages": [("user", "Any bearings?")]})

    assert "8 on hand" in result["messages"][-2].content       # the tool really ran
    assert result["messages"][-1].content == "We have 8."
''')
nb.code(r'''
!{sys.executable} -m pytest -q test_agent.py
''')
nb.md(r'''
Whether the real model **chooses** the right tool is a question for evaluation, not for a unit test.

## 5. Which one do I use?

| Use `create_agent` when | Build the graph yourself when |
|---|---|
| One model with tools in a loop | Steps must happen in a fixed order |
| Standard needs: limits, memory, structured output | Branches, parallel work, a review step |
| You want to ship quickly | You need to control exactly what each step sees |

Do you need an agent at all? If the steps are always the same, write them as ordinary code: it is cheaper and easier to test. Your RAG app is not an agent, and should not be.

## Your turn

1. Set `ModelCallLimitMiddleware(run_limit=1)` and ask a question that needs a tool.
2. Add a second test: an unknown part number gets a helpful message.
3. Stream the agent with `stream_mode="updates"`, as in notebook 18.

## Check yourself

- [ ] I can say what `create_agent` builds.
- [ ] I can give one case for a hand-built graph.

**Next:** Notebook 20, see both agents in LangGraph Studio.
''')
cleanup(nb, ["test_agent.py", "__pycache__", ".pytest_cache", "../data/ops_index.json"])
nb.save()

# =====================================================================
# 20 Studio
# =====================================================================
nb = NB("session_c7", "20_LangGraph_Studio.ipynb")
header(nb, "20 · LangGraph Studio", "Session C7", 25,
       ["Serve your agents locally and open them in Studio.",
        "Read the state at each step, then re-run or edit from any step.",
        "Find and explain a failed run."],
       NEEDS_C7 + " A free account at [smith.langchain.com](https://smith.langchain.com).")
nb.md(r'''
## What Studio is

A web page that draws your graph and shows every step of a run. The **agent runs on your computer**; the page connects to it.

**Set up once.** Create an API key at smith.langchain.com and add two lines to `course/.env`:

```
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=false
```

With tracing off, run data stays on your computer. Turning it on sends your prompts and answers to LangSmith: not for sensitive data.

## 1. The agents in a file

Studio loads graphs from Python files. This file holds **both** agents. One of them has a bug: you will find it in Studio.
''')
nb.code(r'''
%%writefile agent.py
# The two agents of Sessions C6 and C7, for LangGraph Studio. One of the graphs has a bug.
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))      # course/, for ops_tools

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from ops_tools import SYSTEM, TOOLS

load_dotenv()
model = init_chat_model("openai:gpt-5.4-mini")
model_with_tools = model.bind_tools(TOOLS)


def call_model(state: MessagesState):
    return {"messages": [model_with_tools.invoke([SystemMessage(SYSTEM)] + state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("agent", call_model)
builder.add_node("tools", ToolNode(TOOLS))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", END)

hand_built = builder.compile()                                    # no checkpointer: the server provides one
ready_made = create_agent(model, TOOLS, system_prompt=SYSTEM)
''')
nb.md("**The config file** tells the server which graphs to serve and where the keys are.")
nb.code(r'''
%%writefile langgraph.json
{
  "dependencies": ["."],
  "graphs": {
    "hand_built": "./agent.py:hand_built",
    "ready_made": "./agent.py:ready_made"
  },
  "env": "../.env"
}
''')
nb.code(r'''
import sys

sys.path.append("..")
from agent import hand_built, ready_made      # if this works, the server can load them too

print("hand_built:", list(hand_built.nodes))
print("ready_made:", list(ready_made.nodes))
''')
nb.md(r'''
## 2. Start the server

In the VS Code terminal, with the `.venv` active:

```bash
cd course/session_c7
langgraph dev                  # Safari users: langgraph dev --tunnel
```

It prints a **Studio UI** link and opens it. Saving `agent.py` reloads the server. Stop it with `Ctrl+C`.

## 3. Things to do in Studio

1. Choose **ready_made**. Ask: *"Line 3 conveyor shows E-03. Do we have the part?"* Watch the nodes light up.
2. Open each step and read the state: the tool arguments, the tool result, the token counts.
3. **Re-run from here** on the last `agent` step. Is the answer identical?
4. **Edit** a tool result (say the stock is 0), **fork**, and see the answer change. The old run is kept.
5. Choose **hand_built** and ask the same question. Something is wrong. Find it in the graph view and in the thread.
6. Fix it in `agent.py`, save, and run again.
''')
nb.md(r'''
## Homework 7

1. Rebuild your Homework 6 agent with `create_agent` and add it to a `langgraph.json` next to the graph version.
2. Ask both the same five questions. Note one difference in behaviour, cost or steps.
3. Take one **failed run**, and use Studio to show which step went wrong and why. Fix it and add a test.

## Check yourself

- [ ] I can find the step where a run went wrong.
- [ ] I can explain what forking a run does.

This ends the core. The intermediate tier starts with better retrieval, then comes back to this agent: tracing, MCP, approval and memory.
''')
cleanup(nb, ["agent.py", "langgraph.json", ".langgraph_api", "__pycache__", "../data/ops_index.json"], "Stop `langgraph dev` first.")
nb.save()
