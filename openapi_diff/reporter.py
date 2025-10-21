from __future__ import annotations
from csv import DictWriter
from io import StringIO
from typing import Iterable

from .models import DiffReport, EndpointChange, Parameter


def _format_params(params: Iterable[Parameter]) -> str:
    return "; ".join(
        f"{p.location}:{p.name}{' (req)' if p.required else ''}{f'[{p.schema_type}]' if p.schema_type else ''}"
        for p in params
    )


def to_csv(report: DiffReport) -> str:
    output = StringIO()
    fieldnames = [
        "change_type",
        "method",
        "path",
        "visibility",
        "description_changed",
        "param_additions",
        "param_removals",
        "param_modifications",
    ]
    writer = DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    for change in report.all_changes():
        writer.writerow(
            {
                "change_type": change.change_type,
                "method": change.endpoint.method,
                "path": change.endpoint.path,
                "visibility": change.endpoint.visibility,
                "description_changed": "yes" if change.description_changed else "",
                "param_additions": _format_params(change.param_additions),
                "param_removals": _format_params(change.param_removals),
                "param_modifications": ", ".join(
                    f"{old.location}:{old.name}: req {old.required}->{new.required}; type {old.schema_type}->{new.schema_type}"
                    for (old, new) in change.param_modifications
                ),
            }
        )

    return output.getvalue()
