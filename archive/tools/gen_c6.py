"""Generate the Session C6 notebooks (17-18): tools and the agent loop by hand, then the same loop as a LangGraph graph."""
from nbkit import NB, header, cleanup

NEEDS_C6 = ("Sessions C4 and C5 done, `OPENAI_API_KEY` in `.env`, the packages from `requirements.txt` installed, and "
            "`llama3.2` in Ollama. Run the notebooks from the `session_c6` folder.")

SETUP_C6 = r'''
import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

sys.path.append("..")                        # so Python finds the modules in course/
load_dotenv()
model = init_chat_model("openai:gpt-5.4-mini")
'''

# =====================================================================
# 17 Tools by hand
# =====================================================================
nb = NB("session_c6", "17_Tools_and_the_Agent_Loop.ipynb")
header(nb, "17 · Tools and the Agent Loop, by Hand", "Session C6", 30,
       ["Describe a Python function to a model as a tool.",
        "Run the tool the model asks for and send back the result.",
        "Write the agent loop yourself, with a step limit."],
       NEEDS_C6)
nb.md(r'''
## What an agent is

A model can only write text. A **tool** is a function **you** offer it. An **agent** is a model, some tools, and a **loop**:

```
question ──> model ──> "call check_stock(...)" ──> your code runs it ──> result ──> model ──> answer
                ^                                                                    |
                └──────────────────── until the model asks for nothing ──────────────┘
```
''')
nb.code(SETUP_C6)
nb.md("## 1. A tool is a function with a description")
nb.code(r'''
from langchain.tools import tool

STOCK = {"BRG-6204": 8, "BLT-200": 0, "SW-118": 2, "SNS-040": 1}


@tool                                                                  # <-- KEY LINE
def check_stock(part_number: str) -> str:
    """Look up how many of a spare part are in stores. Part numbers look like BRG-6204."""
    if part_number.upper() not in STOCK:
        return f"Unknown part number {part_number}. Known parts: {', '.join(STOCK)}"
    return f"{part_number.upper()}: {STOCK[part_number.upper()]} on hand"
''')
nb.code(r'''
print(check_stock.name)
print(check_stock.description)
print(check_stock.args)
''')
nb.md(r'''
The model never sees your code. It sees only the **name**, the **docstring** and the **argument types**, so write them for the model.

## 2. The model asks, it does not run
''')
nb.code(r'''
from langchain.messages import HumanMessage

model_with_tools = model.bind_tools([check_stock])                     # <-- KEY LINE: offer the tool

question = HumanMessage("Do we have a spare bearing, BRG-6204?")
reply = model_with_tools.invoke([question])
print("text:", repr(reply.text))
print("tool calls:", reply.tool_calls)
''')
nb.md(r'''
No text, and nothing has been looked up. The reply is a **request**: a tool name, arguments and an id. Your code runs it and sends back a `ToolMessage` with the same id.
''')
nb.code(r'''
messages = [question, reply]
for call in reply.tool_calls:
    messages.append(check_stock.invoke(call))                          # <-- KEY LINE: returns a ToolMessage

print(type(messages[-1]).__name__, "->", messages[-1].content)
print(model_with_tools.invoke(messages).text)
''')
nb.md(r'''
## 3. More tools

Search (your Session C4 retriever) and an **action**. A tool that changes something deserves more care than one that only reads.
''')
nb.code(r'''
from typing import Literal

from ops_rag import format_context, get_store

store = get_store()
WORK_ORDERS = []


@tool
def search_docs(query: str) -> str:
    """Search the plant's procedures, manuals and policies: settings, rules, fault codes, who to call."""
    return format_context(store.similarity_search(query, k=4))


@tool
def create_work_order(line: int, problem: str, severity: Literal[1, 2, 3, 4]) -> str:
    """Open a maintenance work order. Severity 1 is the most urgent."""
    WORK_ORDERS.append({"line": line, "problem": problem, "severity": severity})
    return f"Created WO-{len(WORK_ORDERS):03d} for line {line}, severity {severity}"


TOOLS = [search_docs, check_stock, create_work_order]
''')
nb.md("## 4. The loop")
nb.code(r'''
from langchain.messages import SystemMessage

SYSTEM = ("You are a maintenance assistant at a packaging plant. Use the tools for facts about the plant; "
          "never guess a setting, a rule or a stock level. When one tool needs a fact from another (such as a part "
          "number), call them one after the other. Open a work order only when the user asks for one.")


def run_agent(question, m=model, max_steps=6):
    by_name = {t.name: t for t in TOOLS}
    m = m.bind_tools(TOOLS)
    messages = [SystemMessage(SYSTEM), HumanMessage(question)]
    for step in range(1, max_steps + 1):                              # a limit, so it cannot loop forever
        reply = m.invoke(messages)
        messages.append(reply)
        if not reply.tool_calls:                                      # <-- KEY LINE: nothing asked, we are done
            return reply.text, messages
        for call in reply.tool_calls:
            print(f"step {step}: {call['name']}({call['args']})")
            messages.append(by_name[call["name"]].invoke(call))
    return "Stopped: step limit reached.", messages
''')
nb.code(r'''
QUESTION = "Line 3 conveyor shows E-03. What does it mean, do we have the part? If we do, open a work order."

answer, trace = run_agent(QUESTION)
print("\n" + answer)
''')
nb.code(r'''
print(WORK_ORDERS)
print(len(trace), "messages:", [m.type for m in trace])
''')
nb.md(r'''
Nobody wrote "search first, then check stock". The model chose the order from the descriptions. It can also choose badly, so **read the trace**: did it confirm the right part was in stock **before** it opened the order? It does not always. When an action depends on a condition, check the condition in code, inside the tool.

## 5. A local model in the same loop
''')
nb.code(r'''
local_model = init_chat_model("ollama:llama3.2", temperature=0)

answer, _ = run_agent("How many BRG-6204 bearings are in stores?", m=local_model)
print("\n" + answer)
''')
nb.md(r'''
Small local models call tools, but they pick the wrong tool or wrong arguments more often. Test before you rely on one.

## What this loop is missing

A wrong tool name crashes it. It forgets everything between questions. You cannot watch it, pause it or replay it. Writing all that yourself is the job of **LangGraph**.

## Your turn

1. Change the docstring of `check_stock` to "Does something with parts." and run the question again.
2. Ask for something no tool can do ("Email the supervisor"). What does the model say?
3. Add a `list_work_orders` tool.

## Check yourself

- [ ] I can say who decides to call a tool and who runs it.
- [ ] I can explain why the loop needs a step limit.

**Next:** Notebook 18, the same loop as a graph.
''')
cleanup(nb, ["__pycache__", "../data/ops_index.json"])
nb.save()

