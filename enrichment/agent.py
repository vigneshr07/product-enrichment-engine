"""The agent (Phase 6, done criterion 2): a model decides each product's next step.

The fixed pipeline (validation/round_b.py) opens pages in our order. Here the model picks:
open one of the search results, search again in its own words, or stop. Everything else is
the same code for both versions (D102): search, page checks, reading, combining.

One step = one decision by the model. The loop:
  1. The model sees the product, what is blank, and the results of our standard first search.
  2. It asks for a tool. Our code runs it and answers in a few lines: what the page gave,
     what is blank, what disagrees, what is left. Never the page's text: a page can be
     10,000 tokens, and reading is the reader's job.
  3. It answers without a tool: it wants to stop. If something is still missing and there is
     something left to try, our code nudges it once (D106, D115), then accepts.
  4. Limits, whatever the model wants: 5 pages, 3 searches, 12 steps; and with something still
     missing after 3 pages, it must have searched once itself before it opens a 4th (D118).

The model never writes a value. Values come from the reader, with quotes, and are combined
by combine.py, so a wrong decision can cost a page but can't invent a fact.
Import this module only after the category is set, like steps.py.
"""

from urllib.parse import urlparse

from enrichment import combine, fingerprint, fixes, steps
from enrichment.normalize import FIELDS

MAX_STEPS = 12       # VR: safe to change. 5 pages + 2 searches + a nudge, and some room
MAX_SEARCHES = 3     # VR (D115): our first search counts as one
LISTED = 10          # results shown per search
SEARCH_AFTER = 3     # VR (D118): still something missing after this many pages: search before the next one
MARK = " (has our exact model number)"   # D117: a fact in the list, not an order; passing one over is logged
TITLE_CHARS = 90     # of a result's title shown
MORE_TITLE_CHARS, SAYS_CHARS = 160, 200   # 6b, agent_sees_more: the whole title, and the start of what the page says

RULES = ("You complete the facts of one product from web pages. You have two tools: open_page and search. "
         "Start by calling open_page on the result most likely to be this exact product with full specifications; "
         "the brand's own site is best. After each page you are told what is filled and what is still blank. "
         "While something is blank, open another result. When no good result is left unopened, call search "
         "with different words. "
         "When nothing is blank, or you are sure nothing more can be found, reply DONE.")
# 6b, agent_sees_more: until now it chose from 90 characters of title and a site name, and was never
# told which pages our code turns away (assumption #58)
SEES_MORE = (" After each result's site, the words after the dash are what that page says. "
             "Pages that are a review, a comparison, a forum post, a list of several products, or about another "
             "model or size are turned away by our checks and give nothing: open a result whose title and words "
             "name exactly this product.")


def rules():
    return RULES + (SEES_MORE if fixes.on("agent_sees_more") else "")
NUDGE = ("Not finished: {missing}. You have {left}. Call open_page on a result you have not opened, or call search "
         "with different words. If you are sure nothing more can be found, reply DONE.")


# D116 (VR): three ways to word a new search. The model picks one and writes the words; the pick
# is logged, so a run shows which one fills blanks.
ANGLES = {
    "blank_fact": "brand, model and the fact that is still blank, with its unit",
    "source": "brand, model and a place that has full specifications: the brand's site, a datasheet, a manual",
    "short_name": "only brand and model or product line, without color, size, pack or feature words",
}


def _tool(name, what, **arguments):
    return {"type": "function", "function": {
        "name": name, "description": what,
        "parameters": {"type": "object", "required": list(arguments), "properties": arguments}}}


MENU = [
    _tool("open_page", "Open one search result. Its facts are read and saved for you.",
          number={"type": "integer", "description": "the number of the result in the list"}),
    _tool("search", "Search the web again with other words. Adds results to the list. Costs money: use it only after "
          "you have opened the good results already in the list.",
          angle={"type": "string", "enum": list(ANGLES),
                 "description": "how to word it. " + "; ".join(f"{k}: {v}" for k, v in ANGLES.items())},
          query={"type": "string", "description": "the words to search for, worded that way"}),
]


def _plain(field):
    return field.replace("_", " ")   # the model puts these words in its searches


