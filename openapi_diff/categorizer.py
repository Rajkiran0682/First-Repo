from __future__ import annotations
from typing import Dict, Iterable, List

from .models import Endpoint


def categorize(endpoints: Iterable[Endpoint]) -> Dict[str, List[Endpoint]]:
    categories = {"public": [], "internal": [], "upcoming": []}
    for e in endpoints:
        key = e.visibility if e.visibility in categories else "public"
        categories[key].append(e)
    for k in categories:
        categories[k].sort(key=lambda e: (e.path, e.method))
    return categories
