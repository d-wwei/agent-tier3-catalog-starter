# agent-tier3-catalog-starter

Lightweight installable skill / starter for catalog-only Tier 3 MCPs and skills.

This repository is intentionally narrow:

- Recommends a curated Tier 3 catalog
- Lets an agent list, explain, select, plan, and apply setup artifacts
- Prompts for required API keys when running interactively
- Records component state as `planned`, `installed`, `self-managed`, or `skipped`
- Stays decoupled from memory systems, IM bridges, and multi-platform bootstrap stacks

## Positioning

`agent-tier3-catalog-starter` is a dedicated catalog manager for Claude Code, Codex, and Gemini agents.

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
agent-tier3-catalog-starter/
├── SKILL.md
├── agents/openai.yaml
├── README.md
├── README.zh-CN.md
├── catalog/components/
├── src/agent_tier3_catalog_starter/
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
tier3-catalog --help
```

## Usage

List recommended components:

```bash
tier3-catalog catalog list
```

Show one component:

```bash
tier3-catalog catalog show github-mcp
```

Generate a workspace-scoped installation plan:

```bash
tier3-catalog --workspace /path/to/project install github-mcp tavily-mcp --agent codex --mode plan
```

Apply setup artifacts and record state:

```bash
tier3-catalog --workspace /path/to/project install github-mcp tavily-mcp --agent codex --mode apply
```

Record skipped components:

```bash
tier3-catalog --workspace /path/to/project skip feishu-mcp --reason "Not needed for this workspace"
```

Check records and missing env vars:

```bash
tier3-catalog --workspace /path/to/project doctor github-mcp tavily-mcp
```

Re-run setup:

```bash
tier3-catalog --workspace /path/to/project reconfigure github-mcp --agent codex --mode apply
```

## Workspace Outputs

The CLI writes lightweight records into the target workspace:

```text
.tier3-catalog/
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

Main companion starters tend to accumulate too many responsibilities. This repository keeps the Tier 3 MCP / skill catalog concern isolated so the agent can use it as a dedicated tool.

## Development

Run tests:

```bash
PYTHONPATH=src python3 -m pytest -q
```
