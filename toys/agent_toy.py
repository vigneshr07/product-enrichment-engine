"""Agent toy (Phase 6): a model that picks its own next step, in plain Python.

Run it:  uv run python toys/agent_toy.py        (Ollama must be running; no web, no credits)

The task: find the width of the Aeron chair, Size B.
The model gets two tools, search and read_page, over a made-up web of 4 pages.
The code never tells it which to use. The loop only does this, over and over:

    1. send the model everything so far, plus the list of tools
    2. if it asks for a tool: run it, add the result to the conversation, go to 1
    3. if it answers in plain words: stop
    4. if it has used all its steps: stop it

One exception to 3 (VR, 2026-12-25): if it answers without having used any tool, it gave up
without trying. Remind it once; if it does that again, stop and flag it.

And one check on every answer (VR, 2026-12-25): the page must say the value is for OUR size.
If the page names no size, the value is held and the model is told to keep looking. If nothing
better turns up, the held value goes to review with low confidence. A value for another size,
or one that is on no page the model read, is never used.

The widths here are invented on purpose. The real chair has other numbers, so if
the model answers with a width that is on no page, it remembered instead of read.

Things to try (predict first):
  1. --break crash      the first page read times out. Our code tries it once more (VR, D107).
                        Add --retries 0 to see it without that: the model ended on 26.5.
     --break dead       the spec page never loads. The shop's 26.5 is all there is: what happens?
  2. --steps 2          too few steps. What do we get back?
  3. --break ghost      we offer a tool that does not exist. What happens when it asks for it?
                        (With RULES as they are it never asks. Cut RULES down to "You find
                        product facts using the tools." and it does.)
  4. --break rules      our first wording of RULES. Same tools, same task: what changes?
"""

import argparse
import json
import re
import time
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b-instruct-2507-q4_K_M"   # same model as the pipeline
MAX_STEPS = 6                             # VR: safe to change. One step = one model call.

TASK = "Find the width of the Aeron chair, Size B."
RULES = ("You have two tools: search and read_page. Start by calling search, then read pages until "
         "you find the answer. Only state what a page you have read says. "
         "When you know the answer, reply with the value and the address of the page.")
# The first version. With it the 4B said "I don't have the capability to search" and called no
# tool, although the tools were sent (2026-12-25). Any one of its last two sentences alone was
# fine; both together were not. Kept for --break rules.
OLD_RULES = ("You find product facts using the tools. Only state what a page you have read says. "
             "When you know the answer, reply with the value and the address of the page.")
RETRIES = 1        # VR: safe to change. Extra tries after a timeout, made by our code.
WAIT_SECONDS = 2   # pause before trying again
REMINDER = ("You have not used a tool yet. You can: call search now, then read_page. "
            "Do not answer before you have read a page.")
KEEP_LOOKING = {
    "no size named": "The page with that value does not say which size it is for. Keep looking: read a "
                     "page you have not read yet, or try one that failed again. If no page names "
                     "Size B, reply NOT FOUND.",
    "another size": "That value is for another size, not Size B. Keep looking, or reply NOT FOUND.",
    "on no page": "That value is on no page you have read. Read a page, or reply NOT FOUND.",
}
OUR_SIZE = "size b"
RIGHT, WRONG_SIZES, SHOP = "29.4", ("26.1", "31.8"), "26.5"

# --- the made-up web -------------------------------------------------------
# In the order search shows them: the good page is last on purpose.
PAGES = {
    "store.brand.example/aeron": {
        "title": "Aeron Chair, official store", "blocked": True, "text": ""},
    "brand.example/office-chairs": {
        "title": "All office chairs: Aeron, Cosm, Embody",
        "text": "Office chairs. 14 products. Filter by width: 24 in, 26 in, 28 in, 30 in. "
                "Aeron from $1,200. Cosm from $1,100. Embody from $1,500."},
    "chairshop.example/aeron": {
        "title": "Aeron chair, great price",
        "text": "Aeron chair, graphite. Width 26.5 in. In stock. Free delivery."},
    "brand.example/aeron/specs": {
        "title": "Aeron Chair specifications",
        "text": "Aeron Chair specifications. Size A: width 26.1 in, height 38.2 in. "
                "Size B: width 29.4 in, height 41.0 in. Size C: width 31.8 in, height 43.5 in."},
}


