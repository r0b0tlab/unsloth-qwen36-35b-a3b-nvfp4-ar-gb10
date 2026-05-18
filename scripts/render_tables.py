#!/usr/bin/env python3
from pathlib import Path
import csv
root = Path(__file__).resolve().parents[1]
print('Synthetic AR ramp')
with (root/'results'/'synthetic_ar_ramp.csv').open() as f:
    for r in csv.DictReader(f):
        print(f"c{r['concurrency']}: {float(r['output_throughput_tok_s']):.2f} output tok/s, {float(r['total_token_throughput_tok_s']):.2f} total tok/s")
print('\nTask benchmarks')
with (root/'results'/'task_benchmarks.csv').open() as f:
    for r in csv.DictReader(f):
        print(f"{r['dataset']} c{r['concurrency']}: {float(r['throughput_tok_s']):.2f} tok/s")
