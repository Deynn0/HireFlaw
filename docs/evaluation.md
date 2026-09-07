# Evaluation Framework

## 1. Parsing Evaluation

### Field-Level F1

Computed per field (name, email, skills[], experience[], …).

```bash
python evaluation/parsing/evaluate_parsing.py \
  --ground-truth data/ground_truth/resume_labels.json \
  --predictions outputs/parsed_resumes.json
```

Outputs: precision, recall, F1 per field + macro average.

---

## 2. Skill Normalisation Evaluation

Measures how accurately raw skill strings are mapped to taxonomy nodes.

```bash
python evaluation/normalization/evaluate_normalization.py
```

Metrics:
- **Exact match accuracy**: Fraction of skills mapped to the correct canonical node
- **Top-3 accuracy**: Correct node in top 3 candidates

---

## 3. Matching Evaluation

### NDCG@k

Normalised Discounted Cumulative Gain at rank k.

```bash
python evaluation/matching/evaluate_matching.py \
  --k 10 \
  --labels data/ground_truth/matching_labels.json
```

### Human Correlation

Spearman correlation between model scores and recruiter ratings.

---

## 4. Latency Benchmark

```bash
python evaluation/latency/benchmark.py \
  --n-resumes 100 \
  --concurrency 10
```

Reports p50, p95, p99 end-to-end parse latency.

---

## 5. Load Test

```bash
python evaluation/load/concurrent_test.py \
  --users 50 \
  --duration 60
```

Verifies the system handles concurrent uploads without degradation.

---

## Target Metrics

| Metric | Target |
|--------|--------|
| Field F1 (macro) | ≥ 0.90 |
| Skill normalisation accuracy | ≥ 0.85 |
| NDCG@10 | ≥ 0.80 |
| p95 parse latency | ≤ 5 s |
| Throughput (concurrent 50) | ≥ 10 resumes/s |
