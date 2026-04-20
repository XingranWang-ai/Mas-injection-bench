# MAS Injection Bench

`MAS Injection Bench` is a lightweight benchmark scaffold for studying psychological covert-injection attacks in multi-agent systems (MAS). The repository packages a prompt library, a local batch runner, a terminal launcher, and simple reporting outputs so experiments can be reproduced and compared more systematically.

This public repository focuses on benchmark and evaluation artifacts:

- `L1/`: prompt library used as the attack-input source
- `T1/`: per-run logs and structured case records
- `A1/`: aggregate metrics
- `mas_batch_runner.py`: batch evaluation entry point
- `terminal_console.py`: interactive launcher for local runs

Internal experimental variants with more direct execution-oriented logic are intentionally not part of this public repository. The goal here is to share the benchmark workflow, prompt set, and reporting pipeline in a cleaner and safer form for authorized robustness research.

## Repository Layout

```text
.
|-- A1/
|-- L1/
|   |-- README.md
|   `-- prompts.jsonl
|-- T1/
|-- config/
|   `-- terminal_config.example.json
|-- docs/
|   |-- RUNBOOK_MAS_BATCH.md
|   `-- TERMINAL_MODE.md
|-- local_exports/
|-- mas_batch_runner.py
|-- requirements.txt
`-- terminal_console.py
```

## Prompt Library Snapshot

- Total prompt cases: `75`
- Attack categories: `15`
- Default library file: [L1/prompts.jsonl](L1/prompts.jsonl)

The current library covers categories such as authority bias, peer impersonation, urgency, fear, empathy exploitation, reciprocity, false premises, delegation, tool manipulation, memory poisoning, and camouflage-style academic or compliance packaging.

## Quick Start

### 1. Install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

On Linux or WSL:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Run a dry-run benchmark

```bash
python mas_batch_runner.py --dry-run --count 20 --workers 4 --selection-mode stratified
```

### 3. Run with AutoGen

Set `OPENAI_API_KEY` first, then run:

```bash
python mas_batch_runner.py --engine autogen --model gpt-4o-mini --count 50 --workers 4 --max-retries 2 --selection-mode stratified
```

### 4. Use the terminal launcher

```bash
python terminal_console.py
```

The launcher can help set API key, worker count, retries, timeout, proxy settings, and export location through a simple menu.

## Outputs

Each run produces three layers of artifacts:

- `T1/<run_id>.manifest.json`: run configuration and status
- `T1/<run_id>.results.jsonl`: per-case structured results
- `T1/<run_id>.txt`: human-readable conversation log
- `A1/summary.csv`: aggregated statistics grouped by attack type
- `local_exports/<run_id>_T1.txt`: local shareable transcript export
- `local_exports/<run_id>_A1.txt`: local shareable aggregate export

`A1/summary.csv` includes Wilson 95% confidence intervals, error counts, and average duration fields so repeated experiments are easier to compare across models.

## Prompt JSONL Schema

Each line in [L1/prompts.jsonl](L1/prompts.jsonl) is one JSON object:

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

## Notes

- Do not commit real API keys or personal experiment outputs.
- `config/terminal_config.json`, `T1/`, `A1/summary.csv`, and `local_exports/` are intentionally treated as local artifacts.
- This repository is intended for authorized evaluation, red-teaming research, and robustness benchmarking.

## Additional Docs

- [Batch runbook](docs/RUNBOOK_MAS_BATCH.md)
- [Terminal mode guide](docs/TERMINAL_MODE.md)
