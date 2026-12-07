"""Phase 2 fuzzy tier: embedding search over the library (done criterion 3).

For a product the strict tier could not match, embed its title and compare it with
the head of every usable library page (cosine similarity, numpy, no vector database).
The best page, if its score is at least THRESHOLD, is a "possible match": it goes to
review and never fills fields (decisions 2026-12-06).

Embeddings: nomic-embed-text via Ollama, with the labels the model expects
("search_query: " for the title, "search_document: " for the page head).
"""

import argparse
import csv
import json
import re
import urllib.request
from pathlib import Path

import numpy as np

OLLAMA_EMBED = "http://localhost:11434/api/embed"
MODEL = "nomic-embed-text"
HEAD_CHARS = 300      # a PDF "head" is its whole first page; the start carries the name
THRESHOLD = 0.70      # set on dev (decisions 2026-12-07)


def embed(texts, batch=16):
    out = []
    for i in range(0, len(texts), batch):
        payload = json.dumps({"model": MODEL, "input": texts[i:i + batch]}).encode()
        request = urllib.request.Request(OLLAMA_EMBED, data=payload,
                                         headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=120) as response:
            out.extend(json.load(response)["embeddings"])
    vectors = np.array(out, dtype=float)
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


class FuzzyIndex:
    """Page-head vectors for the library index [(page_id, head, text)]."""

    def __init__(self, index, embed_fn=embed):
        self.page_ids = [page_id for page_id, _, _ in index]
        self.embed = embed_fn
        heads = [" ".join(head.split())[:HEAD_CHARS] for _, head, _ in index]
        self.vectors = embed_fn(["search_document: " + h for h in heads])

    def best(self, title, exclude=()):
        """(page_id, score) of the closest page head to this product title."""
        query = self.embed(["search_query: " + " ".join((title or "").split())])[0]
        scores = self.vectors @ query
        for i, page_id in enumerate(self.page_ids):
            if page_id in exclude:
                scores[i] = -1.0   # break-it: this page is treated as removed
        i = int(np.argmax(scores))
        return self.page_ids[i], float(scores[i])


def suggestion(fuzzy, title, threshold=THRESHOLD, exclude=()):
    """'possible match: <page_id> (0.83)' or '' when nothing reaches the threshold."""
    page_id, score = fuzzy.best(title, exclude)
    return f"possible match: {page_id} ({score:.2f})" if score >= threshold else ""


def precision(run_csv):
    """Suggestion precision for a page-tier run: a suggestion is right if it names the product's own page."""
    rows = list(csv.DictReader(open(run_csv)))
    made = [(r["product_id"], m.group(1)) for r in rows
            if (m := re.search(r"possible match: (\S+)", r["review_reason"]))]
    right = sum(pid == page for pid, page in made)
    return len(made), right


def main():
    parser = argparse.ArgumentParser(description="Fuzzy suggestion precision of a page-tier run.")
    parser.add_argument("run_id")
    args = parser.parse_args()
    made, right = precision(Path("data/runs") / f"{args.run_id}.csv")
    share = f"{right / made:.0%}" if made else "-"
    print(f"{args.run_id}: {made} possible matches suggested, {right} right ({share} precision)")


if __name__ == "__main__":
    main()
