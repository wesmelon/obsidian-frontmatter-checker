# Obsidian Frontmatter Checker

Tiny Python utility to check off named items in an Obsidian note's YAML frontmatter.

It can be used as:

- a CLI script
- an importable Python function
- a FastAPI HTTP POST API

## Supported frontmatter shapes

Top-level boolean keys:

```yaml
---
TOOK VITAMINS: false
TOOK CREATINE: false
---
```

List entries with `name` and `checked` fields under any top-level list:

```yaml
---
checks:
  - name: TOOK VITAMINS
    checked: false
  - name: TOOK CREATINE
    checked: false
---
```

Matching is case-insensitive and whitespace-normalized.

## Install

```bash
python -m pip install -e '.[test]'
```

## CLI

```bash
obsidian-frontmatter-checker ~/Vault/Daily/2026-04-30.md "TOOK VITAMINS" "TOOK CREATINE"
```

Output:

```json
{
  "updated": ["TOOK VITAMINS", "TOOK CREATINE"],
  "already_checked": [],
  "missing": []
}
```

## HTTP API

Run:

```bash
uvicorn obsidian_frontmatter_checker.api:app --host 127.0.0.1 --port 8000
```

POST:

```bash
curl -X POST http://127.0.0.1:8000/update \
  -H 'content-type: application/json' \
  -d '{"path":"/Users/me/Vault/Daily/2026-04-30.md","names":["TOOK VITAMINS","TOOK CREATINE"]}'
```

Response is the same summary JSON as the CLI.

## Python

```python
from obsidian_frontmatter_checker.core import update_note_file

summary = update_note_file("~/Vault/Daily/2026-04-30.md", ["TOOK VITAMINS"])
```

## Tests

```bash
python -m pytest -q
```
