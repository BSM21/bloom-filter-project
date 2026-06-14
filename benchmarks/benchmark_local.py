"""Benchmark insert and search time for an increasing number of items."""

import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from bloom_filter import create_bloom_filter, add_item, check_item


RESULTS_FOLDER = ROOT / "benchmarks" / "results"
PLOTS_FOLDER = ROOT / "plots"


def make_items(prefix, number):
    items = []
    for i in range(number):
        items.append(prefix + "_" + str(i))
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


def run_benchmark():
    RESULTS_FOLDER.mkdir(parents=True, exist_ok=True)
    PLOTS_FOLDER.mkdir(parents=True, exist_ok=True)

    sizes = [100, 500, 1000, 2000, 5000, 10000, 20000, 50000]
    rows = []

    for size in sizes:
        bloom = create_bloom_filter(expected_items=size, false_positive_rate=0.01)

        inserted_items = make_items("inserted", size)
        missing_items = make_items("missing", size)

        insert_time = time_insert(bloom, inserted_items)
        search_present_time = time_search(bloom, inserted_items)
        search_missing_time = time_search(bloom, missing_items)

        row = {
            "number_of_items": size,
            "insert_time_seconds": insert_time,
            "search_present_seconds": search_present_time,
            "search_missing_seconds": search_missing_time,
            "size_bits": bloom["size"],
            "number_of_hashes": bloom["number_of_hashes"],
        }
        rows.append(row)
        print(row)

    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_FOLDER / "local_benchmark_results.csv", index=False)

    make_plots(results)


def make_plots(results):
    plt.figure()
    plt.plot(results["number_of_items"], results["insert_time_seconds"], marker="o")
    plt.xlabel("Number of inserted items")
    plt.ylabel("Insert time in seconds")
    plt.title("Insertion time")
    plt.grid(True)
    plt.savefig(PLOTS_FOLDER / "insertion_time.png", bbox_inches="tight")
    plt.close()

    plt.figure()
    plt.plot(results["number_of_items"], results["search_present_seconds"], marker="o", label="Inserted items")
    plt.plot(results["number_of_items"], results["search_missing_seconds"], marker="o", label="Missing items")
    plt.xlabel("Number of searched items")
    plt.ylabel("Search time in seconds")
    plt.title("Search time")
    plt.legend()
    plt.grid(True)
    plt.savefig(PLOTS_FOLDER / "search_time.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    run_benchmark()
