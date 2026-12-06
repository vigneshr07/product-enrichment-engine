"""Toy 1: embedding search with hand-made vectors. Plain Python, no libraries.

A real embedding model gives each text hundreds of numbers, and nobody can say
what any one number means. Here each title gets just 3 numbers, picked by hand,
so you can see the math:

    number 1 = how "gaming" it sounds      (0 to 1)
    number 2 = how "office/business" it sounds (0 to 1)
    number 3 = how "big screen" it sounds  (0 to 1)
    number 4 = is the monitor DELL  (0 or 1)

Search = turn the query into 3 numbers the same way, then rank every title by
how closely its arrow points in the same direction (cosine similarity:
1.0 = same direction, 0 = unrelated).

Run:  uv run python toys/embedding_toy.py
"""

import math

# The "vector database": title -> hand-made vector (gaming, office, big)
LIBRARY = {
    "Dell S2719DGF 27in gaming monitor 144Hz":    [0.9, 0.1, 0.7, 1],
    "Dell S2419HGF 24in gaming monitor 144Hz":    [0.9, 0.1, 0.5, 1],
    "Dell P2419H 24in office monitor":            [0.1, 0.9, 0.5, 1],
    "LG 32UN880 32in 4K ergo monitor":            [0.2, 0.6, 0.9, 0],
    "AOC 27B36H3 27in IPS monitor":               [0.3, 0.5, 0.7, 0],
    "Acer Nitro XZ272 27in curved gaming":        [0.9, 0.1, 0.7, 0],
    "HP P19b G4 19in business monitor":           [0.0, 0.9, 0.1, 0],
    "Samsung Odyssey G9 49in gaming":             [1.0, 0.0, 1.0, 0],
    "Philips 241B7QPJEB 24in USB-C docking":      [0.1, 0.9, 0.5, 0],
    "iiyama G2445HSU 24in gaming 165Hz":          [0.8, 0.2, 0.5, 0],
}


def cosine(a, b):
    """How closely two arrows point the same way. 1.0 = identical direction."""
    dot = sum(x * y for x, y in zip(a, b))
    length_a = math.sqrt(sum(x * x for x in a))
    length_b = math.sqrt(sum(y * y for y in b))
    return dot / (length_a * length_b)


def search(query_vector, top=3):
    scored = [(cosine(query_vector, vec), title) for title, vec in LIBRARY.items()]
    scored.sort(reverse=True)
    return scored[:top]


QUERIES = {
    # what we're looking for            -> its hand-made vector
    "Dell 27 inch gaming monitor":         [0.9, 0.1, 0.7, 1],
    "small office screen":                 [0.0, 1.0, 0.2, 0],
    "kitchen blender (not a monitor!)":    [0.05, 0.05, 0.05, 0],
}

if __name__ == "__main__":
    for query, vec in QUERIES.items():
        print(f"\nQuery: {query}  {vec}")
        for score, title in search(vec):
            print(f"  {score:.3f}  {title}")
