# MCP servers wired into the factory

`opencode.json` connects the factory to these MCP servers. Every agent allows
their tools with `"<server>_*": allow` in `.opencode/agents/*.md`, so the tools
are named `rea_<tool>`, `context7_<tool>`, `playwright_<tool>`, and so on
(under Code Mode: `tools.<server>.<tool>()`).

MCP servers add tool definitions to the model's context. If the factory feels
slow or the model hits limits, remove the servers you do not need from
`opencode.json` and drop their `"<server>_*": allow` line from the agent files.

| Server | Transport / command | Use it for | Auth / notes |
|---|---|---|---|
| `rea` | local: `npx -y rea-agents@6.8.0 mcp` | Reverse engineering local binaries, app bundles, APKs, JavaScript/Electron, packet captures and more. 229 tools; see [rea-tools.md](rea-tools.md). | BYO external helpers via `PATH` or `REA_*` env vars; REA never installs them. |
| `context7` | remote: `https://mcp.context7.com/mcp` | Up-to-date library and framework docs before writing code. | No key needed for basic use. |
| `playwright` | local: `npx -y @playwright/mcp@latest` | Browser automation alongside `agent-browser`. | Needs browser binaries (`npx playwright install`). |
| `github` | local: `github-mcp` | Issues, pull requests, repository context. | Install the `github-mcp` launcher on `PATH` and authenticate it (e.g. `GITHUB_TOKEN`). |
| `repomix` | local: `npx -y repomix@latest --mcp` | Pack/analyse a repository or remote repo into one file. | None. |
| `graphify` | local: `graphify-mcp` | Codebase knowledge-graph queries. | Install the `graphify-mcp` launcher on `PATH`; build `graphify-out/` first. |
| `dembrandt` | local: `npx -y dembrandt mcp` | Measure a live page's design tokens, typography, palette and layout. | None. |
| `awwwards` | local: `npx -y awwwards-mcp` | Design reference discovery and page analysis. | None; requests are rate-limited/cached. |
| `supabase` | remote: `https://mcp.supabase.com/mcp?project_ref=...` | Supabase project database/docs/functions/debugging. | Project-scoped URL; OAuth via `/mcps` if it asks. Edit or replace the URL for your project. |
| `neon` | remote: `https://mcp.neon.tech/mcp` | Neon Postgres project, database and branching operations. | Needs `NEON_API_KEY` in the environment (`Authorization: Bearer {env:NEON_API_KEY}`). |

## Check and manage

```bash
opencode mcp list          # connection state for every server
opencode mcp auth <name>   # sign in to an OAuth remote server
python3 factory/doctor.py  # confirms opencode.json + agent permission wiring
```

Inside OpenCode, `/mcps` shows and toggles servers.

## Turn a server off

- Temporarily: set `"enabled": false` on that server in `opencode.json`.
- Permanently: delete its `mcp.<name>` entry and its `"<name>_*": allow` line
  from every file in `.opencode/agents/`.
- One agent only: remove `"<name>_*": allow` from that agent's frontmatter.

`github`, `graphify` and `neon` need local setup (`PATH` launcher or
`NEON_API_KEY`). If they are not available, they show as failed in
`opencode mcp list`; that does not block the rest of the factory.
