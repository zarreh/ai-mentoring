import sys, os, re, types, subprocess, shutil, urllib.request, json
import nbformat
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
which = sys.argv[1]
nbpath = os.path.abspath(which)
base = "/tmp/claude-0/s/397376082809/scratchpad"
os.chdir(os.path.dirname(nbpath)); sys.path.insert(0, os.getcwd())  # Jupyter puts the notebook folder on sys.path
os.environ["OPENAI_API_KEY"] = "sk-test"

# ---- fakes
class FakeEnc:
    def encode(self, s): return [hash(s[i:i+4]) % 1000 for i in range(0, len(s), 4)]
    def decode(self, ids): return "<tok>"
import tiktoken
tiktoken.get_encoding = lambda name: FakeEnc()

def usage(inp, out, reasoning=0):
    u = {"input_tokens": inp, "output_tokens": out, "total_tokens": inp + out}
    if reasoning: u["output_token_details"] = {"reasoning": reasoning}
    return u

NOTE_JSON = {"summary": "Packaging machine jammed", "category": "equipment", "severity": 3, "location": "Line 3",
             "action_items": ["inspect belt", "inspect bearing"], "needs_followup": True}

class FakeStructured:
    def __init__(self, schema, include_raw): self.schema, self.include_raw = schema, include_raw
    def invoke(self, messages, **kw):
        parsed = self.schema.model_validate(NOTE_JSON)
        raw = AIMessage(content=json.dumps(NOTE_JSON), usage_metadata=usage(120, 60))
        return {"raw": raw, "parsed": parsed, "parsing_error": None} if self.include_raw else parsed
    def batch(self, inputs, config=None): return [self.invoke(i) for i in inputs]

class FakeHosted:
    profile = {"max_input_tokens": 400000, "reasoning_output": True, "reasoning_effort_levels": ["low", "medium", "high"], "reasoning_effort_default": "medium"}
    def __init__(self, **kw): self.kw = kw
    def _answer(self, messages, effort):
        text = messages if isinstance(messages, str) else " ".join(m["content"] if isinstance(m, dict) else m.content for m in messages)
        reasoning = 900 if effort == "high" else 50 if effort == "low" else 0
        ans = None
        for tid, a in [("downtime", "984"), ("Tuesday", "Ana"), ("letter r", "6"), ("unlimited workers", "5"), ("tank", "209")]:
            if tid in str(text): ans = a
        body = f"working...\nANSWER: {ans}" if ans else "OK"
        if effort == "low" and ans == "6": body = "ANSWER: 5"  # a deliberate miss
        return AIMessage(content=body, usage_metadata=usage(len(str(text))//4 + 20, 40 + reasoning, reasoning),
                         response_metadata={"model_name": "fake", "finish_reason": "stop", "model_provider": "openai"})
    def invoke(self, messages, reasoning_effort=None, **kw):
        r = self._answer(messages, reasoning_effort)
        r.usage_metadata.setdefault('output_token_details', {})
        return r
    def stream(self, messages):
        for w in ["Hello", " there", "!"]: yield AIMessageChunk(content=w)
        yield AIMessageChunk(content="", usage_metadata=usage(25, 3))
    def with_structured_output(self, schema, include_raw=False, **kw): return FakeStructured(schema, include_raw)

class FakeOllama(FakeHosted):
    profile = None
    def __init__(self, model=None, **kw): self.model, self.kw = model, kw
    def invoke(self, messages, **kw):
        r = self._answer(messages, None)
        if "qwen" in str(self.model):
            r.usage_metadata = usage(30, 500)
            r.additional_kwargs["reasoning_content"] = "thinking " * 50
        else:
            r.usage_metadata = usage(40, 30)
            if "letter r" in str(messages): r.content = "ANSWER: 4"
        return r

import langchain.chat_models as lcm
def fake_init(name="", **k):
    if name.startswith("ollama:"): return FakeOllama(model=name.split(":", 1)[1], **k)
    return FakeHosted(**k)
lcm.init_chat_model = fake_init

# subprocess/network patches for notebook 2 setup
class R: returncode = 0; stdout = "fake"; stderr = ""
subprocess.run = lambda *a, **k: R()
class P:
    def __init__(self, *a, **k): pass
    def terminate(self): pass
subprocess.Popen = P
shutil.which = lambda n: "/usr/bin/ollama"
urllib.request.urlopen = lambda *a, **k: None

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def fake_show(): plt.savefig("chart_sim.png", dpi=110)
plt.show = fake_show

ns = {"display": lambda x: print(x if not hasattr(x, "to_string") else x.to_string()), "__name__": "__main__"}
nb = nbformat.read(nbpath, as_version=4)
for i, c in enumerate(nb.cells):
    if c.cell_type != "code": continue
    if c.source.startswith("%%writefile"):
        first, _, body = c.source.partition("\n")
        args = first.split()[1:]
        with open(args[-1], "a" if "-a" in args else "w") as f: f.write(body + "\n")
        print(f"--- cell {i}: wrote {args[-1]}"); continue
    lines = []
    for l in c.source.splitlines():
        s = l.lstrip()
        lines.append(l[: len(l) - len(s)] + "pass" if s.startswith(("%", "!")) else l)
    src = "\n".join(lines)
    print(f"--- cell {i}")
    try:
        exec(compile(src, f"cell{i}", "exec"), ns)
    except Exception as e:
        import traceback; traceback.print_exc()
        print("FAILED cell", i); sys.exit(1)
print("ALL CELLS EXECUTED")
