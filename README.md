# batch-file-toolkit

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](tests/)

A small, **safe-by-default** library for bulk file operations. Every destructive
action is previewable: you build a *plan* (or pass a callback) and inspect it
before anything touches disk.

```
batch-file-toolkit
┌──────────┬──────────┬──────────┬──────────────┐
│  hashes  │  dedupe  │  rename  │  organize    │
└──────────┴──────────┴──────────┴──────────────┘
   SHA-256    find/rm    regex     by-ext / by-date
   content    dups       plan      folders
```

## Safety model

| Rule | Why |
|------|-----|
| Plans before action | `build_rename_plan` / `organize_*` return a plan; pass a callback for a dry run |
| Basename-only rename | patterns never touch directory paths → can't escape the folder |
| Keep-one dedupe | `remove_duplicates` always preserves a copy |
| No silent deletes | removals are explicit and reported in `DupReport.removed` |

## Features

- **Hashing** — streaming SHA-256 of files and whole trees
- **Dedupe** — group identical files, report wasted bytes, safe removal
- **Rename** — regex find/replace on basenames with backrefs + preview
- **Organize** — sort files into folders by extension or by `YYYY-MM` date
- **Zero dependencies** — pure standard library, fully offline-testable

## Install

```bash
pip install -r requirements.txt
```

## Usage

```python
from batch_file_toolkit import (
    find_duplicates, remove_duplicates,
    build_rename_plan, apply_plan,
    organize_by_extension,
)

# Dedupe (dry run first)
report = find_duplicates(["a.jpg", "b.jpg", "c.jpg"])
print(report.wasted_bytes, "bytes wasted")
remove_duplicates(report)   # keeps one copy per group

# Rename with preview
plan = build_rename_plan(files, r"IMG_", "photo_")
print(plan.preview())       # inspect before committing
apply_plan(plan)

# Organize downloads by type
organize_by_extension("~/Downloads")
```

## Verified behavior (in `tests/`)

- identical content ⇒ equal hash; different content ⇒ different hash
- `find_duplicates` groups copies, `wasted_bytes` = size × (n−1)
- `remove_duplicates` keeps exactly one per group
- rename plan counts only matched files; `apply` produces renamed files
- `organize_by_extension` moves files into `.pdf`/`.png` folders
- `organize_by_date` dry-run leaves files in place

## Project layout

```
batch-file-toolkit/
├── batch_file_toolkit/
│   ├── __init__.py
│   ├── hashes.py     # streaming SHA-256
│   ├── dedupe.py     # find / safe-remove duplicates
│   ├── rename.py     # regex rename plan
│   └── organize.py   # by extension / by date
├── tests/test_toolkit.py
├── conftest.py
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## License

MIT © wzx11223344