class Product:
    """What is known about one product so far, and the two tools that add to it.

    find(query) -> search results, may raise steps.NoCredits
    look(candidate) -> steps.check_page's record
    read(page) -> steps.read_values' row
    refuses(url) -> True when we know the site won't give us this page: never listed (D121)
    """

    def __init__(self, row, text_out, find, look, read, refuses=lambda url: False, look_copy=None):
        self.row, self.text_out, self.find, self.look, self.read = row, text_out, find, look, read
        self.refuses, self.hidden = refuses, []
        # 6b, test only: look_copy(candidate, why) -> steps.check_copy's record or None. A copy is
        # read when our own look at a result gave no page; it costs none of the 5 pages, and at
        # most steps.COPY_PAGES are read per product, as in the fixed pipeline
        self.look_copy, self.copies_read = look_copy, 0
        self.results, self.opened, self.pages = [], {}, []   # opened: number -> what happened
        self.pages_used, self.searches_used = 0, 0
        self.failures = 0    # walls and failed downloads so far (6b: the first few cost no page)
        self.asked = set()   # the words of every search so far
        self.passed_over = []   # opened an unmarked result while marked ones were unopened (D117)
        self.out, self.unsettled = text_out, []

    # --- what the model is told ---
    def missing(self):
        blank = [f for f in FIELDS if not self.out.get(f"{f}_value")]
        parts = [f"blank: {', '.join(map(_plain, blank))}"] if blank else []
        return parts + ([f"in doubt: {', '.join(map(self.doubt, self.unsettled))}"] if self.unsettled else [])

    def doubt(self, field):
        """"width (title says 77.0, page says 146.5)" or "width (pages say 60.0 and 30.0)"."""
        value, conflict = self.out[f"{field}_value"], self.out[f"{field}_conflict"]
        title = self.text_out.get(f"{field}_value")
        if "other pages: " in conflict:
            return f"{_plain(field)} (one page says {value}, others {conflict.split('other pages: ', 1)[1]})"
        if combine.UNSURE_NOTE in self.out[f"{field}_reason"] and steps.FAR_NOTE not in self.out[f"{field}_reason"]:
            return f"{_plain(field)} (only on a page that may be another product)"   # D120
        return f"{_plain(field)} (the title says {title}, the page {value}: maybe another product)"

    def left(self):
        return (f"{combine.MAX_PAGES - self.pages_used} pages and {MAX_SEARCHES - self.searches_used} searches left"
                + (", but call search before opening another page" if self.must_search() else ""))

    def must_search(self):
        """D118: keep pages for what a new search finds. One search of its own, at any point, is enough."""
        return bool(self.pages_used >= SEARCH_AFTER and self.searches_used == 1 and self.missing())

    def state(self):
        filled = [f"{_plain(f)} = {self.out[f'{f}_value']}" for f in FIELDS if self.out.get(f"{f}_value")]
        return (f"Filled: {'; '.join(filled) or 'nothing'}.\n"
                f"Still {'; still '.join(self.missing()) or 'missing: nothing. Reply DONE'}.\n{self.left()}.")

    def can_go_on(self):
        return self.pages_used < combine.MAX_PAGES and \
            (len(self.opened) < len(self.results) or self.searches_used < MAX_SEARCHES)

    # --- the tools ---
    def add_results(self, results):
        """New results worth opening join the list, best source first; numbers never change."""
        self.searches_used += 1
        more = fixes.on("agent_sees_more")
        titles = {r.get("url"): " ".join((r.get("title") or "").split())[:MORE_TITLE_CHARS if more else TITLE_CHARS]
                  for r in results}
        says = {r.get("url"): " ".join((r.get("content") or "").split())[:SAYS_CHARS] for r in results} if more else {}
        known = {c["url"] for c in self.results}
        new = [c for c in steps.rank_results(self.row, results) if c["url"] not in known]
        # a site that refuses us is not listed, unless a third party's copy of the page can be read (6b, test only)
        closed = [c for c in new if self.refuses(c["url"]) and not c.get("held")]
        self.hidden += [c["url"] for c in closed]
        new = [c for c in new if c not in closed][:LISTED]
        new = [{**c, "marked": fingerprint.result_has_id(self.row, titles.get(c["url"], ""), c["url"])} for c in new]
        lines = [f"{len(self.results) + i}. [{c['kind']}] {titles.get(c['url'], '')} ({urlparse(c['url']).hostname})"
                 + (MARK if c["marked"] else "") + (f" - {says[c['url']]}" if says.get(c["url"]) else "")
                 for i, c in enumerate(new, 1)]
        self.results += new
        return "\n".join(lines) or "No new result names this product."

    def search(self, query):
        if self.searches_used >= MAX_SEARCHES:
            return f"No searches left. {self.left()}."
        words = " ".join(str(query).lower().split())
        if not words:
            return "ERROR: give words to search for."
        if words in self.asked:
            return f"You already searched for exactly that. Use other words. {self.left()}."
        self.asked.add(words)
        try:
            return f"{self.add_results(self.find(str(query)))}\n{self.left()}."
        except steps.NoCredits as error:
            self.searches_used = MAX_SEARCHES
            return f"No more searches are possible ({error}). {self.left()}."

    def open_page(self, number):
        try:
            number = int(number)
            candidate = self.results[number - 1] if number > 0 else None
        except (TypeError, ValueError, IndexError):
            candidate = None
        if candidate is None:
            return f"ERROR: there is no result {number}. The list has {len(self.results)}."
        if number in self.opened:
            return f"You already opened result {number}: {self.opened[number]}. Choose another one."
        if self.pages_used >= combine.MAX_PAGES:
            return "No pages left."
        if self.must_search():
            return f"Not opened. Still {'; still '.join(self.missing())}. {self.left()}."
        marked = [n for n, c in enumerate(self.results, 1) if c["marked"] and n not in self.opened]
        if marked and not candidate["marked"]:
            self.passed_over.append({"opened": number, "marked": marked})
        asked = {k: v for k, v in candidate.items() if k != "marked"}
        page = self.look(asked)
        skipped = page["result"].startswith("skipped")
        # as in the pipeline: a site we already know refuses us costs no page; with the 6b switch
        # on, neither does a wall or a failed download (steps.costs_a_page)
        free = not steps.costs_a_page(page["result"], self.failures)
        self.failures += steps.failed(page["result"])
        self.pages_used += not free
        if self.look_copy and steps.could_not_get(page["result"]) and self.copies_read < steps.COPY_PAGES:
            copy = self.look_copy(asked, page["result"])
            if copy and copy["result"] == "pass":
                self.copies_read += 1
                before = {f for f in FIELDS if self.out.get(f"{f}_value")}
                self.pages.append((copy, self.read(copy)))
                self.out, self.unsettled = combine.combine_pages(self.text_out, self.pages)
                new = [f for f in FIELDS if self.out.get(f"{f}_value") and f not in before]
                self.opened[number] = (f"the site refuses us; read from a copy, new facts: "
                                       f"{', '.join(map(_plain, new)) or 'none'}; it cost no page")
                return f"Result {number}: {self.opened[number]}.\n{self.state()}"
        if page["result"] != "pass":
            refused = skipped or (fixes.on("walls") and page["result"].startswith("blocked"))
            self.opened[number] = "this site refuses us" if refused else f"not usable, {page['result']}"
            if free and not skipped:
                self.opened[number] += ", it cost no page"
            closed = [n for n, c in enumerate(self.results, 1)
                      if n not in self.opened and self.refuses(c["url"]) and not c.get("held")]
            self.opened.update({n: "this site refuses us" for n in closed})   # the site just refused: its other pages too
            also = f" Closed too, same site: {', '.join(map(str, closed))}." if closed else ""
            return f"Result {number}: {self.opened[number]}.{also}\n{self.state()}"
        before = {f for f in FIELDS if self.out.get(f"{f}_value")}
        self.pages.append((page, self.read(page)))
        self.out, self.unsettled = combine.combine_pages(self.text_out, self.pages)
        new = [f for f in FIELDS if self.out.get(f"{f}_value") and f not in before]
        self.opened[number] = f"read, new facts: {', '.join(map(_plain, new)) or 'none'}"
        return f"Result {number}: {self.opened[number]}.\n{self.state()}"


