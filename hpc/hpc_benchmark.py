"""
Self-contained Bloom filter benchmark for HPC.
"""

import hashlib
import math
import random
import string
import time


# ── Hash functions ────────────────────────────────────────────────────────────

def hash_item(item, seed, size):
    text = str(item) + "_" + str(seed)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return int(digest, 16) % size


def generate_hashes(item, number_of_hashes, size):
    positions = []
    for seed in range(number_of_hashes):
        positions.append(hash_item(item, seed, size))
    return positions


# ── Bloom filter functions ────────────────────────────────────────────────────

def calculate_size(expected_items, false_positive_rate):
    numerator = -expected_items * math.log(false_positive_rate)
    denominator = math.log(2) ** 2
    return math.ceil(numerator / denominator)


def calculate_number_of_hashes(size, expected_items):
    value = (size / expected_items) * math.log(2)
    return max(1, round(value))


def create_bloom_filter(expected_items, false_positive_rate):
    size = calculate_size(expected_items, false_positive_rate)
    number_of_hashes = calculate_number_of_hashes(size, expected_items)
    return {
        "expected_items": expected_items,
        "false_positive_rate": false_positive_rate,
        "size": size,
        "number_of_hashes": number_of_hashes,
        "bit_array": [0] * size,
        "items_added": 0,
    }


def add_item(bloom, item):
    positions = generate_hashes(item, bloom["number_of_hashes"], bloom["size"])
    for position in positions:
        bloom["bit_array"][position] = 1
    bloom["items_added"] = bloom["items_added"] + 1


def check_item(bloom, item):
    positions = generate_hashes(item, bloom["number_of_hashes"], bloom["size"])
    for position in positions:
        if bloom["bit_array"][position] == 0:
            return False
    return True


def estimate_false_positive_rate(bloom):
    k = bloom["number_of_hashes"]
    m = bloom["size"]
    n = bloom["items_added"]
    return (1 - math.exp((-k * n) / m)) ** k


# ── Data generators ───────────────────────────────────────────────────────────

