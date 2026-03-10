from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict


STATE_DIRNAME = ".agent-powerpack"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def ensure_workspace_layout(workspace: Path) -> Path:
    state_dir = workspace / STATE_DIRNAME
    (state_dir / "generated").mkdir(parents=True, exist_ok=True)
    return state_dir


def state_path(workspace: Path) -> Path:
    return ensure_workspace_layout(workspace) / "state.json"


def env_path(workspace: Path) -> Path:
    return ensure_workspace_layout(workspace) / ".env.local"


def load_state(workspace: Path) -> Dict:
    path = state_path(workspace)
    if not path.exists():
        return {
            "schema_version": 1,
            "updated_at": utc_now(),
            "components": {},
        }
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(workspace: Path, state: Dict) -> None:
    path = state_path(workspace)
    state["updated_at"] = utc_now()
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
