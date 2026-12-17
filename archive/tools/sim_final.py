import sys, os, re, types, subprocess, shutil, tempfile, urllib.request, json, base64, io, zlib
import nbformat
from PIL import Image
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, ToolMessage
from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.utils.function_calling import convert_to_openai_tool
which = sys.argv[1]
nbpath = os.path.abspath(which)
# Run on a throwaway copy of the course folder: notebooks write files, and a run must never overwrite real ones.
folder = os.path.dirname(nbpath)
work = os.path.join(tempfile.mkdtemp(prefix="sim_"), "course")
shutil.copytree(os.path.dirname(folder), work, ignore=shutil.ignore_patterns(
    ".env", "__pycache__", ".pytest_cache", "ops_index.json", "deploy_demo", "*.csv"))
os.chdir(os.path.join(work, os.path.basename(folder))); sys.path.insert(0, os.getcwd())  # Jupyter puts the notebook folder on sys.path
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

TAG_JSON = {"asset_id": "P-1187", "inspection_date": "2026-11-03", "temperature_c": 87.5,
            "inspector": "R. Okafor", "result": "fail", "next_due": None}

ANSWER_JSON = {"found": True, "answer": "A fake grounded answer.", "sources": [1]}
REPORT_JSON = {"reporter": "Priya", "line": 2, "equipment": "palletizer", "part_number": None, "temperature_c": None, "injury": False}
FAKE_BY_SCHEMA = {"Report": REPORT_JSON, "InspectionTag": TAG_JSON, "Answer": ANSWER_JSON, "Verdict": {"supported": True, "reason": "fake judge"}}

class FakeEmbeddings(Embeddings):
    """Bag of words hashed into a vector: texts that share words come out similar."""
    def embed_query(self, text):
        v = [0.01] * 256
        for w in re.findall(r"[a-z0-9]+", text.lower()): v[zlib.crc32(w.encode()) % 256] += 1.0
        n = sum(x * x for x in v) ** 0.5
        return [x / n for x in v]
    def embed_documents(self, texts): return [self.embed_query(t) for t in texts]

TOOL_NAMES = {"search_docs", "check_stock", "create_work_order"}

class FakeAgent(BaseChatModel):
    """A real chat model for create_agent and LangGraph: asks for one stock check, then answers."""
    bound: list = []
    @property
    def _llm_type(self): return "fake-agent"
    def bind_tools(self, tools, **kw): return FakeAgent(bound=[convert_to_openai_tool(t)["function"] for t in tools])
    def _generate(self, messages, stop=None, run_manager=None, **kw):
        names = {t["name"] for t in self.bound}
        answer_tools = [t for t in self.bound if t["name"] not in TOOL_NAMES]     # create_agent's response_format
        last, calls = messages[-1], []
        if isinstance(last, HumanMessage) and "check_stock" in names:
            calls = [{"name": "check_stock", "args": {"part_number": "BRG-6204"}, "id": f"call_{len(messages)}"}]
        elif isinstance(last, ToolMessage) and answer_tools:
            fields = answer_tools[0]["parameters"]["properties"]
            fake = {"string": "fake", "integer": 1, "number": 1.0, "boolean": True, "array": []}
            calls = [{"name": answer_tools[0]["name"], "args": {k: v.get("enum", [fake.get(v.get("type"), "fake")])[0] for k, v in fields.items()}, "id": "call_s"}]
        msg = AIMessage(content="" if calls else "Done: 8 on hand.", tool_calls=calls, usage_metadata=usage(50, 10))
        return ChatResult(generations=[ChatGeneration(message=msg)])

def split_content(messages):
    """Return (all text, image tokens). Images are charged by pixel count, not by base64 length."""
    if isinstance(messages, str): return messages, 0
    texts, image_tokens = [], 0
    for m in messages:
        content = m["content"] if isinstance(m, dict) else m.content
        for b in content if isinstance(content, list) else [{"type": "text", "text": content}]:
            if b["type"] == "image":
                w, h = Image.open(io.BytesIO(base64.b64decode(b["base64"]))).size
                image_tokens += w * h // 1000
            elif b["type"] == "audio":
                image_tokens += 100                       # stands in for audio tokens
            else:
                texts.append(b["text"])
    return " ".join(texts), image_tokens