def make_words(count):
    base_words = [
        "apple", "banana", "orange", "grape", "mango", "computer", "science",
        "python", "university", "student", "library", "database", "network",
        "system", "memory", "house", "garden", "street", "city", "country",
        "music", "guitar", "piano", "book", "paper", "water", "fire", "earth",
        "sun", "moon", "star", "train", "school", "teacher", "doctor", "flower",
        "dog", "cat", "bird", "fish", "red", "blue", "green", "happy", "fast",
    ]
    suffixes = ["", "s", "ed", "ing", "er", "ly", "ness", "tion"]
    words = []
    for i in range(count):
        base = base_words[i % len(base_words)]
        suffix = suffixes[(i // len(base_words)) % len(suffixes)]
        words.append(base + suffix + "_" + str(i))
    return words


def make_dna(count, length=20):
    random.seed(42)
    result = []
    for _ in range(count):
        seq = ""
        for _ in range(length):
            seq = seq + random.choice("ACGT")
        result.append(seq)
    return result


def make_random_strings(count, length=12):
    random.seed(99)
    chars = string.ascii_letters + string.digits
    result = []
    for _ in range(count):
        s = ""
        for _ in range(length):
            s = s + random.choice(chars)
        result.append(s)
    return result


# ── Benchmark helpers ─────────────────────────────────────────────────────────

def time_insert(bloom, items):
    start = time.perf_counter()
    for item in items:
        add_item(bloom, item)
    return time.perf_counter() - start


def time_search(bloom, items):
    start = time.perf_counter()
    for item in items:
        check_item(bloom, item)
    return time.perf_counter() - start


def measure_fpr(bloom, missing_items):
    hits = sum(1 for item in missing_items if check_item(bloom, item))
    return hits / len(missing_items)


# ── Experiment 1: insert and search time for increasing sizes ─────────────────

def run_timing_benchmark():
    print("=" * 60)
    print("EXPERIMENT 1 — Insert and search time")
    print("=" * 60)

    sizes = [1000, 5000, 10000, 20000, 50000, 100000]

    for size in sizes:
        bloom = create_bloom_filter(expected_items=size, false_positive_rate=0.01)
        inserted = ["ins_" + str(i) for i in range(size)]
        missing = ["mis_" + str(i) for i in range(size)]

        t_insert = time_insert(bloom, inserted)
        t_search_present = time_search(bloom, inserted)
        t_search_missing = time_search(bloom, missing)

        print(
            "n=" + str(size),
            "| insert=" + str(round(t_insert, 4)) + "s",
            "| search_present=" + str(round(t_search_present, 4)) + "s",
            "| search_missing=" + str(round(t_search_missing, 4)) + "s",
            "| size_bits=" + str(bloom["size"]),
            "| k=" + str(bloom["number_of_hashes"]),
        )


# ── Experiment 2: false positive rate as filter fills up ─────────────────────

def run_false_positive_experiment():
    print()
    print("=" * 60)
    print("EXPERIMENT 2 — False positive rate as filter fills up")
    print("=" * 60)

    expected_items = 5000
    bloom = create_bloom_filter(expected_items=expected_items, false_positive_rate=0.01)
    missing_items = ["missing_" + str(i) for i in range(5000)]
    checkpoints = [500, 1000, 2000, 3000, 4000, 5000, 6000, 7500, 10000, 12500, 15000]
    already_inserted = 0

    for target in checkpoints:
        new_items = ["inserted_" + str(i) for i in range(already_inserted, target)]
        for item in new_items:
            add_item(bloom, item)
        already_inserted = target

        measured = measure_fpr(bloom, missing_items)
        estimated = estimate_false_positive_rate(bloom)

        print(
            "inserted=" + str(target),
            "| measured_fpr=" + str(round(measured, 4)),
            "| formula_estimate=" + str(round(estimated, 4)),
        )


# ── Experiment 3: compression rate ───────────────────────────────────────────

def run_compression_experiment():
    print()
    print("=" * 60)
    print("EXPERIMENT 3 — Compression rate")
    print("=" * 60)

    expected_values = [1000, 5000, 10000, 50000, 100000]
    rates = [0.1, 0.05, 0.01, 0.001]
    bits_per_word = 10 * 8

    for n in expected_values:
        raw = n * bits_per_word
        for rate in rates:
            bloom = create_bloom_filter(expected_items=n, false_positive_rate=rate)
            compression = bloom["size"] / raw
            print(
                "n=" + str(n),
                "| fpr=" + str(rate),
                "| bloom_bits=" + str(bloom["size"]),
                "| raw_bits=" + str(raw),
                "| compression=" + str(round(compression, 4)),
            )


# ── Experiment 4: data type comparison ───────────────────────────────────────

def run_data_type_comparison():
    print()
    print("=" * 60)
    print("EXPERIMENT 4 — Performance across data types")
    print("=" * 60)

    count = 10000
    half = count // 2

    datasets = [
        ("Words", make_words(count)),
        ("DNA sequences", make_dna(count)),
        ("Random strings", make_random_strings(count)),
    ]

    for label, items in datasets:
        inserted = items[:half]
        missing = items[half:]

        bloom = create_bloom_filter(expected_items=half, false_positive_rate=0.01)

        t_insert = time_insert(bloom, inserted)
        t_search = time_search(bloom, inserted)
        fpr = measure_fpr(bloom, missing)

        print(
            label,
            "| insert=" + str(round(t_insert, 4)) + "s",
            "| search=" + str(round(t_search, 4)) + "s",
            "| fpr=" + str(round(fpr, 4)),
        )


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Bloom Filter HPC Benchmark")
    print("Bilal Malik — Concepts of Data Science 2025-2026")
    print()

    run_timing_benchmark()
    run_false_positive_experiment()
    run_compression_experiment()
    run_data_type_comparison()

    print()
    print("All experiments finished.")
