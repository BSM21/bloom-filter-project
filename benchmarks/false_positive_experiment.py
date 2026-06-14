"""Check how the false positive rate changes as more items are inserted.

This uses one fixed filter and fills it step by step.
It also shows what happens when the number of inserted items
exceeds the number the filter was designed for.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from bloom_filter import create_bloom_filter, add_item, check_item, estimate_false_positive_rate


RESULTS_FOLDER = ROOT / "benchmarks" / "results"
PLOTS_FOLDER = ROOT / "plots"


def make_items(prefix, number):
    items = []
    for i in range(number):
        items.append(prefix + "_" + str(i))
    return items


def measure_false_positive_rate(bloom, missing_items):
    false_positives = 0
    for item in missing_items:
        if check_item(bloom, item):
            false_positives = false_positives + 1
    return false_positives / len(missing_items)


def main():
    RESULTS_FOLDER.mkdir(parents=True, exist_ok=True)
    PLOTS_FOLDER.mkdir(parents=True, exist_ok=True)

    expected_items = 5000
    wanted_rate = 0.01

    # Insert sizes go from well below capacity to 3x capacity
    insert_sizes = [500, 1000, 2000, 3000, 4000, 5000, 6000, 7500, 10000, 12500, 15000]

    # Use one fixed set of missing items for all checks
    missing_items = make_items("missing", 5000)

    bloom = create_bloom_filter(expected_items=expected_items, false_positive_rate=wanted_rate)
    already_inserted = 0
    rows = []

    for target in insert_sizes:
        # Insert only the new items since last checkpoint
        new_items = make_items("inserted", target)
        new_items = new_items[already_inserted:]

        for item in new_items:
            add_item(bloom, item)

        already_inserted = target

        measured_rate = measure_false_positive_rate(bloom, missing_items)
        estimated_rate = estimate_false_positive_rate(bloom)

        row = {
            "expected_items": expected_items,
            "inserted_items": target,
            "wanted_false_positive_rate": wanted_rate,
            "measured_false_positive_rate": measured_rate,
            "formula_estimate": estimated_rate,
            "size_bits": bloom["size"],
            "number_of_hashes": bloom["number_of_hashes"],
        }
        rows.append(row)
        print(row)

    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_FOLDER / "false_positive_results.csv", index=False)

    plt.figure()
    plt.plot(results["inserted_items"], results["measured_false_positive_rate"], marker="o", label="Measured")
    plt.plot(results["inserted_items"], results["formula_estimate"], marker="o", label="Formula estimate")
    plt.axvline(expected_items, linestyle="--", label="Design capacity (" + str(expected_items) + " items)")
    plt.xlabel("Number of inserted items")
    plt.ylabel("False positive rate")
    plt.title("False positive rate as filter fills up")
    plt.legend()
    plt.grid(True)
    plt.savefig(PLOTS_FOLDER / "false_positive_over_capacity.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    main()
