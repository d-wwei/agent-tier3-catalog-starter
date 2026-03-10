from pathlib import Path

from agent_powerpack.cli import main


def test_catalog_list_json(capsys):
    exit_code = main(["catalog", "list", "--format", "json"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "github-mcp" in captured.out


def test_plan_install(tmp_path: Path):
    exit_code = main(
        [
            "--workspace",
            str(tmp_path),
            "install",
            "github-mcp",
            "--mode",
            "plan",
            "--agent",
            "codex",
        ]
    )
    assert exit_code == 0
    assert (tmp_path / ".agent-powerpack" / "generated" / "install-plan.md").exists()
