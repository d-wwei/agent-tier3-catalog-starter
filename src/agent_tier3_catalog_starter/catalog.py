from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from typing import Dict, List, Optional


CATALOG_DIR = resources.files("agent_tier3_catalog_starter").joinpath("catalog_data/components")


@dataclass(frozen=True)
class EnvVar:
    name: str
    label: str
    required: bool
    secret: bool


@dataclass(frozen=True)
class Component:
    id: str
    name: str
    category: str
    kind: str
    install_mode: str
    summary: str
    description: str
    why_recommended: str
    homepage: str
    setup_url: str
    package_hint: Optional[str]
    supports: List[str]
    env_vars: List[EnvVar]
    notes: List[str]

    @property
    def record_status_on_apply(self) -> str:
        return "installed" if self.install_mode == "snippet" else "self-managed"


def _load_component(path) -> Component:
    payload = json.loads(path.read_text(encoding="utf-8"))
    env_vars = [
        EnvVar(
            name=item["name"],
            label=item.get("label", item["name"]),
            required=item.get("required", True),
            secret=item.get("secret", True),
        )
        for item in payload.get("env_vars", [])
    ]
    return Component(
        id=payload["id"],
        name=payload["name"],
        category=payload["category"],
        kind=payload["kind"],
        install_mode=payload["install_mode"],
        summary=payload["summary"],
        description=payload["description"],
        why_recommended=payload["why_recommended"],
        homepage=payload["homepage"],
        setup_url=payload["setup_url"],
        package_hint=payload.get("package_hint"),
        supports=payload.get("supports", ["claude-code", "codex", "gemini"]),
        env_vars=env_vars,
        notes=payload.get("notes", []),
    )


def load_catalog() -> List[Component]:
    components = [
        _load_component(path)
        for path in sorted(CATALOG_DIR.iterdir(), key=lambda item: item.name)
        if path.name.endswith(".json")
    ]
    return sorted(components, key=lambda item: (item.category, item.name.lower()))


def get_component(component_id: str) -> Component:
    for component in load_catalog():
        if component.id == component_id:
            return component
    raise KeyError(f"Unknown component: {component_id}")


def group_by_category(components: List[Component]) -> Dict[str, List[Component]]:
    grouped: Dict[str, List[Component]] = {}
    for component in components:
        grouped.setdefault(component.category, []).append(component)
    return grouped
