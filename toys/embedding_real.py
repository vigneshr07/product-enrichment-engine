"""Toy 2: the same search as Toy 1, but a real embedding model picks the numbers.

Toy 1 used 4 hand-picked numbers per title. Here the local model
nomic-embed-text turns each title into 768 numbers that nobody picked and
nobody can read. The search math is the same: cosine similarity, highest first.

nomic-embed-text wants a short label in front of each text:
"search_document: " for things stored in the library, "search_query: " for
what we search with. It was trained that way.

Needs Ollama running. Run:  uv run python toys/embedding_real.py
"""

import json
import urllib.request

import numpy as np

OLLAMA_URL = "http://localhost:11434/api/embed"
MODEL = "nomic-embed-text"

# The library: same 10 titles as Toy 1, now just plain text.
LIBRARY = [
    "Dell S2719DGF 27in gaming monitor 144Hz",
    "Dell S2419HGF 24in gaming monitor 144Hz",
    "Dell P2419H 24in office monitor",
    "LG 32UN880 32in 4K ergo monitor",
    "AOC 27B36H3 27in IPS monitor",
    "Acer Nitro XZ272 27in curved gaming",
    "HP P19b G4 19in business monitor",
    "Samsung Odyssey G9 49in gaming",
    "Philips 241B7QPJEB 24in USB-C docking",
    "iiyama G2445HSU 24in gaming 165Hz",
]

QUERIES = [
    "Dell 27 inch gaming monitor",
    "small office screen",
    "kitchen blender",
    "Dell S2719DGF",   # exact model number: does the right one win clearly?
]


def embed(texts):
    """Send texts to Ollama, get back one row of 768 numbers per text."""
    body = json.dumps({"model": MODEL, "input": texts}).encode()
    request = urllib.request.Request(OLLAMA_URL, data=body,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return np.array(json.load(response)["embeddings"])


def unit(vectors):
    """Scale every row to length 1, so a plain dot product equals cosine."""
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


if __name__ == "__main__":
    library = unit(embed(["search_document: " + t for t in LIBRARY]))
    print(f"Library: {library.shape[0]} titles x {library.shape[1]} numbers each")
    print("First 5 numbers of the first title:", np.round(library[0][:5], 3))

    for query in QUERIES:
        q = unit(embed(["search_query: " + query]))[0]
        scores = library @ q          # one cosine score per title, all at once
        best = np.argsort(-scores)[:3]
        print(f"\nQuery: {query}")
        for i in best:
            print(f"  {scores[i]:.3f}  {LIBRARY[i]}")
