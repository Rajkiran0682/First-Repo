# OpenAPI Diff Tool

Command-line tool to detect and report added/removed/modified endpoints between two OpenAPI JSON files.

## Install

```bash
pip install -e .
```

## Usage

```bash
openapi-diff old.json new.json --out report.csv
```

Options:
- `--category [all|public|internal|upcoming]`: Filter by visibility classification
- `--pretty`: Pretty-print to stdout if `pandas` is available

## Notes
- Visibility is inferred from operation `tags`: `internal`, `upcoming`/`beta`/`preview`.
- Parameters are compared by `(in, name)`, tracking required and schema `type` changes.
- Request bodies are compared by `required` and available content types.
- Descriptions include `summary` fallback.
