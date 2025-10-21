from __future__ import annotations
from typing import Dict, Iterable, List, Optional, Tuple
from dataclasses import dataclass

from .models import Endpoint, Parameter, RequestBody


def _get_visibility_from_tags(tags: Optional[List[str]]) -> str:
    if not tags:
        return "public"
    lowered = {t.lower() for t in tags}
    if "internal" in lowered:
        return "internal"
    if "upcoming" in lowered or "beta" in lowered or "preview" in lowered:
        return "upcoming"
    return "public"


def _extract_parameters(raw_params: Optional[List[dict]]) -> Tuple[Parameter, ...]:
    if not raw_params:
        return ()
    params: List[Parameter] = []
    for p in raw_params:
        if "$ref" in p:
            # Skip $ref parameters for now; could be resolved if components provided
            continue
        name = p.get("name", "")
        location = p.get("in", "")
        required = bool(p.get("required", False))
        schema = p.get("schema", {}) or {}
        schema_type = schema.get("type")
        params.append(Parameter(name=name, location=location, required=required, schema_type=schema_type))
    # Sort for deterministic ordering
    params.sort(key=lambda x: (x.location, x.name))
    return tuple(params)


def _extract_request_body(raw_rb: Optional[dict]) -> Optional[RequestBody]:
    if not raw_rb:
        return None
    required = bool(raw_rb.get("required", False))
    content = raw_rb.get("content", {}) or {}
    content_types = tuple(sorted(content.keys()))
    return RequestBody(required=required, content_types=content_types)


def load_openapi_endpoints(openapi_json: dict) -> List[Endpoint]:
    paths = openapi_json.get("paths", {}) or {}
    endpoints: List[Endpoint] = []

    for path, item in paths.items():
        # Operations keys per OpenAPI: get, put, post, delete, options, head, patch, trace
        for method in [
            "get",
            "put",
            "post",
            "delete",
            "options",
            "head",
            "patch",
            "trace",
        ]:
            op = item.get(method)
            if not op:
                continue
            desc = op.get("description") or op.get("summary") or ""
            tags = op.get("tags")
            visibility = _get_visibility_from_tags(tags)
            parameters = _extract_parameters(op.get("parameters"))
            request_body = _extract_request_body(op.get("requestBody"))
            endpoints.append(
                Endpoint(
                    path=path,
                    method=method.upper(),
                    description=desc.strip(),
                    visibility=visibility,
                    parameters=parameters,
                    request_body=request_body,
                )
            )

    # Deterministic ordering for stable diffs
    endpoints.sort(key=lambda e: (e.path, e.method))
    return endpoints
