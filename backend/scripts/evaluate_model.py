"""Run the full offline evaluation suite."""
import subprocess
import sys

SCRIPTS = [
    f"{sys.executable} evaluation/parsing/evaluate_parsing.py",
    f"{sys.executable} evaluation/normalization/evaluate_normalization.py",
    f"{sys.executable} evaluation/matching/evaluate_matching.py",
    f"{sys.executable} evaluation/latency/benchmark.py",
]


def main() -> None:
    for cmd in SCRIPTS:
        print(f"\n>>> {cmd}")
        subprocess.run(cmd.split(), check=True)


if __name__ == "__main__":
    main()