from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Sequence

from .catalog import Component
from .state import env_path, ensure_workspace_layout, load_state, save_state, utc_now


PromptFn = Callable[[str, bool], str]


@dataclass
class InstallResult:
    selected: List[str]
    skipped: List[str]
    state_file: Path
    plan_file: Path
    env_file: Path
    snippet_file: Path


def default_prompt(prompt: str, secret: bool) -> str:
    try:
        if secret:
            import getpass

            return getpass.getpass(prompt)
    except Exception:
        pass
    return input(prompt)


def prompt_for_selection(components: Sequence[Component]) -> List[Component]:
    print("Available components:")
    for idx, component in enumerate(components, start=1):
        print(f"  {idx:>2}. {component.name} [{component.id}] - {component.summary}")
    raw = input("Select components by number (comma separated, blank = all): ").strip()
    if not raw:
        return list(components)
    indexes = []
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        indexes.append(int(item))
    selected = []
    for idx in indexes:
        if idx < 1 or idx > len(components):
            raise ValueError(f"Selection out of range: {idx}")
        selected.append(components[idx - 1])
    deduped = []
    seen = set()
    for component in selected:
        if component.id not in seen:
            deduped.append(component)
            seen.add(component.id)
    return deduped


def collect_env_vars(
    components: Sequence[Component],
    prompt_fn: PromptFn,
    existing_values: Dict[str, str],
) -> Dict[str, str]:
    collected: Dict[str, str] = {}
    interactive = sys.stdin.isatty()
    for component in components:
        for env_var in component.env_vars:
            if env_var.name in collected or env_var.name in existing_values or os.getenv(env_var.name):
                continue
            if not interactive:
                continue
            prompt = f"{component.name}: enter {env_var.label} ({env_var.name})"
            if not env_var.required:
                prompt += " [optional]"
            prompt += ": "
            try:
                value = prompt_fn(prompt, env_var.secret).strip()
            except EOFError:
                value = ""
            if value:
                collected[env_var.name] = value
    return collected


def read_env_file(path: Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    values: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def write_env_file(path: Path, values: Dict[str, str]) -> None:
    lines = [
        "# Local secrets for agent-powerpack generated setup.",
        "# Keep this file out of version control.",
        "",
    ]
    for key in sorted(values):
        lines.append(f"{key}={values[key]}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    path.chmod(0o600)


def render_plan(agent: str, workspace: Path, components: Sequence[Component]) -> str:
    lines = [
        f"# Agent Powerpack Plan",
        "",
        f"- Generated at: {utc_now()}",
        f"- Workspace: {workspace}",
        f"- Agent target: {agent}",
        "",
    ]
    for component in components:
        lines.extend(
            [
                f"## {component.name} ({component.id})",
                f"- Category: {component.category}",
                f"- Kind: {component.kind}",
                f"- Mode: {component.install_mode}",
                f"- Why: {component.why_recommended}",
                f"- Setup URL: {component.setup_url}",
            ]
        )
        if component.package_hint:
            lines.append(f"- Package hint: `{component.package_hint}`")
        if component.env_vars:
            env_names = ", ".join(var.name for var in component.env_vars)
            lines.append(f"- Env vars: {env_names}")
        if component.notes:
            lines.append("- Notes:")
            for note in component.notes:
                lines.append(f"  - {note}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def render_snippets(agent: str, components: Sequence[Component]) -> str:
    lines = [
        "# Generated config snippets",
        "",
        "These snippets reference environment variables from `.agent-powerpack/.env.local`.",
        "",
    ]
    for component in components:
        lines.extend(
            [
                f"## {component.name} [{component.id}]",
                f"- Agent target: {agent}",
                f"- Install mode: {component.install_mode}",
                f"- Setup URL: {component.setup_url}",
            ]
        )
        if component.package_hint:
            lines.append(f"- Suggested package/server: `{component.package_hint}`")
        if component.env_vars:
            for env_var in component.env_vars:
                lines.append(f"- Env: `{env_var.name}`")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def apply_installation(
    workspace: Path,
    agent: str,
    components: Sequence[Component],
    mode: str,
    prompt_fn: PromptFn = default_prompt,
) -> InstallResult:
    state_dir = ensure_workspace_layout(workspace)
    current_state = load_state(workspace)
    current_env = read_env_file(env_path(workspace))
    collected_env = collect_env_vars(components, prompt_fn, current_env)
    merged_env = {**current_env, **collected_env}

    plan_file = state_dir / "generated" / "install-plan.md"
    snippet_file = state_dir / "generated" / f"{agent}-snippets.md"
    plan_file.write_text(render_plan(agent, workspace, components), encoding="utf-8")
    snippet_file.write_text(render_snippets(agent, components), encoding="utf-8")

    if mode == "apply" and merged_env:
        write_env_file(env_path(workspace), merged_env)

    selected_ids = [component.id for component in components]
    skipped_ids = []
    for component in components:
        current_state["components"][component.id] = {
            "name": component.name,
            "category": component.category,
            "status": component.record_status_on_apply if mode == "apply" else "planned",
            "install_mode": component.install_mode,
            "agent": agent,
            "updated_at": utc_now(),
            "setup_url": component.setup_url,
        }
    save_state(workspace, current_state)

    return InstallResult(
        selected=selected_ids,
        skipped=skipped_ids,
        state_file=workspace / ".agent-powerpack" / "state.json",
        plan_file=plan_file,
        env_file=env_path(workspace),
        snippet_file=snippet_file,
    )


def mark_skipped(workspace: Path, components: Sequence[Component], reason: str = "") -> Path:
    current_state = load_state(workspace)
    for component in components:
        current_state["components"][component.id] = {
            "name": component.name,
            "category": component.category,
            "status": "skipped",
            "install_mode": component.install_mode,
            "updated_at": utc_now(),
            "reason": reason,
            "setup_url": component.setup_url,
        }
    save_state(workspace, current_state)
    return workspace / ".agent-powerpack" / "state.json"


def doctor(workspace: Path, components: Sequence[Component]) -> List[str]:
    state = load_state(workspace)
    current_env = read_env_file(env_path(workspace))
    issues: List[str] = []
    for component in components:
        record = state["components"].get(component.id)
        if not record:
            issues.append(f"{component.id}: missing state record")
            continue
        for env_var in component.env_vars:
            if env_var.required and env_var.name not in current_env and not os.getenv(env_var.name):
                issues.append(f"{component.id}: missing {env_var.name}")
    return issues


def serialize_state(workspace: Path) -> str:
    return json.dumps(load_state(workspace), indent=2, ensure_ascii=False)
