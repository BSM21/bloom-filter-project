"""Compare Bloom filter performance across three data types.

Data types tested:
- English words
- DNA sequences (A, C, G, T characters)
- Random alphanumeric strings

This checks whether the data type affects insert time, search time,
or false positive rate.
"""

import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from bloom_filter import create_bloom_filter, add_item, check_item


DATA_FOLDER = ROOT / "data"
RESULTS_FOLDER = ROOT / "benchmarks" / "results"
PLOTS_FOLDER = ROOT / "plots"


def load_items(filename, count):
    path = DATA_FOLDER / filename
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            word = line.strip()
            if word:
                items.append(word)
            if len(items) == count:
                break
    return items


def time_insert(bloom, items):
    start = time.perf_counter()
    for item in items:
        add_item(bloom, item)
    end = time.perf_counter()
    return end - start


def time_search(bloom, items):
    start = time.perf_counter()
    for item in items:
        check_item(bloom, item)
    end = time.perf_counter()
    return end - start


def measure_false_positive_rate(bloom, missing_items):
    false_positives = 0
    for item in missing_items:
        if check_item(bloom, item):
            false_positives = false_positives + 1
    return false_positives / len(missing_items)


def run_for_data_type(label, filename, count):
    items = load_items(filename, count)

    # Use the second half as "missing" items (not inserted)
    half = count // 2
    inserted_items = items[:half]
    missing_items = items[half:]

    bloom = create_bloom_filter(expected_items=half, false_positive_rate=0.01)

    insert_time = time_insert(bloom, inserted_items)
    search_present_time = time_search(bloom, inserted_items)
    search_missing_time = time_search(bloom, missing_items)
    false_positive_rate = measure_false_positive_rate(bloom, missing_items)

    result = {
        "data_type": label,
        "items_inserted": half,
        "insert_time_seconds": insert_time,
        "search_present_seconds": search_present_time,
        "search_missing_seconds": search_missing_time,
        "false_positive_rate": false_positive_rate,
        "size_bits": bloom["size"],
        "number_of_hashes": bloom["number_of_hashes"],
    }

    print(result)
    return result


def main():
    RESULTS_FOLDER.mkdir(parents=True, exist_ok=True)
    PLOTS_FOLDER.mkdir(parents=True, exist_ok=True)

    count = 10000

    rows = []
    rows.append(run_for_data_type("Words", "words_sample.txt", count))
    rows.append(run_for_data_type("DNA sequences", "dna_sample.txt", count))
    rows.append(run_for_data_type("Random strings", "random_strings_sample.txt", count))

    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_FOLDER / "data_type_comparison_results.csv", index=False)

    labels = results["data_type"].tolist()

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))

    axes[0].bar(labels, results["insert_time_seconds"])
    axes[0].set_title("Insert time")
    axes[0].set_ylabel("Seconds")
    axes[0].set_xlabel("Data type")

    axes[1].bar(labels, results["search_present_seconds"])
    axes[1].set_title("Search time (inserted items)")
    axes[1].set_ylabel("Seconds")
    axes[1].set_xlabel("Data type")

    axes[2].bar(labels, results["false_positive_rate"])
    axes[2].set_title("False positive rate")
    axes[2].set_ylabel("Rate")
    axes[2].set_xlabel("Data type")

    plt.suptitle("Bloom filter performance across data types (5000 items each)")
    plt.tight_layout()
    plt.savefig(PLOTS_FOLDER / "data_type_comparison.png", bbox_inches="tight")
    plt.close()

    print("Data type comparison done.")


if __name__ == "__main__":
    main()
