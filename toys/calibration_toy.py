"""Calibration toy (Phase 3): is "high confidence" really right more often?

Run it:  uv run python toys/calibration_toy.py

Twenty made-up values. Each one has the level the pipeline gave it and whether
it turned out right when checked against the answer key. No model, no data files:
just counting, so the idea is visible.

Part 1  accuracy per level, with a 95% range (how far off it could be with so few values)
Part 2  calibration gap: if each level promised a number ("high = 95% right"),
        how far is the promise from what was measured? Averaged over all values,
        weighted by how many each level has, this is the Expected Calibration Error (ECE).

Things to try (change the lists below, run again, predict first):
  1. Make one more "high" value wrong. How much does high's accuracy drop? And its range?
  2. Copy the 20 values five times (100 values, same mix). Accuracy stays; what happens to the range?
  3. Change PROMISED["medium"] to 0.95. What happens to the gap and the ECE?
  4. Swap so low is right more often than medium. What does that say about the levels?
"""

# (level, right?)  True = matched the answer key
VALUES = [
    ("high", True), ("high", True), ("high", True), ("high", True), ("high", True),
    ("high", True), ("high", True), ("high", True), ("high", True), ("high", False),
    ("medium", True), ("medium", True), ("medium", True), ("medium", True), ("medium", False),
    ("medium", True),
    ("low", True), ("low", False), ("low", True), ("low", False),
]

# Part 2: what each level would promise if it were a probability
PROMISED = {"high": 0.95, "medium": 0.85, "low": 0.60}


def wilson(right, n, z=1.96):
    """95% range for an accuracy measured on n values (same formula as enrichment/score.py)."""
    p = right / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def main():
    print("Part 1: accuracy per level")
    print(f"{'level':<8}{'values':>7}{'right':>7}{'accuracy':>10}   95% range")
    measured = {}
    for level in ["high", "medium", "low"]:
        outcomes = [right for lvl, right in VALUES if lvl == level]
        n, right = len(outcomes), sum(outcomes)
        if n == 0:
            continue
        measured[level] = (n, right / n)
        low_end, high_end = wilson(right, n)
        print(f"{level:<8}{n:>7}{right:>7}{right / n:>9.0%}   {low_end:.0%} to {high_end:.0%}")

    print("\nPart 2: promise vs measured")
    print(f"{'level':<8}{'promised':>9}{'measured':>10}{'gap':>7}")
    total = sum(n for n, _ in measured.values())
    ece = 0.0
    for level, (n, accuracy) in measured.items():
        gap = abs(PROMISED[level] - accuracy)
        ece += gap * n / total
        print(f"{level:<8}{PROMISED[level]:>9.0%}{accuracy:>10.0%}{gap:>7.0%}")
    print(f"\nECE (average gap, weighted by values per level): {ece:.1%}")
    print("Well calibrated = small gaps. Also check the ORDER: high above medium above low.")


if __name__ == "__main__":
    main()
