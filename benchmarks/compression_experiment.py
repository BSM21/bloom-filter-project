"""Check how big a Bloom filter is compared to storing items directly.

The compression rate is Bloom filter size / estimated raw storage size.
A value below 1 means the Bloom filter uses less space.

Note: the compression rate only depends on the false positive rate,
not on the number of items. This is because filter size grows linearly
with n, and raw storage also grows linearly with n. The ratio cancels out.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from bloom_filter import create_bloom_filter, memory_bits


RESULTS_FOLDER = ROOT / "benchmarks" / "results"
PLOTS_FOLDER = ROOT / "plots"


def main():
    RESULTS_FOLDER.mkdir(parents=True, exist_ok=True)
    PLOTS_FOLDER.mkdir(parents=True, exist_ok=True)

    expected_values = [1000, 5000, 10000, 50000, 100000]
    false_positive_rates = [0.1, 0.05, 0.01, 0.001]

    # Assume an average word length of 10 characters = 10 bytes = 80 bits
    average_word_length_chars = 10
    bits_per_char = 8
    bits_per_word = average_word_length_chars * bits_per_char

    rows = []

    for expected_items in expected_values:
        raw_storage_bits = expected_items * bits_per_word

        for rate in false_positive_rates:
            bloom = create_bloom_filter(expected_items=expected_items, false_positive_rate=rate)

            bloom_bits = memory_bits(bloom)
            compression_rate = bloom_bits / raw_storage_bits

            row = {
                "expected_items": expected_items,
                "false_positive_rate": rate,
                "bloom_size_bits": bloom_bits,
                "raw_storage_bits": raw_storage_bits,
                "compression_rate": compression_rate,
                "number_of_hashes": bloom["number_of_hashes"],
            }
            rows.append(row)
            print(row)

    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_FOLDER / "compression_results.csv", index=False)

    plt.figure()

    for rate in false_positive_rates:
        subset = results[results["false_positive_rate"] == rate]
        label = "fpr=" + str(rate)
        plt.plot(subset["expected_items"], subset["compression_rate"], marker="o", label=label)

    plt.xlabel("Expected number of items")
    plt.ylabel("Bloom bits / raw storage bits")
    plt.title("Compression rate for different false positive rates")
    plt.legend()
    plt.grid(True)
    plt.savefig(PLOTS_FOLDER / "compression_rate.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    main()
