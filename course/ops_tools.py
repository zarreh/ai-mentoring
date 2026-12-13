"""The tools from notebook 17, shared by notebooks 18 to 20."""
from functools import cache
from typing import Literal

from langchain.tools import tool

from ops_rag import format_context, get_store

SYSTEM = ("You are a maintenance assistant at a packaging plant. Use the tools for facts about the plant; "
          "never guess a setting, a rule or a stock level. When one tool needs a fact from another (such as a part "
          "number), call them one after the other. Open a work order only when the user asks for one.")

STOCK = {"BRG-6204": ("Roller bearing, CV-200", 8), "BLT-200": ("Conveyor belt, 400 mm", 0),
         "SW-118": ("Guard door safety switch", 2), "SNS-040": ("Speed sensor", 1),
         "JAW-33": ("Sealer jaw heater, Line 3", 2), "NOZ-07": ("Glue nozzle", 14)}
WORK_ORDERS: list[dict] = []                    # a real app would call a maintenance system here


@cache
def _store():
    return get_store()                          # built on first use, so importing needs no API key


@tool
def search_docs(query: str) -> str:
    """Search the plant's procedures, manuals and policies: settings, rules, fault codes, who to call."""
    return format_context(_store().similarity_search(query, k=4))


@tool
def check_stock(part_number: str) -> str:
    """Look up how many of a spare part are in stores. Part numbers look like BRG-6204."""
    part = STOCK.get(part_number.upper())
    if part is None:
        return f"Unknown part number {part_number}. Known parts: {', '.join(STOCK)}"
    return f"{part_number.upper()} ({part[0]}): {part[1]} on hand"


@tool
def create_work_order(line: int, problem: str, severity: Literal[1, 2, 3, 4]) -> str:
    """Open a maintenance work order. Severity 1 is the most urgent."""
    WORK_ORDERS.append({"line": line, "problem": problem, "severity": severity})
    return f"Created WO-{len(WORK_ORDERS):03d} for line {line}, severity {severity}"


TOOLS = [search_docs, check_stock, create_work_order]
