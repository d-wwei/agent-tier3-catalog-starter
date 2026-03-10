from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .catalog import Component, get_component, group_by_category, load_catalog
from .installer import apply_installation, doctor, mark_skipped, prompt_for_selection, serialize_state


SUPPORTED_AGENTS = ["claude-code", "codex", "gemini"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-powerpack",
        description="One-click agent capability powerpack catalog, install guide, and self-managed recorder.",
    )
    parser.add_argument("--workspace", default=".", help="Workspace to store .agent-powerpack state in.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    catalog_parser = subparsers.add_parser("catalog", help="Browse the component catalog.")
    catalog_subparsers = catalog_parser.add_subparsers(dest="catalog_command", required=True)

    catalog_list = catalog_subparsers.add_parser("list", help="List recommended components.")
    catalog_list.add_argument("--format", choices=["text", "json"], default="text")

    catalog_show = catalog_subparsers.add_parser("show", help="Show one component.")
    catalog_show.add_argument("component_id")
    catalog_show.add_argument("--format", choices=["text", "json"], default="text")

    install_parser = subparsers.add_parser("install", help="Select components and generate a plan or apply setup artifacts.")
    install_parser.add_argument("component_ids", nargs="*", help="Optional component ids. If omitted, interactive selection is used.")
    install_parser.add_argument("--agent", choices=SUPPORTED_AGENTS, default="codex")
    install_parser.add_argument("--mode", choices=["plan", "apply"], default="plan")

    skip_parser = subparsers.add_parser("skip", help="Record components as skipped.")
    skip_parser.add_argument("component_ids", nargs="+")
    skip_parser.add_argument("--reason", default="")

    state_parser = subparsers.add_parser("state", help="Print current state.")
    state_parser.add_argument("--format", choices=["text", "json"], default="text")

    doctor_parser = subparsers.add_parser("doctor", help="Check records and required env vars.")
    doctor_parser.add_argument("component_ids", nargs="*")

    reconfigure_parser = subparsers.add_parser("reconfigure", help="Re-run plan/apply for existing or named components.")
    reconfigure_parser.add_argument("component_ids", nargs="*")
    reconfigure_parser.add_argument("--agent", choices=SUPPORTED_AGENTS, default="codex")
    reconfigure_parser.add_argument("--mode", choices=["plan", "apply"], default="apply")

    return parser


def _resolve_components(component_ids: List[str]) -> List[Component]:
    if component_ids:
        return [get_component(component_id) for component_id in component_ids]
    return load_catalog()


def _print_catalog_list(fmt: str) -> int:
    components = load_catalog()
    if fmt == "json":
        payload = [
            {
                "id": component.id,
                "name": component.name,
                "category": component.category,
                "kind": component.kind,
                "install_mode": component.install_mode,
                "summary": component.summary,
            }
            for component in components
        ]
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    for category, items in group_by_category(components).items():
        print(f"{category}")
        for component in items:
            print(f"  - {component.id}: {component.name} [{component.install_mode}]")
            print(f"    {component.summary}")
    return 0


def _print_catalog_show(component_id: str, fmt: str) -> int:
    component = get_component(component_id)
    if fmt == "json":
        payload = {
            "id": component.id,
            "name": component.name,
            "category": component.category,
            "kind": component.kind,
            "install_mode": component.install_mode,
            "summary": component.summary,
            "description": component.description,
            "why_recommended": component.why_recommended,
            "homepage": component.homepage,
            "setup_url": component.setup_url,
            "package_hint": component.package_hint,
            "supports": component.supports,
            "env_vars": [env_var.__dict__ for env_var in component.env_vars],
            "notes": component.notes,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(f"{component.name} [{component.id}]")
    print(f"Category: {component.category}")
    print(f"Kind: {component.kind}")
    print(f"Mode: {component.install_mode}")
    print(f"Summary: {component.summary}")
    print(f"Why: {component.why_recommended}")
    print(f"Homepage: {component.homepage}")
    print(f"Setup: {component.setup_url}")
    if component.package_hint:
        print(f"Package hint: {component.package_hint}")
    if component.env_vars:
        print("Env vars:")
        for env_var in component.env_vars:
            suffix = "required" if env_var.required else "optional"
            print(f"  - {env_var.name} ({suffix})")
    if component.notes:
        print("Notes:")
        for note in component.notes:
            print(f"  - {note}")
    return 0


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    workspace = Path(args.workspace).resolve()

    if args.command == "catalog":
        if args.catalog_command == "list":
            return _print_catalog_list(args.format)
        if args.catalog_command == "show":
            return _print_catalog_show(args.component_id, args.format)

    if args.command == "install":
        components = _resolve_components(args.component_ids)
        if not args.component_ids:
            components = prompt_for_selection(components)
        result = apply_installation(workspace, args.agent, components, args.mode)
        print(f"Selected: {', '.join(result.selected)}")
        print(f"Plan: {result.plan_file}")
        print(f"Snippets: {result.snippet_file}")
        print(f"State: {result.state_file}")
        if args.mode == "apply":
            print(f"Env: {result.env_file}")
        return 0

    if args.command == "skip":
        components = _resolve_components(args.component_ids)
        path = mark_skipped(workspace, components, args.reason)
        print(f"Updated: {path}")
        return 0

    if args.command == "state":
        payload = serialize_state(workspace)
        if args.format == "json":
            print(payload)
            return 0
        state = json.loads(payload)
        print(f"State file: {workspace / '.agent-powerpack' / 'state.json'}")
        for component_id, record in state["components"].items():
            print(f"- {component_id}: {record['status']} ({record.get('agent', 'n/a')})")
        return 0

    if args.command == "doctor":
        components = _resolve_components(args.component_ids)
        issues = doctor(workspace, components)
        if issues:
            for issue in issues:
                print(f"ISSUE: {issue}")
            return 1
        print("OK: all selected components have records and required env vars.")
        return 0

    if args.command == "reconfigure":
        components = _resolve_components(args.component_ids)
        if not args.component_ids:
            components = prompt_for_selection(components)
        result = apply_installation(workspace, args.agent, components, args.mode)
        print(f"Reconfigured: {', '.join(result.selected)}")
        print(f"State: {result.state_file}")
        return 0

    parser.error("unhandled command")
    return 2
