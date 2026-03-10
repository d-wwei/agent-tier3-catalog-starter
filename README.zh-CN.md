# agent-tier3-catalog-starter

一个轻量、独立、可安装的 skill / starter，专门用于管理 catalog-only 的 Tier 3 MCP 与 skill。

它只做四件事：

- 推荐组件
- 选择组件
- 安装引导
- 自管记录

它明确不做：

- memory system
- IM bridge
- 多平台主 bootstrap
- 第三方生命周期的重托管

默认哲学：

`推荐 + 选择 + 安装引导 + 自管记录`

## 产品定位

这是一个给 Claude Code / Codex / Gemini agent 用的专用工具仓库。

它的职责边界非常单一：帮助 agent 管理一批 catalog-only 的 Tier 3 MCP / skill，保持低耦合、可扩展、易维护。

## 当前 Catalog 范围

基础设施：

- 飞书官方 MCP
- GitHub MCP

Agent 增强：

- Vercel agent-browser
- Sequential Thinking
- OpenMemory (Mem0)
- Tavily MCP
- Exa MCP
- Firecrawl MCP
- Jina Reader

金融：

- Anthropic financial-services-plugins

## 仓库结构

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

## 安装

在仓库根目录执行：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

然后运行：

```bash
tier3-catalog --help
```

## 核心命令

列出推荐组件：

```bash
tier3-catalog catalog list
```

查看组件说明：

```bash
tier3-catalog catalog show github-mcp
```

生成安装计划：

```bash
tier3-catalog --workspace /path/to/project install github-mcp tavily-mcp --agent codex --mode plan
```

执行安装引导并写入记录：

```bash
tier3-catalog --workspace /path/to/project install github-mcp tavily-mcp --agent codex --mode apply
```

记录跳过：

```bash
tier3-catalog --workspace /path/to/project skip feishu-mcp --reason "Not needed for this workspace"
```

体检：

```bash
tier3-catalog --workspace /path/to/project doctor github-mcp tavily-mcp
```

重新配置：

```bash
tier3-catalog --workspace /path/to/project reconfigure github-mcp --agent codex --mode apply
```

## 工作区输出

CLI 会在目标工作区写入：

```text
.tier3-catalog/
├── .env.local
├── state.json
└── generated/
    ├── install-plan.md
    └── <agent>-snippets.md
```

说明：

- `.env.local` 只会在 `apply` 模式下生成
- 生成的 snippets 是可复制配置引导，不是暗箱托管
- `guided` 组件默认仍然是 self-managed

## 状态语义

- `planned`：已选中并生成计划
- `installed`：已完成 snippet 型落地
- `self-managed`：已纳入管理并完成引导，真实生命周期仍由用户或外部环境负责
- `skipped`：当前工作区明确跳过

## 为什么单独做这个仓库

主 starter 不应该持续膨胀。Tier 3 MCP / skill catalog 这个问题适合单独拆成一个轻量仓库，让 agent 把它当成“专用安装目录工具”来使用。

## 开发

运行测试：

```bash
PYTHONPATH=src python3 -m pytest -q
```