def _run_tool(product, call):
    """Whatever goes wrong comes back as text, so the model can react and the run survives."""
    name, arguments = call["function"]["name"], call["function"].get("arguments") or {}
    tool = {"open_page": product.open_page, "search": product.search}.get(name)
    if tool is None:
        return f"ERROR: there is no tool called {name}. Tools: open_page, search."
    wanted = "number" if name == "open_page" else "query"   # a missing angle is only logged
    if wanted not in arguments:
        return f"ERROR: {name} needs {wanted}."
    return tool(arguments[wanted])


def run_product(row, text_out, first_results, find, look, read, ask, max_steps=MAX_STEPS,
                refuses=lambda url: False, look_copy=None):
    """(the product, how it ended, the steps taken). ask(messages, menu) -> the model's message.

    How it ended: "done" (the model stopped), "page limit", "out of steps",
    "gave up without trying" (never used a tool). Each needs a different fix, so they are kept apart.
    """
    product = Product(row, text_out, find, look, read, refuses, look_copy)
    listed = product.add_results(first_results)
    messages = [{"role": "system", "content": rules()},
                {"role": "user", "content": f"Product: {row['name']}\nBrand: {row['brand']}\n"
                                            f"Search results:\n{listed}\n\n{product.state()}"}]
    taken, nudged = [], False
    for step in range(1, max_steps + 1):
        reply = ask(messages, MENU)
        messages.append(reply)
        wanted = reply.get("tool_calls") or []
        if not wanted:
            taken.append({"step": step, "said": reply.get("content", "")})
            if product.missing() and product.can_go_on() and not nudged:
                nudged = True
                messages.append({"role": "user", "content": NUDGE.format(missing="; ".join(product.missing()),
                                                                         left=product.left())})
                taken[-1]["nudged"] = True
                continue
            tried = any("tool" in t for t in taken)
            return product, "done" if tried or not product.missing() else "gave up without trying", taken
        for call in wanted:
            result = _run_tool(product, call)
            messages.append({"role": "tool", "tool_name": call["function"]["name"], "content": result})
            taken.append({"step": step, "tool": call["function"]["name"],
                          "arguments": call["function"].get("arguments"), "result": result})
        if product.pages_used >= combine.MAX_PAGES:
            return product, "page limit", taken
    return product, "out of steps", taken
