"""Run all local experiments from one file."""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_script(script_path):
    print("Running", script_path)
    subprocess.run([sys.executable, str(script_path)], check=True)


def main():
    # Generate data files first so all benchmarks can use real data
    run_script(ROOT / "scripts" / "generate_test_data.py")

    run_script(ROOT / "benchmarks" / "benchmark_local.py")
    run_script(ROOT / "benchmarks" / "false_positive_experiment.py")
    run_script(ROOT / "benchmarks" / "compression_experiment.py")
    run_script(ROOT / "benchmarks" / "data_type_comparison.py")

    print("All local experiments finished.")


if __name__ == "__main__":
    main()
