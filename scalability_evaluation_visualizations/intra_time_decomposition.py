"""
Compute the absolute times and relative shares of the intra-variant
summarization phase (generation vs. matching) from the evaluation CSVs.
"""

import csv


def load_generation_time(path="performance_results/P2P_Intra_Statistics_memo.csv"):
    with open(path) as f:
        rows = list(csv.DictReader(f))

    valid = [r for r in rows if int(r["Number of Summarizations"]) > 0]
    skipped = len(rows) - len(valid)
    total_time = sum(float(r["Total Time"]) for r in valid)

    return total_time, len(valid), skipped


def load_matching_time(path="performance_results/P2P_HittingSet_memo.csv"):
    with open(path) as f:
        lines = f.readlines()

    # The CSV stores each character on its own line after the header
    raw = "".join(lines[1:]).replace("\n", "")
    return float(raw)


if __name__ == "__main__":
    generation_time, n_valid, n_skipped = load_generation_time()
    matching_time = load_matching_time()
    total = generation_time + matching_time

    print("Intra-Variant Summarization Time Decomposition")
    print("=" * 55)
    print(
        f"  Generation (summarization):  {generation_time:8.3f} s  ({generation_time / total * 100:5.1f}%)"
    )
    print(
        f"  Matching (hitting set):      {matching_time:8.3f} s  ({matching_time / total * 100:5.1f}%)"
    )
    print("-" * 55)
    print(f"  Total:                       {total:8.3f} s  (100.0%)")
    print()
    print(
        f"  Variants processed: {n_valid} of {n_valid + n_skipped} ({n_skipped} skipped)"
    )
