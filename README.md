# Bloom Filter Project — Concepts of Data Science 2025-2026

**Hasselt University**

**Student Name:** Bilal Malik (2505964)

---

## Bloom filter?

A Bloom filter is a space-efficient data structure used to test whether an item is a member of a set. It is faster and uses far less memory than storing the items directly.

It answers one of two things:

- **Definitely not present** — if any of the checked bits is 0, the item was never inserted
- **Possibly present** — if all checked bits are 1, the item was probably inserted

A Bloom filter can produce **false positives** (saying an item is present when it is not), but it never produces **false negatives** (an item that was inserted is always found again). This makes it very useful for applications where memory matters and occasional false positives are acceptable, such as checking if a URL is in a blocklist or if a username is already taken.

---

## Implementation

The Bloom filter is implemented in Python using a **functional approach**. There are no classes. The filter is stored as a plain Python dictionary, and all operations are plain functions.

```python
bloom = create_bloom_filter(expected_items=1000, false_positive_rate=0.01)
add_item(bloom, "apple")
check_item(bloom, "apple")    # True  — item was inserted
check_item(bloom, "mango")    # False — item was not inserted
```

The internal state of the filter looks like this:

```python
{
    "expected_items": 1000,
    "false_positive_rate": 0.01,
    "size": 9586,           # number of bits in the bit array
    "number_of_hashes": 7,  # number of hash functions
    "bit_array": [0, 1, 0, ...],
    "items_added": 0,
}
```

### Hash functions

Each item is hashed `k` times using SHA-256 with a different seed each time. SHA-256 gives a stable, well-distributed hash on every platform and for every type of input.

```python
def hash_item(item, seed, size):
    text = str(item) + "_" + str(seed)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return int(digest, 16) % size
```

### Choosing the size and number of hashes

The optimal bit array size `m` and number of hash functions `k` are calculated from the expected number of items `n` and the target false positive rate `p`:

```
m = ceil( -n * ln(p) / (ln(2))^2 )
k = round( (m / n) * ln(2) )
```

For example, for 1000 items and a 1% false positive rate: `m = 9586 bits`, `k = 7`.

---

## Repository structure

```
bloom-filter-project/
├── bloom_filter/
│   ├── __init__.py               exports all public functions
│   ├── bloom_filter.py           main Bloom filter functions
│   └── hash_functions.py         hash helper functions
├── tests/
│   ├── test_bloom_filter.py      correctness tests
│   └── test_hash_functions.py    hash function tests
├── notebooks/
│   └── demo_bloom_filter.ipynb   interactive demo
├── data/
│   ├── words_sample.txt          English words (20000)
│   ├── dna_sample.txt            DNA sequences (20000)
│   └── random_strings_sample.txt random strings (20000)
├── benchmarks/
│   ├── benchmark_local.py          insert and search timing
│   ├── false_positive_experiment.py  false positive rate experiment
│   ├── compression_experiment.py     compression rate experiment
│   ├── data_type_comparison.py       performance across data types
│   └── results/                    CSV result files
├── plots/                          all generated plots
├── scripts/
│   ├── generate_test_data.py     generates the data files
│   └── run_all_local.py          runs all experiments locally
├── hpc/
│   ├── hpc_benchmark.py          self-contained HPC script
│   ├── job.sh                    SLURM job script used on VSC
│   ├── README.md                 HPC setup instructions
│   └── output/
│       └── hpc_run_output.txt    actual output from the HPC run
├── requirements.txt
└── environment.yml
```

---

## Installation

```bash
pip install -r requirements.txt
```

Or with conda:

```bash
conda env create -f environment.yml
conda activate bloom-filter-project
```

---

## Running the tests

```bash
pytest
```

All 24 tests pass. The tests cover:

- Inserted items are always found (no false negatives) — for words, DNA sequences, and random strings
- The empty filter never reports an item as present
- The items-added counter is correct
- Hash positions are always within the valid range
- Hash positions are well spread across the bit array for all three data types
- The false positive rate stays near the target rate when the filter is at capacity
- Invalid inputs raise a clear error

---

## Time and space complexity

| Operation | Time complexity | Explanation |
|---|---|---|
| Insert | O(k) | Compute k hash positions, set k bits |
| Search | O(k) | Compute k hash positions, check k bits |
| Space | O(m) | Store only the bit array of m bits |

Since `k` is a small fixed number (7 for 1% false positive rate), both insert and search are effectively **O(1)** — constant time regardless of how many items are already in the filter. This is one of the main advantages of a Bloom filter over a hash set.

The size `m` grows linearly with the number of expected items `n`, and logarithmically as the target false positive rate `p` gets smaller.

---

## Experiments and results

### Experiment 1 — Insert and search time

The benchmark measures how long it takes to insert and search for an increasing number of items. Each filter is correctly sized for its target number of items.

```bash
python benchmarks/benchmark_local.py
```

**Results:**

![Insertion time](plots/insertion_time.png)

![Search time](plots/search_time.png)

Both insert and search time grow **linearly** with the number of items. This confirms the O(k) complexity — since k is fixed at 7, each individual operation takes the same time regardless of how full the filter is. The total time simply scales with how many items are processed.

