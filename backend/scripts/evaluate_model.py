"""Run the full offline evaluation suite."""
import subprocess, sys

SCRIPTS = [
    'python evaluation/parsing/evaluate_parsing.py',
    'python evaluation/normalization/evaluate_normalization.py',
    'python evaluation/matching/evaluate_matching.py',
    'python evaluation/latency/benchmark.py',
]

for cmd in SCRIPTS:
    print(f'\n>>> {cmd}')
    subprocess.run(cmd.split(), check=True)