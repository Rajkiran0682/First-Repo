from __future__ import annotations
from typing import Dict, List, Tuple

from .models import DiffReport, Endpoint, EndpointChange, Parameter


def _param_key(p: Parameter) -> tuple:
    return (p.location, p.name)


def _index_params(params: Tuple[Parameter, ...]) -> dict:
    return { _param_key(p): p for p in params }


def _compare_parameters(old: Tuple[Parameter, ...], new: Tuple[Parameter, ...]):
    old_idx = _index_params(old)
    new_idx = _index_params(new)

    additions: List[Parameter] = []
    removals: List[Parameter] = []
    modifications: List[tuple] = []

    for key, new_p in new_idx.items():
        old_p = old_idx.get(key)
        if old_p is None:
            additions.append(new_p)
        else:
            if (old_p.required != new_p.required) or (old_p.schema_type != new_p.schema_type):
                modifications.append((old_p, new_p))

    for key, old_p in old_idx.items():
        if key not in new_idx:
            removals.append(old_p)

    return additions, removals, modifications


def _endpoint_key(e: Endpoint) -> tuple:
    return (e.path, e.method)


def diff_endpoints(old_endpoints: List[Endpoint], new_endpoints: List[Endpoint]) -> DiffReport:
    old_map = { _endpoint_key(e): e for e in old_endpoints }
    new_map = { _endpoint_key(e): e for e in new_endpoints }

    report = DiffReport()

    # Added and modified
    for key, new_e in new_map.items():
        old_e = old_map.get(key)
        if old_e is None:
            report.added.append(EndpointChange(change_type="added", endpoint=new_e))
            continue

        additions, removals, modifications = _compare_parameters(old_e.parameters, new_e.parameters)
        desc_changed = (old_e.description or "").strip() != (new_e.description or "").strip()
        vis_changed = (old_e.visibility != new_e.visibility)
        rb_changed = old_e.request_body != new_e.request_body

        if additions or removals or modifications or desc_changed or vis_changed or rb_changed:
            change = EndpointChange(
                change_type="modified",
                endpoint=new_e,
                param_additions=additions,
                param_removals=removals,
                param_modifications=modifications,
                description_changed=desc_changed or vis_changed or rb_changed,
            )
            report.modified.append(change)

    # Removed
    for key, old_e in old_map.items():
        if key not in new_map:
            report.removed.append(EndpointChange(change_type="removed", endpoint=old_e))

    return report
