---
name: agent-powerpack
description: Lightweight installable skill for recommending, selecting, guiding installation, and recording agent capability powerpacks across Claude Code, Codex, and Gemini. Use it when the user wants a dedicated one-click enhancement catalog for Feishu MCP, GitHub MCP, Vercel agent-browser, Sequential Thinking, OpenMemory/Mem0, Tavily, Exa, Firecrawl, Jina Reader, or Anthropic financial-services-plugins.
---

# Agent Powerpack

Use this skill when the user wants a dedicated tool for one-click agent capability enhancement packs.

## Scope

- Recommend components from the built-in catalog.
- Explain one component's purpose, setup expectations, and env requirements.
- Let the user select one or more components.
- Prompt for required API keys during planning or apply.
- Generate install plan and config snippets.
- Record each component as `planned`, `installed`, `self-managed`, or `skipped`.

## Non-goals

- Do not turn this repository into a memory system.
- Do not include IM bridge workflows.
- Do not become a lifecycle manager for every third-party dependency.

## Working pattern

1. Browse catalog with `agent-powerpack catalog list` or `agent-powerpack catalog show <id>`.
2. Generate a workspace-scoped plan with `agent-powerpack install ... --mode plan`.
3. Materialize env/snippet/state artifacts with `agent-powerpack install ... --mode apply`.
4. Verify with `agent-powerpack doctor`.
5. Re-run with `agent-powerpack reconfigure`.

## Important paths

- Catalog metadata: `catalog/components/*.json`
- CLI entry: `src/agent_powerpack/cli.py`
- Workspace state output: `.agent-powerpack/state.json`
- Workspace secrets: `.agent-powerpack/.env.local`
- Generated snippets: `.agent-powerpack/generated/`
