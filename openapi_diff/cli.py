from __future__ import annotations
import json
from pathlib import Path
import sys
import click

from .ingestor import load_openapi_endpoints
from .comparator import diff_endpoints
from .reporter import to_csv


@click.command()
@click.argument("old", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("new", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), default="-",
              help="Output CSV path or '-' for stdout")
@click.option("--category", type=click.Choice(["all", "public", "internal", "upcoming"], case_sensitive=False),
              default="all", help="Filter by endpoint category")
@click.option("--pretty", is_flag=True, help="Pretty-print CSV to stdout with borders (for humans)")
def main(old: Path, new: Path, out_path: Path | str, category: str, pretty: bool):
    """Diff two OpenAPI JSON files and emit a CSV report."""
    with old.open("r", encoding="utf-8") as f:
        old_json = json.load(f)
    with new.open("r", encoding="utf-8") as f:
        new_json = json.load(f)

    old_eps = load_openapi_endpoints(old_json)
    new_eps = load_openapi_endpoints(new_json)

    # Optional category filtering happens after diff to keep changes meaningful
    from .categorizer import categorize
    old_by_cat = categorize(old_eps)
    new_by_cat = categorize(new_eps)

    if category.lower() != "all":
        old_eps = old_by_cat[category.lower()]
        new_eps = new_by_cat[category.lower()]

    report = diff_endpoints(old_eps, new_eps)
    csv_str = to_csv(report)

    if out_path == "-":
        if pretty:
            try:
                import pandas as pd  # optional pretty print if available
                from io import StringIO
                df = pd.read_csv(StringIO(csv_str))
                click.echo(df.to_string(index=False))
            except Exception:
                click.echo(csv_str)
        else:
            click.echo(csv_str)
    else:
        Path(out_path).write_text(csv_str, encoding="utf-8")
        click.echo(f"Wrote report to {out_path}")


if __name__ == "__main__":
    main()
