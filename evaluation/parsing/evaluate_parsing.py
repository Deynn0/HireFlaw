"""Evaluate parsing field-level F1 against ground truth labels."""
import json
from pathlib import Path
from evaluation.parsing.field_f1 import compute_f1

FIELDS = ['name', 'email', 'phone', 'skills']

def main():
    labels = json.loads(Path('data/ground_truth/resume_labels.json').read_text())
    # TODO: load model predictions from outputs/
    predictions = labels  # placeholder: compare against self
    scores = {f: [] for f in FIELDS}
    for gt in labels:
        pred = next((p for p in predictions if p.get('resume_id') == gt['resume_id']), {})
        for field in FIELDS:
            result = compute_f1(pred.get(field, ''), gt.get(field, ''))
            scores[field].append(result['f1'])
    for field, vals in scores.items():
        print(f'{field}: F1={sum(vals)/len(vals):.3f}')

if __name__ == '__main__':
    main()