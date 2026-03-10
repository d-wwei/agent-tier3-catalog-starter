# agent-powerpack

Lightweight installable skill / starter for one-click agent capability powerpacks.

This repository is intentionally narrow:

- Recommends a curated capability powerpack catalog
- Lets an agent list, explain, select, plan, and apply setup artifacts
- Prompts for required API keys when running interactively
- Records component state as `planned`, `installed`, `self-managed`, or `skipped`
- Stays decoupled from memory systems, IM bridges, and multi-platform bootstrap stacks

## Positioning

`agent-powerpack` is a dedicated capability powerpack manager for Claude Code, Codex, and Gemini agents.

It is not:

- a memory framework
- an IM bridge
- a universal bootstrap repo
- a heavy runtime lifecycle manager for third-party tools

Default philosophy:

`recommend + choose + guided install + self-managed record`

## Catalog Scope

Infrastructure:

- Feishu Official MCP
- GitHub MCP

Agent Enhancement:

- Vercel agent-browser
- Sequential Thinking
- OpenMemory (Mem0)
- Tavily MCP
- Exa MCP
- Firecrawl MCP
- Jina Reader

Financial:

- Anthropic financial-services-plugins

## Repository Structure

```text
agent-powerpack/
├── SKILL.md
├── agents/openai.yaml
├── README.md
├── README.zh-CN.md
├── catalog/components/
├── src/agent_powerpack/
│   ├── cli.py
│   ├── catalog.py
│   ├── installer.py
│   └── state.py
└── tests/
```

## Install

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

Then use:

```bash
agent-powerpack --help
```

## Usage

List recommended components:

```bash
agent-powerpack catalog list
```

Show one component:

```bash
agent-powerpack catalog show github-mcp
```

Generate a workspace-scoped installation plan:

```bash
agent-powerpack --workspace /path/to/project install github-mcp tavily-mcp --agent codex --mode plan
```

Apply setup artifacts and record state:

```bash
agent-powerpack --workspace /path/to/project install github-mcp tavily-mcp --agent codex --mode apply
```

Record skipped components:

```bash
agent-powerpack --workspace /path/to/project skip feishu-mcp --reason "Not needed for this workspace"
```

Check records and missing env vars:

```bash
agent-powerpack --workspace /path/to/project doctor github-mcp tavily-mcp
```

Re-run setup:

```bash
agent-powerpack --workspace /path/to/project reconfigure github-mcp --agent codex --mode apply
```

## Workspace Outputs

The CLI writes lightweight records into the target workspace:

```text
.agent-powerpack/
├── .env.local
├── state.json
└── generated/
    ├── install-plan.md
    └── <agent>-snippets.md
```

Notes:

- `.env.local` is created only in `apply` mode.
- Generated snippets are copy-ready guidance, not hidden lifecycle automation.
- Guided components remain self-managed by design.

## Status Semantics

- `planned`: selected and planned, not yet applied
- `installed`: snippet-based setup artifacts applied
- `self-managed`: guided install chosen; actual third-party lifecycle remains external
- `skipped`: explicitly declined for this workspace

## Why This Exists

Main companion starters tend to accumulate too many responsibilities. This repository keeps agent capability powerpacks isolated so the agent can use them as a dedicated enhancement tool.

## Development

Run tests:

```bash
PYTHONPATH=src python3 -m pytest -q
```