Search time for missing items is nearly identical to search time for inserted items. This is expected: the filter always checks all k bits before returning a result.

---

### Experiment 2 — False positive rate as the filter fills up

This experiment uses **one fixed filter** designed for 5000 items (1% target false positive rate) and inserts items step by step, measuring the false positive rate at each checkpoint. It also tests what happens when the number of inserted items exceeds the design capacity.

```bash
python benchmarks/false_positive_experiment.py
```

**Results:**

![False positive rate as filter fills up](plots/false_positive_over_capacity.png)

Key observations:

- When the filter is less than half full, the false positive rate is nearly zero
- At exactly the design capacity (5000 items, dashed line), the measured rate is ~1.1%, very close to the target of 1%
- Beyond the design capacity, the false positive rate rises sharply — at 3× capacity (15000 items) it reaches ~45%
- The formula estimate (orange line) tracks the measured rate very closely throughout, which confirms the theoretical model is accurate

---

### Experiment 3 — Compression rate

This experiment compares the size of the Bloom filter in bits to the estimated raw storage size (assuming 10 characters per item, 8 bits per character). It tests different combinations of expected item counts and target false positive rates.

```bash
python benchmarks/compression_experiment.py
```

**Results:**

![Compression rate](plots/compression_rate.png)

Key observations:

- The compression rate is **flat** with respect to the number of items. This is mathematically expected: both the filter size and the raw storage size grow linearly with `n`, so their ratio is constant
- The compression rate depends **only on the target false positive rate**, not on the number of items
- A filter with 10% false positive rate uses only ~6% of the raw storage space
- A filter with 0.1% false positive rate uses ~18% of the raw storage space
- This confirms the fundamental trade-off: a tighter false positive rate requires a larger filter, but even the strictest setting tested (0.1% FPR) uses less than 20% of the raw storage — a very significant space saving

---

### Experiment 4 — Performance across data types

The Bloom filter was tested with three different data types to check whether the type of input affects performance.

```bash
python benchmarks/data_type_comparison.py
```

Data types used:

- **English words** — natural language text with common patterns
- **DNA sequences** — strings of only 4 characters (A, C, G, T), length 20
- **Random strings** — random alphanumeric strings, length 12

**Results:**

![Data type comparison](plots/data_type_comparison.png)

| Data type | Insert time | Search time | False positive rate |
|---|---|---|---|
| English words | 0.037s | 0.037s | 0.009 |
| DNA sequences | 0.037s | 0.037s | 0.011 |
| Random strings | 0.037s | 0.030s | 0.009 |

All three data types give nearly identical insert time, search time, and false positive rate. This shows that the SHA-256 based hash function distributes all data types evenly across the bit array, regardless of the character set or string structure of the input.

---

## HPC results

All experiments were also run on the VSC HPC cluster (mindwell cluster, `batch_graniterapids` partition) to get results on a dedicated compute node with stable, reproducible timing.

**Job script used:** [`hpc/job.sh`](hpc/job.sh)

**Full output:** [`hpc/output/hpc_run_output.txt`](hpc/output/hpc_run_output.txt)

Summary of HPC timing results (node: m11c05n2, 1 CPU, 2GB RAM):

| Items | Insert time | Search time |
|---|---|---|
| 1,000 | 0.0076s | 0.0074s |
| 5,000 | 0.0371s | 0.0368s |
| 10,000 | 0.0751s | 0.0740s |
| 20,000 | 0.1491s | 0.1471s |
| 50,000 | 0.3745s | 0.3698s |
| 100,000 | 0.7550s | 0.7425s |

The linear scaling pattern on HPC matches the local results, confirming that the O(k) complexity holds regardless of hardware.

---

## Running all experiments locally

```bash
# Generate the data files first
python scripts/generate_test_data.py

# Run all four experiments
python scripts/run_all_local.py
```

Or run each experiment individually:

```bash
python benchmarks/benchmark_local.py
python benchmarks/false_positive_experiment.py
python benchmarks/compression_experiment.py
python benchmarks/data_type_comparison.py
```

---

## Conclusions

### 1. Insert and search time scale linearly

Both operations are O(k) per item. Since k is fixed (7 for 1% FPR), the time per operation is constant. Total time scales linearly with the number of items processed, which was confirmed on both the local machine and the HPC cluster.

### 2. The false positive rate is predictable and controllable

The measured false positive rate matches the theoretical formula very closely at all fill levels. At design capacity the filter delivers exactly the promised false positive rate. When the filter is overfilled, the rate rises sharply and predictably. This means a Bloom filter must be sized correctly for its expected workload.

### 3. The compression rate depends only on the false positive rate

The Bloom filter always uses far less space than storing the items directly. The compression ratio is constant for a fixed false positive rate — it does not change as the number of items grows. A 1% FPR filter uses about 12% of the raw storage space, regardless of whether it holds 1000 or 100000 items.

### 4. The hash function works equally well for all data types

Insert time, search time, and false positive rate were nearly identical for English words, DNA sequences, and random strings. The SHA-256 based hash function distributes all data types uniformly, with no clustering or performance difference between input types.