class FakeStructured:
    def __init__(self, schema, include_raw): self.schema, self.include_raw = schema, include_raw
    def invoke(self, messages, **kw):
        data = FAKE_BY_SCHEMA.get(self.schema.__name__, NOTE_JSON)
        parsed = self.schema.model_validate(data)
        text, image_tokens = split_content(messages)
        raw = AIMessage(content=json.dumps(data), usage_metadata={**usage(120 + image_tokens, 60), "input_token_details": {"audio": image_tokens}})
        return {"raw": raw, "parsed": parsed, "parsing_error": None} if self.include_raw else parsed
    def batch(self, inputs, config=None): return [self.invoke(i) for i in inputs]

class FakeHosted:
    profile = {"max_input_tokens": 400000, "reasoning_output": True, "reasoning_effort_levels": ["low", "medium", "high"], "reasoning_effort_default": "medium", "image_inputs": True, "audio_inputs": False}
    def __init__(self, **kw): self.kw = kw
    def _answer(self, messages, effort):
        text, image_tokens = split_content(messages)
        reasoning = 900 if effort == "high" else 50 if effort == "low" else 0
        ans = None
        for tid, a in [("downtime", "984"), ("Tuesday", "Ana"), ("letter r", "6"), ("unlimited workers", "5"), ("tank", "209")]:
            if tid in str(text): ans = a
        body = f"working...\nANSWER: {ans}" if ans else "OK"
        if effort == "low" and ans == "6": body = "ANSWER: 5"  # a deliberate miss
        return AIMessage(content=body, usage_metadata=usage(len(str(text))//4 + 20 + image_tokens, 40 + reasoning, reasoning),
                         response_metadata={"model_name": "fake", "finish_reason": "stop", "model_provider": "openai"})
    def invoke(self, messages, reasoning_effort=None, **kw):
        if "audio" in self.kw.get("model_kwargs", {}).get("modalities", []):     # spoken reply
            u = {**usage(30, 100), "output_token_details": {"audio": 80}}
            return AIMessage(content="", usage_metadata=u, additional_kwargs={"audio": {"data": base64.b64encode(b"RIFF").decode(), "transcript": "fake"}})
        r = self._answer(messages, reasoning_effort)
        r.usage_metadata.setdefault('output_token_details', {})
        return r
    def stream(self, messages):
        for w in ["Hello", " there", "!"]: yield AIMessageChunk(content=w)
        yield AIMessageChunk(content="", usage_metadata=usage(25, 3))
    def with_structured_output(self, schema, include_raw=False, **kw): return FakeStructured(schema, include_raw)
    def __or__(self, other):                      # `model | parser`: answer a JSON request with canned JSON
        from langchain_core.runnables import RunnableLambda
        def call(messages):
            if "as JSON" in str(messages):
                return AIMessage(content='```json\n{"summary": "Belt jam", "category": "equipment", "severity": 3, "location": "Line 3", "action_items": ["Inspect belt"], "needs_followup": true}\n```')
            return self.invoke(messages)
        return RunnableLambda(call) | other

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

from langchain_core.runnables.graph import Graph          # drawing calls a web service: fake it
_png = io.BytesIO(); Image.new("RGB", (8, 8), "white").save(_png, "PNG")
Graph.draw_mermaid_png = lambda self, **k: _png.getvalue()

# speech: no model downloads, no voice, no transcription service
import wave
import piper_tts, piper_tts.download_voices, faster_whisper, openai
class FakeVoice:
    def synthesize_wav(self, text, wav_file, **kw):
        wav_file.setnchannels(1); wav_file.setsampwidth(2); wav_file.setframerate(16000)
        wav_file.writeframes(bytes([1, 0, 255, 255]) * 8000)
piper_tts.PiperVoice.load = staticmethod(lambda *a, **k: FakeVoice())
piper_tts.download_voices.download_voice = lambda *a, **k: None
class FakeWhisper:
    def __init__(self, *a, **k): pass
    def transcribe(self, path, **k): return iter([types.SimpleNamespace(text=" Line 2 palletizer, a fake transcript.")]), None
faster_whisper.WhisperModel = FakeWhisper
class FakeOpenAI:
    def __init__(self, *a, **k):
        self.audio = types.SimpleNamespace(transcriptions=types.SimpleNamespace(
            create=lambda **k: types.SimpleNamespace(text="Line two palletizer, a fake transcript.")))
openai.OpenAI = FakeOpenAI

import langchain.embeddings as lce
lce.init_embeddings = lambda name, **k: FakeEmbeddings()

import langchain.chat_models as lcm
def fake_init(name="", **k):
    if os.path.basename(folder) in ("session_c6", "session_c7"): return FakeAgent()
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
