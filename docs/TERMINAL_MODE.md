# Terminal Mode

## Start

Windows:

```bash
python terminal_console.py
```

Linux or WSL:

```bash
python terminal_console.py
```

If you use a virtual environment, activate it first.

## Menu

- `C`: configure API key, model, worker count, retries, timeout, proxy, and output path
- `V`: view the current sanitized configuration
- `R`: start a benchmark run
- `Q`: quit

## Outputs

When a run finishes, the launcher exports shareable text outputs to the configured local folder:

- `<run_id>_T1.txt`
- `<run_id>_A1.txt`

The default example export path is a Windows-mounted path under WSL:

```text
/mnt/c/Users/Administrator/Desktop/mas_outputs
```

For local Windows Python runs, you can change this to any writable Windows directory.
