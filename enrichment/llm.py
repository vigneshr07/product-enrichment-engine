"""Ask the local model (Ollama) for one product's answer (docs/phase1-extraction-design.md, step 4).

Talks to Ollama over HTTP on this Mac (localhost), using only Python's
built-in tools. No network beyond the machine itself.

ask(prompt) returns the parsed answer plus timing and token counts,
or raises LLMError with a plain reason (timeout, Ollama not running,
answer not valid JSON). It never retries: at temperature 0 the same
prompt gives the same answer, and retries belong to Phase 5.
"""

import json
import time
import urllib.error
import urllib.request

from enrichment.prompt import SCHEMA

OLLAMA_URL = "http://localhost:11434"
MODEL = "qwen3:4b-instruct-2507-q4_K_M"   # Phase 1 model (see decisions); --model on a run changes it
TIMEOUT_SECONDS = 120   # VR: safe to change. Longer than any normal answer.
CONTEXT_TOKENS = 8192   # longest dev prompt is about 1,900 tokens; Ollama's default is 4,096


THINK_TIMEOUT_SECONDS = 600     # capacity only: room for the reasoning, same answer rules
THINK_CONTEXT_TOKENS = 32768
THINK = False   # Phase 4 (D52): thinking off, except in the run that tests thinking (--think)


def use_model(name, think=False):
    """Pick the model for this whole run (--model, --think). Default: MODEL above, no thinking."""
    global MODEL, THINK, TIMEOUT_SECONDS, CONTEXT_TOKENS
    if name:
        MODEL = name
    THINK = think
    if think:   # reasoning runs to about 5,000 tokens and 2 minutes (smoke test 2026-12-13)
        TIMEOUT_SECONDS = THINK_TIMEOUT_SECONDS
        CONTEXT_TOKENS = THINK_CONTEXT_TOKENS


class LLMError(Exception):
    """The model call failed for THIS product. The message says why, in plain words."""


class LLMUnavailable(LLMError):
    """Ollama itself is down or unreachable: a problem with the world, not the product.

    The runner stops the whole run on this instead of marking every remaining
    product as failed (found by VR stopping Ollama mid-run, 2026-12-02).
    """


UNAVAILABLE_PREFIX = "Ollama not reachable"


def _post(path, payload, timeout):
    request = urllib.request.Request(
        OLLAMA_URL + path, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())


def model_id(model=None):
    """The exact model ID (first 12 characters of its digest), like `ollama list` shows."""
    model = model or MODEL
    try:
        tags = _post_get("/api/tags")
    except OSError as error:
        raise LLMUnavailable(f"{UNAVAILABLE_PREFIX}: {error}") from error
    for entry in tags.get("models", []):
        if entry["name"] == model:
            return entry["digest"][:12]
    raise LLMError(f"model {model} is not downloaded")


def _post_get(path):
    with urllib.request.urlopen(OLLAMA_URL + path, timeout=10) as response:
        return json.loads(response.read())


def ask(prompt, model=None, timeout=None, schema=None):
    """schema: the answer shape to force; default is the extraction answer (the judge passes its own)."""
    timeout = timeout or TIMEOUT_SECONDS
    payload = {
        "model": model or MODEL,
        "think": THINK,            # Phase 4 (D52): off unless the run tests thinking
        "messages": [{"role": "user", "content": prompt}],
        "format": schema or SCHEMA,   # structured output: force the answer shape
        "stream": False,           # wait for the whole answer
        "options": {"temperature": 0, "num_ctx": CONTEXT_TOKENS},
    }
    started = time.monotonic()
    try:
        reply = _post("/api/chat", payload, timeout)
    except TimeoutError as error:
        raise LLMError(f"timed out after {timeout} s") from error
    except urllib.error.HTTPError as error:
        raise LLMError(f"Ollama error {error.code}: {error.read()[:200]!r}") from error
    except (urllib.error.URLError, OSError) as error:
        raise LLMUnavailable(f"{UNAVAILABLE_PREFIX}: {error}") from error

    # Guard: Ollama silently drops text when prompt + answer outgrow the context
    # window (no error; only its server log says "truncated"). Make it loud.
    used = (reply.get("prompt_eval_count") or 0) + (reply.get("eval_count") or 0)
    if used >= CONTEXT_TOKENS:
        raise LLMError(f"context too small: used {used} tokens, limit {CONTEXT_TOKENS}; "
                       f"text was silently cut")

    text = reply.get("message", {}).get("content", "")
    try:
        answer = json.loads(text)
    except json.JSONDecodeError as error:
        raise LLMError(f"answer is not valid JSON: {text[:200]!r}") from error

    return {
        "answer": answer,
        "seconds": round(time.monotonic() - started, 2),
        "prompt_tokens": reply.get("prompt_eval_count"),
        "answer_tokens": reply.get("eval_count"),
    }


def chat(messages, tools, model=None, timeout=None):
    """One turn of a conversation with tools (the agent, Phase 6): the model's message, either
    plain words or tool calls. Same temperature, window and no thinking as ask(); model: another
    one may decide while MODEL reads (--decider)."""
    timeout = timeout or TIMEOUT_SECONDS
    payload = {"model": model or MODEL, "think": THINK, "messages": messages, "tools": tools, "stream": False,
               "options": {"temperature": 0, "num_ctx": CONTEXT_TOKENS}}
    try:
        reply = _post("/api/chat", payload, timeout)
    except TimeoutError as error:
        raise LLMError(f"timed out after {timeout} s") from error
    except urllib.error.HTTPError as error:
        raise LLMError(f"Ollama error {error.code}: {error.read()[:200]!r}") from error
    except (urllib.error.URLError, OSError) as error:
        raise LLMUnavailable(f"{UNAVAILABLE_PREFIX}: {error}") from error
    used = (reply.get("prompt_eval_count") or 0) + (reply.get("eval_count") or 0)
    if used >= CONTEXT_TOKENS:
        raise LLMError(f"context too small: used {used} tokens, limit {CONTEXT_TOKENS}")
    message = reply["message"]
    # Ollama gives each call a random id; without it the same conversation is the same text,
    # so saved decisions replay
    calls = [{"function": {"name": c["function"]["name"], "arguments": c["function"].get("arguments") or {}}}
             for c in message.get("tool_calls") or []]
    return {"role": "assistant", "content": message.get("content", ""), **({"tool_calls": calls} if calls else {})}


if __name__ == "__main__":
    # One real call on one dev product, to see the raw answer.
    # Usage: uv run python -m enrichment.llm ic-122733615
    import csv
    import sys

    from enrichment.prompt import build_prompt

    product_id = sys.argv[1] if len(sys.argv) > 1 else "ic-122733615"
    rows = {r["product_id"]: r for r in csv.DictReader(open("data/golden/dev_input.csv"))}
    print("model ID:", model_id())
    result = ask(build_prompt(rows[product_id]))
    print(json.dumps(result, indent=2))
