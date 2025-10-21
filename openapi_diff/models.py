from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Parameter:
    name: str
    location: str  # path, query, header, cookie
    required: bool
    schema_type: Optional[str] = None


@dataclass(frozen=True)
class RequestBody:
    required: bool
    content_types: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Endpoint:
    path: str
    method: str
    description: str = ""
    visibility: str = "public"  # public | internal | upcoming
    parameters: Tuple[Parameter, ...] = ()
    request_body: Optional[RequestBody] = None


@dataclass
class EndpointChange:
    change_type: str  # added | removed | modified
    endpoint: Endpoint
    param_additions: List[Parameter] = field(default_factory=list)
    param_removals: List[Parameter] = field(default_factory=list)
    param_modifications: List[Tuple[Parameter, Parameter]] = field(default_factory=list)  # (old, new)
    description_changed: bool = False


@dataclass
class DiffReport:
    added: List[EndpointChange] = field(default_factory=list)
    removed: List[EndpointChange] = field(default_factory=list)
    modified: List[EndpointChange] = field(default_factory=list)

    def all_changes(self) -> List[EndpointChange]:
        return self.added + self.removed + self.modified
