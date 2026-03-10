---
name: agent-tier3-catalog-starter
description: Lightweight installable skill for recommending, selecting, guiding installation, and recording catalog-only Tier 3 MCPs and skills across Claude Code, Codex, and Gemini. Use it when the user wants a dedicated catalog manager for Feishu MCP, GitHub MCP, Vercel agent-browser, Sequential Thinking, OpenMemory/Mem0, Tavily, Exa, Firecrawl, Jina Reader, or Anthropic financial-services-plugins.
---

# Agent Tier 3 Catalog Starter

Use this skill when the user wants a dedicated tool for catalog-only Tier 3 MCPs and skills.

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

1. Browse catalog with `tier3-catalog catalog list` or `tier3-catalog catalog show <id>`.
2. Generate a workspace-scoped plan with `tier3-catalog install ... --mode plan`.
3. Materialize env/snippet/state artifacts with `tier3-catalog install ... --mode apply`.
4. Verify with `tier3-catalog doctor`.
5. Re-run with `tier3-catalog reconfigure`.

## Important paths

- Catalog metadata: `catalog/components/*.json`
- CLI entry: `src/agent_tier3_catalog_starter/cli.py`
- Workspace state output: `.tier3-catalog/state.json`
- Workspace secrets: `.tier3-catalog/.env.local`
- Generated snippets: `.tier3-catalog/generated/`
