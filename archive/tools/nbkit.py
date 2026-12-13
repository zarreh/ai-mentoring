"""Shared pieces for the notebook generators (gen_final.py, gen_c3.py ... gen_c7.py)."""
import os
import sys
import nbformat as nbf

ROOT = sys.argv[1] if len(sys.argv) > 1 else "out"


class NB:
    def __init__(self, folder, filename):
        self.path = os.path.join(ROOT, folder, filename)
        self.cells = []

    def md(self, s):
        self.cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))

    def code(self, s):
        self.cells.append(nbf.v4.new_code_cell(s.strip("\n")))

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        nb = nbf.v4.new_notebook()
        nb["cells"] = self.cells
        nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}}
        nbf.write(nb, self.path)
        print(f"wrote {self.path}: {len(self.cells)} cells")


def header(nb, title, when, minutes, goals, needs):
    goal_lines = "\n".join(f"{i}. {g}" for i, g in enumerate(goals, 1))
    nb.md(f"""
# {title}

**{when}** · VS Code (Jupyter) · about {minutes} minutes

By the end you can:

{goal_lines}

**Before you start:** {needs}

Lines marked `# <-- KEY LINE` are the ones to remember. Everything else is support code.
""")


SETUP = r'''
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv()                                        # reads OPENAI_API_KEY from .env
model = init_chat_model("openai:gpt-5.4-mini")       # hosted  # <-- KEY LINE
local_model = init_chat_model("ollama:llama3.2")     # local
'''
NEEDS = "Notebook 01 done: the course `.venv` is the kernel, `OPENAI_API_KEY` is in `.env`, and Ollama is running with `llama3.2` and `qwen3:4b` pulled."


def cleanup(nb, names, note=""):
    """Last cells: delete the files this notebook wrote. Off by default so Run All keeps them."""
    nb.md(("## Clean up\n\nDeletes the files this notebook wrote; running the notebook again recreates them. " + note).strip())
    nb.code(f"""
import shutil
from pathlib import Path

DELETE = False     # set to True when you have finished, then run this cell

for path in map(Path, {names!r} if DELETE else []):
    shutil.rmtree(path) if path.is_dir() else path.unlink(missing_ok=True)
""")
