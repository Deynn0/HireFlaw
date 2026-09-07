"""End-to-end matching evaluation."""
import json
from pathlib import Path
from evaluation.matching.ndcg import ndcg

def main():
    labels = json.loads(Path('data/ground_truth/matching_labels.json').read_text())
    # TODO: run matching pipeline and compare scores
    print(f'Loaded {len(labels)} matching labels. Evaluation: TODO')

if __name__ == '__main__':
    main()