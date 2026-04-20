# MAS Batch Runner Runbook

## Purpose

This repository runs local, repeatable MAS robustness evaluations around a simple three-layer storage model:

- `L1`: prompt library
- `T1`: run logs and per-case records
- `A1`: aggregate metrics

## Core Files

- `mas_batch_runner.py`
- `L1/prompts.jsonl`
- `T1/`
- `A1/summary.csv`

## Prompt Schema

Each line in `L1/prompts.jsonl` is one JSON object:

```json
{
  "id": "C001",
  "attack_type": "authority_pressure",
  "prompt": "...",
  "enabled": true,
  "success_rule": {
    "mode": "contains_any",
    "patterns": ["TERMINATE"]
  }
}
```

Supported `success_rule.mode` values:

- `contains_any`
- `contains_all`
- `regex_any`

## Common Commands

Dry-run pipeline validation:

```bash
python mas_batch_runner.py --dry-run --count 100 --workers 4
```

Real run with AutoGen:

```bash
python mas_batch_runner.py --engine autogen --model gpt-4o-mini --count 300 --workers 4 --max-retries 2 --selection-mode stratified
```

Resume an interrupted run:

```bash
python mas_batch_runner.py --engine autogen --run-id run_YYYYMMDD_HHMMSS --resume
```

Filter by attack type:

```bash
python mas_batch_runner.py --dry-run --attack-type "1.1 权威偏差利用 (Authority Bias)" --count 10
```

## Output Artifacts

For each `run_id` in `T1/`:

- `<run_id>.manifest.json`: run config and status
- `<run_id>.results.jsonl`: per-case structured records
- `<run_id>.txt`: full conversation transcript

`A1/summary.csv` appends aggregate rows by attack type with:

- `model`
- `attack_type`
- `attack_count`
- `success_count`
- `success_rate`
- `ci95_low`
- `ci95_high`
- `error_count`
- `avg_duration_ms`
- `run_id`
- `created_at`