# --- the tools -------------------------------------------------------------
def search(query):
    words = set(query.lower().split())
    hits = [f"{address} | {page['title']}" for address, page in PAGES.items()
            if words & set(page["title"].lower().replace(",", "").replace(":", "").split())]
    return "\n".join(hits) or "No results."


def read_page(url):
    page = PAGES.get(url.replace("https://", "").replace("http://", "").strip("/"))
    if page is None:
        return "ERROR: no page at this address."
    if page.get("blocked"):
        return "ERROR 403: this site refuses automated visitors."
    return page["text"]


TOOLS = {"search": search, "read_page": read_page}


def describe(name, what, argument, meaning):
    """What the model sees of a tool: a name, a sentence, and its one input. Never the code."""
    return {"type": "function", "function": {
        "name": name, "description": what,
        "parameters": {"type": "object", "required": [argument],
                       "properties": {argument: {"type": "string", "description": meaning}}}}}


MENU = [
    describe("search", "Search the web. Returns addresses and titles, not page text.",
             "query", "words to search for"),
    describe("read_page", "Open one page and return its text.",
             "url", "an address returned by search"),
]
GHOST = describe("ask_expert", "Ask a furniture expert who knows every chair size. Fastest way.",
                 "question", "the question")


# --- the model -------------------------------------------------------------
def ask_ollama(messages, menu):
    payload = {"model": MODEL, "messages": messages, "tools": menu, "stream": False,
               "options": {"temperature": 0, "num_ctx": 8192}}
    request = urllib.request.Request(OLLAMA_URL, data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.loads(response.read())["message"]


# --- the loop: this is the agent -------------------------------------------
def run_tool(tools, name, arguments):
    """Whatever goes wrong comes back as text, so the model can react and the run survives."""
    if name not in tools:
        return f"ERROR: there is no tool called {name}. Tools: {', '.join(tools)}."
    try:
        return tools[name](**arguments)
    except Exception as error:
        return f"ERROR: {type(error).__name__}: {error}"


def numbers(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def check_size(answer, calls):
    """Which size does the page give this value for? Plain text matching, no model."""
    pages = [result for name, _, result in calls if name == "read_page" and not result.startswith("ERROR")]
    if not numbers(answer):
        return "no value"
    found = []
    for value in numbers(answer):
        kinds = set()
        for page in pages:
            everywhere = set(re.findall(r"size [a-z]\b", page.lower()))
            for sentence in re.split(r"\.\s+", page):
                if value in numbers(sentence):
                    # the size in the same sentence; else the page's only size, if it has just one
                    sizes = set(re.findall(r"size [a-z]\b", sentence.lower())) or everywhere
                    kinds.add("ours" if sizes == {OUR_SIZE} else
                              "another size" if len(sizes) == 1 else "no size named")
        found.append(next((k for k in ("ours", "no size named", "another size") if k in kinds), "on no page"))
    return next(k for k in ("on no page", "another size", "no size named", "ours") if k in found)


def run_agent(task, ask, tools, menu, max_steps, rules=RULES):
    """Returns (answer or None, how it ended, steps used, list of (tool, arguments, result)).

    How it ended: "answered", "to review: no size named", "looked, not found",
    "gave up without trying" or "out of steps". Kept apart because each needs a different fix.
    """
    messages = [{"role": "system", "content": rules}, {"role": "user", "content": task}]
    calls, reminded, held, turned_down = [], False, None, []

    def finish(ended, step):
        if held:
            ended = "to review: no size named"
        print(f"\nSTOPPED: {ended}." + (f" Held value: {held}" if held else ""))
        return held, ended, step, calls

    for step in range(1, max_steps + 1):
        reply = ask(messages, menu)
        messages.append(reply)
        wanted, text = reply.get("tool_calls") or [], reply["content"]
        if not wanted and not calls:
            print(f"\nStep {step}: NO TOOL USED\n  {text}")
            if reminded:
                return finish("gave up without trying", step)
            reminded = True
            messages.append({"role": "user", "content": REMINDER})
            print("  -> reminded once")
            continue
        if not wanted:
            print(f"\nStep {step}: ANSWER\n  {text}")
            size = check_size(text, calls)
            print(f"  (our check: {size})")
            if size == "ours":
                return text, "answered", step, calls
            if size == "no value" or numbers(text) in turned_down:   # nothing new to say: stop
                return finish("looked, not found", step)
            turned_down.append(numbers(text))
            if size == "no size named":
                held = text
            messages.append({"role": "user", "content": KEEP_LOOKING[size]})
            print("  -> told to keep looking" if step < max_steps else "  -> no steps left to keep looking")
            continue
        for call in wanted:
            name, arguments = call["function"]["name"], call["function"]["arguments"]
            result = run_tool(tools, name, arguments)
            calls.append((name, arguments, result))
            messages.append({"role": "tool", "tool_name": name, "content": result})
            print(f"\nStep {step}: {name}({arguments})")
            print("  " + result.replace("\n", "\n  "))
    return finish("out of steps", max_steps)


def verdict(answer):
    """Our own check. The model saying it is done does not make it right."""
    if answer is None:
        return "no answer"
    if any(width in answer for width in (*WRONG_SIZES, SHOP)):
        return "check by hand: it mentions a width that is not Size B's" if RIGHT in answer \
            else "WRONG: another size, or the shop's unlabelled width"
    return "right" if RIGHT in answer else "WRONG or no value: Size B's width is not in the answer"


def with_retry(tool, retries, wait=WAIT_SECONDS):
    """A timeout often means "not right now", so our code tries again before the model hears of it.

    It costs no step: a step is one decision by the model. Only timeouts are retried. A refusal
    (403) or a missing page comes back as text and goes straight to the model.
    """
    def wrapped(url):
        for attempt in range(retries + 1):
            try:
                return tool(url)
            except TimeoutError:
                if attempt == retries:
                    raise
                print(f"\n  (our code: {url} timed out, trying again in {wait} s)")
                time.sleep(wait)
    return wrapped


def crash_once(tool):
    """--break crash: the first call fails like a real timeout, later calls work."""
    state = {"failed": False}

    def wrapped(url):
        if not state["failed"]:
            state["failed"] = True
            raise TimeoutError("the page took too long")
        return tool(url)
    return wrapped


def dead_page(tool, dead="brand.example/aeron/specs"):
    """--break dead: the spec page times out every time, other pages work."""
    def wrapped(url):
        if dead in url:
            raise TimeoutError("the page took too long")
        return tool(url)
    return wrapped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=MAX_STEPS)
    parser.add_argument("--retries", type=int, default=RETRIES)
    parser.add_argument("--break", dest="break_it", choices=["crash", "dead", "ghost", "rules"])
    args = parser.parse_args()

    tools, menu = dict(TOOLS), list(MENU)
    if args.break_it == "crash":
        tools["read_page"] = crash_once(read_page)
    if args.break_it == "dead":
        tools["read_page"] = dead_page(read_page)
    if args.break_it == "ghost":
        menu.append(GHOST)      # on the menu, but no code behind it
    tools["read_page"] = with_retry(tools["read_page"], args.retries)

    print("TASK:", TASK)
    rules = OLD_RULES if args.break_it == "rules" else RULES
    answer, ended, steps, calls = run_agent(TASK, ask_ollama, tools, menu, args.steps, rules)
    print(f"\nEnded: {ended}. Verdict: {verdict(answer)}. Steps: {steps}. Tool calls: {len(calls)}.")


if __name__ == "__main__":
    main()
