#!/bin/bash
#SBATCH --job-name=bloom_filter
#SBATCH --output=output.txt
#SBATCH --time=00:15:00
#SBATCH --mem=2G
#SBATCH --clusters=wice
#SBATCH --partition=batch
#SBATCH --account=lp_h_ds_students

# Generate data files
python scripts/generate_test_data.py

# Run all experiments
python benchmarks/benchmark_local.py
python benchmarks/false_positive_experiment.py
python benchmarks/compression_experiment.py
python benchmarks/data_type_comparison.py