# =====================================================================
# 18 LangGraph
# =====================================================================
nb = NB("session_c6", "18_The_Agent_as_a_LangGraph_Graph.ipynb")
header(nb, "18 · The Agent as a LangGraph Graph", "Session C6", 30,
       ["Build an agent from a state, two nodes and three edges.",
        "Follow its steps as it runs, limit them, and handle tool errors.",
        "Give it memory with a checkpointer."],
       NEEDS_C6)
nb.md(r'''
## Three ideas

| Idea | Meaning |
|---|---|
| **State** | The data passed around. Here: the list of messages |
| **Node** | A function that reads the state and returns what to add |
| **Edge** | Which node runs next. A **conditional** edge decides from the state |

The tools are the ones from notebook 17, now in `course/ops_tools.py`.
''')
nb.code(SETUP_C6 + r'''
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from ops_tools import SYSTEM, TOOLS
''')
nb.md("## 1. The agent node\n\nOne model call. It returns **only the new message**; the state appends it.")
nb.code(r'''
model_with_tools = model.bind_tools(TOOLS)


def agent(state: MessagesState):
    reply = model_with_tools.invoke([SystemMessage(SYSTEM)] + state["messages"])
    return {"messages": [reply]}                                       # <-- KEY LINE: what to add to the state
''')
nb.md("## 2. The graph\n\n`ToolNode` runs whatever tool calls are in the last message. `tools_condition` sends the run to `tools` if there are any, and ends it if not. The drawing below **is** your `for` loop: the dotted lines are the choice, and `tools -> agent` is the next step.")
nb.code(r'''
builder = StateGraph(MessagesState)
builder.add_node("agent", agent)
builder.add_node("tools", ToolNode(TOOLS))

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)      # agent -> tools, or the end
builder.add_edge("tools", "agent")                           # <-- KEY LINE: the loop

graph = builder.compile()
''')
nb.code(r'''
from IPython.display import Image, display

display(Image(graph.get_graph().draw_mermaid_png()))     # drawn by mermaid.ink: needs internet
''')
nb.code(r'''
QUESTION = "Line 3 conveyor shows E-03. What does it mean and do we have the part?"

result = graph.invoke({"messages": [HumanMessage(QUESTION)]})          # <-- KEY LINE
for message in result["messages"]:
    message.pretty_print()
''')
nb.md("## 3. Watch it run\n\n`stream` reports after every node. **Read the trace**: a model may guess an argument (a fault code as a part number) before it has looked it up. A clear error message from the tool lets it recover.")
nb.code(r'''
for update in graph.stream({"messages": [HumanMessage(QUESTION)]}, stream_mode="updates"):
    for node, change in update.items():
        message = change["messages"][-1]
        print(f"{node:<6}", getattr(message, "tool_calls", None) or message.text[:100])
''')
nb.md("## 4. The router, written yourself\n\n`tools_condition` is a few lines. Writing it shows you can route on anything in the state.")
nb.code(r'''
def route(state: MessagesState):
    return "tools" if state["messages"][-1].tool_calls else END       # <-- KEY LINE


wants_tool = AIMessage("", tool_calls=[{"name": "check_stock", "args": {"part_number": "BLT-200"}, "id": "1"}])
print(route({"messages": [wants_tool]}))
print(route({"messages": [AIMessage("All done.")]}))
''')
nb.md("## 5. Limits\n\n`recursion_limit` caps the number of steps in one run.")
nb.code(r'''
from langgraph.errors import GraphRecursionError

try:
    graph.invoke({"messages": [HumanMessage(QUESTION)]}, {"recursion_limit": 2})    # <-- KEY LINE
except GraphRecursionError:
    print("stopped at the step limit")
''')
nb.md("## 6. Bad tool arguments\n\nHere is a graph with only the tool node, given a call with `severity=9`.")
nb.code(r'''
only_tools = StateGraph(MessagesState)
only_tools.add_node("tools", ToolNode(TOOLS))
only_tools.add_edge(START, "tools")

bad = AIMessage("", tool_calls=[{"name": "create_work_order", "args": {"line": 3, "problem": "jam", "severity": 9}, "id": "1"}])
print(only_tools.compile().invoke({"messages": [bad]})["messages"][-1].content)
''')
nb.md(r'''
The error goes back **to the model as a message**, so it can correct itself. An error raised **inside** your tool still stops the run: return a clear text for problems you expect, as `check_stock` does for an unknown part.

## 7. Memory

A **checkpointer** saves the state after each step, under a `thread_id`.
''')
nb.code(r'''
from langgraph.checkpoint.memory import InMemorySaver

chat = builder.compile(checkpointer=InMemorySaver())                   # <-- KEY LINE
config = {"configurable": {"thread_id": "night-shift"}}

for text in ["How many BRG-6204 bearings do we have?", "And the belt, BLT-200?"]:
    reply = chat.invoke({"messages": [HumanMessage(text)]}, config)
    print(f"{text}\n  {reply['messages'][-1].text}")

print("\nmessages in this thread:", len(chat.get_state(config).values["messages"]))
''')
nb.md(r'''
The second question has no verb and still works: the thread holds the history. Another `thread_id` starts empty. `InMemorySaver` forgets on restart; a database checkpointer does not.

## Your turn

1. Run the second question with a new `thread_id`.
2. Add a node that runs before `tools` and prints every action the agent is about to take.
3. Make `route` end the run when the agent asks for `create_work_order`, and see what the user gets.

## Homework 6

A graph agent with **2 or 3 tools from your industry** (at least one reads data, one does an action on a list or a file). One test per tool, and one test of `route` with a hand-made message. Keep it: you rebuild it in Session C7.

## Check yourself

- [ ] I can draw the graph and say what each edge does.
- [ ] I can explain what the checkpointer stores.

**Next:** Session C7, the same agent with `create_agent`, and LangGraph Studio.
''')
cleanup(nb, ["__pycache__", "../data/ops_index.json"])
nb.save()
