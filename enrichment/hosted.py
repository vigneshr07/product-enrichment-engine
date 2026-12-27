"""A hosted (paid) model, with the money guarded in code (Phase 7, D142, D152).

Three guards, none of which trusts the model or the caller:
  1. Before every call: count the request's tokens (free), work out the worst case this call can
     cost (every allowed output token used), add what is already spent, and refuse if the total
     would pass LIMIT.
  2. After every call: the real cost is read from the provider's own usage numbers, written to
     the ledger and printed.
  3. A dry mode that does steps 1 and nothing else: no model is called, nothing is spent.

The ledger is one line per call in data/validation/hosted_spend.jsonl (local only).
The key is read from the environment or the private settings file and is never printed or logged.
No fallback to another model: a request the model declines, or an answer that does not fit the
asked shape, comes back as "no answer" and the caller treats it as "cannot tell".
"""

import json
import os
import time
from pathlib import Path

LIMIT = 18.0   # dollars. VR's budget is 20 (D142); the code stops before it
LEDGER = Path("data/validation/hosted_spend.jsonl")
MAX_TOKENS = 16000   # the most one answer may use, thinking included; also the worst-case output

OPUS, SONNET, HAIKU = "claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5"
# dollars per million tokens (input, output). Source: Anthropic's price table, read 2026-12-27.
PRICES = {OPUS: (4.00, 20.00), SONNET: (2.00, 10.00), HAIKU: (0.10, 0.50)}
HAIKU_LONG = (0.50, 2.50)      # the small model costs more once the prompt passes 100,000 tokens
HAIKU_LONG_FROM = 100_000
CACHE_WRITE, CACHE_READ = 1.25, 0.10   # share of the input price for tokens written to / read from the cache


class HostedError(Exception):
    """The call failed (network, key, rate limit, bad request). Nothing was judged."""


class SpendStop(HostedError):
    """This call could take the total past the limit, so it was not made."""


def rates(model, prompt_tokens):
    if model not in PRICES:
        raise HostedError(f"no price known for {model}: add it to PRICES before calling it")
    if model == HAIKU and prompt_tokens > HAIKU_LONG_FROM:
        return HAIKU_LONG
    return PRICES[model]


def cost(model, input_tokens, output_tokens, cache_write=0, cache_read=0):
    """Dollars for one call, from token counts."""
    prompt = input_tokens + cache_write + cache_read
    price_in, price_out = rates(model, prompt)
    return (input_tokens * price_in + cache_write * price_in * CACHE_WRITE +
            cache_read * price_in * CACHE_READ + output_tokens * price_out) / 1_000_000


def worst_case(model, prompt_tokens, max_tokens=MAX_TOKENS):
    """The most this call can cost: the whole prompt at full price, every output token used."""
    return cost(model, prompt_tokens, max_tokens)


class Ledger:
    """What has been spent so far, kept in a file so it survives between runs."""

    def __init__(self, path=LEDGER, limit=LIMIT):
        self.path, self.limit = Path(path), limit

    def lines(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def spent(self):
        return sum(line["cost"] for line in self.lines())

    def allow(self, worst):
        """Raise SpendStop if this call's worst case could take the total past the limit."""
        spent = self.spent()
        if spent + worst > self.limit:
            raise SpendStop(f"not called: spent ${spent:.4f}, this call could cost up to ${worst:.4f}, "
                            f"limit ${self.limit:.2f}")
        return spent

    def record(self, line):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")


def api_key():
    """The key, from the environment or the private settings file. Never printed."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return os.environ["ANTHROPIC_API_KEY"]
    env = Path(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise HostedError("ANTHROPIC_API_KEY is not set (environment or the private settings file)")


def make_client():
    import anthropic
    return anthropic.Anthropic(api_key=api_key())


class Hosted:
    """client: an anthropic.Anthropic (or a fake with the same two calls, for tests)."""

    def __init__(self, client, ledger=None, say=print):
        self.client, self.ledger, self.say = client, ledger or Ledger(), say

    def count(self, model, system, user):
        """Prompt tokens of this request, counted by the provider. Free: no model runs."""
        import anthropic
        try:
            return self.client.messages.count_tokens(
                model=model, system=system, messages=[{"role": "user", "content": user}]).input_tokens
        except anthropic.APIError as error:
            raise HostedError(f"token count failed: {type(error).__name__}: {error}") from error

    def estimate(self, model, system, user, max_tokens=MAX_TOKENS):
        """Dry mode: what this call would send and the most it could cost. Nothing is spent."""
        tokens = self.count(model, system, user)
        return {"model": model, "prompt_tokens": tokens, "max_tokens": max_tokens,
                "worst_case": worst_case(model, tokens, max_tokens),
                "likely": cost(model, tokens, max_tokens // 4),   # a guess: a quarter of the allowed output
                "spent_so_far": self.ledger.spent(), "limit": self.ledger.limit}

    def ask(self, model, system, user, schema, purpose="", max_tokens=MAX_TOKENS, effort="medium"):
        """One paid call. Returns {"answer": dict or None, "stop_reason", "cost", ...}.

        answer is None when the model declined, ran out of room or did not fit the shape:
        the caller treats that as "cannot tell". Raises SpendStop before calling if the limit
        could be passed, HostedError if the call itself failed.
        """
        import anthropic
        tokens = self.count(model, system, user)
        worst = worst_case(model, tokens, max_tokens)
        spent = self.ledger.allow(worst)
        started = time.monotonic()
        try:
            response = self.client.messages.create(
                model=model, max_tokens=max_tokens, system=system,
                messages=[{"role": "user", "content": user}],
                output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}})
        except anthropic.AuthenticationError as error:
            raise HostedError("the key was refused") from error
        except anthropic.PermissionDeniedError as error:
            raise HostedError(f"not allowed: {error.message}") from error
        except anthropic.NotFoundError as error:
            raise HostedError(f"model or address not found: {model}") from error
        except anthropic.RateLimitError as error:
            raise HostedError("still rate limited after the library's own retries") from error
        except anthropic.BadRequestError as error:
            raise HostedError(f"bad request: {error.message}") from error
        except anthropic.APIStatusError as error:
            raise HostedError(f"provider error {error.status_code}: {error.message}") from error
        except anthropic.APIConnectionError as error:
            raise HostedError("network error, nothing was sent or the reply was lost") from error

        usage = response.usage
        spent_now = cost(model, usage.input_tokens, usage.output_tokens,
                         getattr(usage, "cache_creation_input_tokens", 0) or 0,
                         getattr(usage, "cache_read_input_tokens", 0) or 0)
        answer, problem = None, ""
        if response.stop_reason == "end_turn":
            text = next((b.text for b in reversed(response.content) if b.type == "text"), "")
            try:
                answer = json.loads(text)
            except json.JSONDecodeError:
                problem = "the answer is not valid JSON"
        else:
            problem = f"no usable answer: {response.stop_reason}"
        line = {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "model": model, "purpose": purpose,
                "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
                "cost": round(spent_now, 6), "stop_reason": response.stop_reason,
                "request_id": getattr(response, "_request_id", "") or "",
                "seconds": round(time.monotonic() - started, 1)}
        self.ledger.record(line)
        self.say(f"  {model}: ${spent_now:.4f} this call ({usage.input_tokens} tokens in, {usage.output_tokens} out, "
                 f"{line['seconds']} s); spent so far ${spent + spent_now:.4f} of ${self.ledger.limit:.2f}")
        return {"answer": answer, "problem": problem, "stop_reason": response.stop_reason,
                "cost": spent_now, "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
                "seconds": line["seconds"], "model": model}
