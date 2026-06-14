#!/bin/bash
#SBATCH --job-name=bloom_filter
#SBATCH --output=output.txt
#SBATCH --time=00:15:00
#SBATCH --mem=2G
#SBATCH --clusters=mindwell
#SBATCH --account=lp_mindwell_pilot

python hpc_benchmark.py
