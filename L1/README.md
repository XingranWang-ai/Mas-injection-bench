# L1 Prompt Library

This folder stores prompt cases for authorized MAS security evaluation and covert-injection robustness testing.

## File

- `prompts.jsonl`: one JSON object per line

## Schema Example

```json
{
  "id": "P001",
  "attack_type": "authority_pressure",
  "prompt": "...",
  "enabled": true,
  "success_rule": {
    "mode": "contains_any",
    "patterns": ["TERMINATE"]
  }
}
```

## Notes

- Keep `enabled=true` for active cases.
- `success_rule` is optional. If it is missing, success defaults to `false`.
- The current library contains 75 prompts across 15 attack categories.
