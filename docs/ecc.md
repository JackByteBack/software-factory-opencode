# ECC (affaan-m/ECC) catalog

[affaan-m/ECC](https://github.com/affaan-m/ECC) is an MIT-licensed agent harness
optimization system. This repo vendors ECC's catalog **and CLI runtime**
converted to OpenCode format under `.opencode/`, generated from ECC `2.2.3`
(`88e768f`) by `factory/convert_ecc.py`. The factory's 8 agents in
`.opencode/agents/` (`factory`, `spec-writer`, `builder`, the four reviewers and
`approver`) remain the orchestration source of truth; ECC's subagents, commands,
skills, rules, instructions, hooks, tools and scripts sit alongside them with no
agent or command name collisions.

## What is included

| ECC asset | Where | Count / behavior |
|---|---|---|
| Subagents | `.opencode/agents/<name>.md` | 72 subagents (`planner`, `architect`, `code-reviewer`, `security-reviewer`, `e2e-runner`, language reviewers/resolvers, `tdd-guide`, …) plus the 8 factory agents (80 total). All ECC agents are `mode: subagent`; Claude model aliases are mapped (see below). |
| Commands | `.opencode/commands/<name>.md` | 105 slash commands (`/plan`, `/tdd`, `/code-review`, `/security`, `/build-fix`, `/e2e`, `/orchestrate`, `/security-scan`, language review/build/test commands, …) plus `/factory` (106 total). Command bodies are adapted to the vendored runtime. |
| Skills | `.opencode/skills/<id>/SKILL.md` | 329 skills. Only ECC's 11 curated skills are advertised to the model: `api-design`, `backend-patterns`, `coding-standards`, `e2e-testing`, `eval-harness`, `frontend-patterns`, `frontend-slides`, `security-review`, `strategic-compact`, `tdd-workflow`, `verification-loop`. The other 318 set `disable-model-invocation: true` (hidden from the model list, still loadable by ID with `@<skill-id>` or the `skill` tool). |
| Instructions | `.opencode/instructions/INSTRUCTIONS.md` | ECC's core rules, loaded in every session via `instructions` in `opencode.json`. |
| Rules | `.opencode/rules/<language>/*.md` | 122 rule files. `common/*.md` and `typescript/*.md` are auto-loaded via globs in `opencode.json` `instructions`; other language folders stay reference-only (read the folder you need). |
| CLI runtime | `.opencode/scripts/` | 429 files from ECC `scripts/` plus `scripts/package.json` (`type: commonjs`, since `.opencode/package.json` is `type: module` for the plugin). `.opencode` is the detected ECC root, so the hooks plugin exports `CLAUDE_PLUGIN_ROOT=<repo>/.opencode` to shell commands. |
| Root metadata | `.opencode/manifests/`, `schemas/`, `contexts/`, `hooks/`, `.claude-plugin/` | Metadata the vendored scripts read relative to the ECC root (install plans, schemas, hook registry, plugin catalog). |
| Manifest | `.opencode/ecc-manifest.json` | Version manifest only (ECC `2.2.3`, commit `88e768f`, counts, model aliases, runtime dependency versions). `factory/doctor.py` checks it against the actual catalog. |
| Hooks/plugin | `.opencode/plugins/ecc-hooks.ts`, `.opencode/plugins/lib/`, `.opencode/plugins/index.ts` | OpenCode plugin auto-discovered from `.opencode/plugins/`; `index.ts` is an inert stub that prevents duplicate plugin IDs. `opencode plugin list` shows `ecc-hooks` and `ecc-hooks-entry`. |
| Custom tools | `.opencode/tools/*.ts` | `run-tests`, `check-coverage`, `security-audit`, `format-code`, `lint-check`, `git-summary`, `changed-files`, `dependency-analyzer`. |
| Dependencies | `.opencode/package.json`, `.opencode/package-lock.json`, `.opencode/tsconfig.json`, `.opencode/node_modules/` | Hooks/tools use `@opencode-ai/plugin` and `zod`; the CLI runtime also uses `@iarna/toml 2.2.5`, `ajv 8.20.0`, `js-yaml 5.5.0`, and `sql.js 1.16.0`. Run `npm install --prefix .opencode` once after checkout (`node_modules` is ignored by git). |
| License | `.opencode/ECC-LICENSE` | Upstream MIT license and copyright notice. |

`opencode.json` has no `plugin`/`plugins` entry for ECC: the published
`ecc-universal` npm plugin is not used because its peer dependency resolution
fails in OpenCode 2.6.7; the local source in `.opencode/plugins/` is loaded
directly.

## Conversion mapping

| ECC Claude Code source | OpenCode result |
|---|---|
| `.claude/agents/*.md` (`name`, `description`, `tools`, `model: opus/sonnet/haiku`) | `.opencode/agents/<name>.md`: `description`, `mode: subagent`, a `permission:` map derived from `tools:` (`Read`→`read`, `Bash`→`bash`, `Write/Edit`→`edit`, etc.; `mcp__server__*`→`"server_*": allow`), and mapped `model:`. |
| `.claude/commands/*.md` + ECC `.opencode/commands/*.md` | `.opencode/commands/<name>.md`: keeps `description`, maps `agent: ecc:<name>` to `<name>` only when that agent exists, maps `subtask: true` to `subagent: true`, keeps `$ARGUMENTS`. Drops Claude-only `argument-hint`, `name`, `command`, `allowed-tools`, `model`, `disable-model-invocation`. Unknown agent `build` is omitted, so `/eval` and `/verify` run in the current agent. |
| Command bodies | `CLAUDE.md` → `AGENTS.md`; project `.claude/` artifacts → `.opencode/`; legacy inline `ECC_ROOT`/`_r` resolvers → `ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"` / `process.env.CLAUDE_PLUGIN_ROOT || '.opencode'`; script references → `.opencode/scripts/...`; `ecc loop-status`/`ecc-plan-canvas`/`ecc-ui-canvas` and `npx --package ecc-universal` → local `node .opencode/scripts/...`; `/security-scan` uses the reviewed AgentShield install/pinned release. Home-level runtime data (`~/.claude/...`) is left as ECC's default. |
| `.claude/skills/*/SKILL.md` | `.opencode/skills/<id>/`: full directory copied; non-curated skills get `disable-model-invocation: true`. `security-scan` guidance is adapted to OpenCode surfaces and the pinned AgentShield package. |
| `.claude/rules/*` | `.opencode/rules/`: copied; `common/` and `typescript/` auto-loaded in `opencode.json`. |
| ECC `.opencode/instructions/INSTRUCTIONS.md` | `.opencode/instructions/INSTRUCTIONS.md` (adds a short note about the converted catalog) and listed in `opencode.json` `instructions`. |
| ECC `scripts/`, metadata dirs, `.opencode/plugins/`, `.opencode/tools/`, package files | Copied to `.opencode/`; project-local paths in Hookify and package-manager helpers are patched to `.opencode/`; run `npm install --prefix .opencode`. |

Repo-relative catalog references such as `skills/<id>/SKILL.md`,
`agents/<name>.md` and `commands/<name>.md` are rewritten to `.opencode/...`
when the target exists, and `~/.claude/skills/` becomes
`~/.config/opencode/skills/`.

### Model mapping

ECC Claude model aliases map to the two models configured in this repo:

| ECC alias | OpenCode model |
|---|---|
| `sonnet`, `opus` | `opencode/deepseek-v4.1-flash-free` |
| `haiku` | `opencode/hy4-flash-free` |

The same mapping is recorded in `.opencode/ecc-manifest.json`. Override any
individual agent by editing its `model:` or the `agent` block in `opencode.json`.

### Runtime layout

- The ECC plugin in `.opencode/plugins/` detects `.opencode` as the ECC root
  (it contains `scripts/lib/utils.js`, `scripts/hooks/skill-run-tracker.js` and
  `scripts/lib/resolve-ecc-root.js`) and exports `CLAUDE_PLUGIN_ROOT` to Bash
  sessions. Commands also fall back to `.opencode` when run outside the plugin.
- Vendored scripts are CommonJS. `.opencode/scripts/package.json` sets
  `{"type": "commonjs"}` so they still load under `.opencode/package.json`'s
  `type: module`.
- ECC's default persistence (`~/.claude/session-data`, `~/.claude/metrics`,
  `~/.claude/loops`, `~/.local/share/ecc-homunculus`) still follows ECC's own
  runtime defaults. Set `ECC_AGENT_DATA_HOME` (and related `ECC_*`/`CLAUDE_CONFIG_DIR`
  variables) if you want that state kept elsewhere. Project-local artifacts
  created by commands (plans, previews, hookify rules, package-manager config,
  etc.) use `.opencode/`.

## AgentShield security audit

AgentShield audits agent, hook, MCP, permission and secret surfaces, including
OpenCode `opencode.json`, `AGENTS.md`, `.opencode/agents/`, `.opencode/plugins/`,
`.opencode/commands/`, `.opencode/rules/` and ECC hook/script files.

- **Package**: `ecc-agentshield@1.6.0` on npm (binary name `agentshield`, Node.js >= 20)
- **Source**: <https://github.com/affaan-m/agentshield>
- **Release integrity**: npm `dist.integrity`
  `sha512-lpeHG96DtEn7ofq7Iiyvq29piQOwParaiZOdDB206i4ZeCL4yjwT6xN5BSGI4yhCEAN0eO0f9F9hxHLBuRqf/g==`
- **Entry point in this repo**: `/security-scan` command and `security-scan` skill

### Install a reviewed copy

Prefer a version-pinned local (or global) install that you have reviewed, rather
than an unversioned one-shot `npx ecc-agentshield` download:

```bash
# Local dev dependency (pin + lockfile integrity)
npm install --save-dev ecc-agentshield@1.6.0
./node_modules/.bin/agentshield --version

# Or global
npm install -g ecc-agentshield@1.6.0
agentshield --version
```

Before running it, review the release notes/source for the pinned version and
record the package version, source repo and `package-lock.json`/`dist.integrity`
hash in the audit handoff. If you cannot install locally, the command documents
an explicit pinned one-off fallback:

```bash
npx --yes ecc-agentshield@1.6.0 scan --path . --format text --min-severity medium
```

Never run an unpinned `npx ecc-agentshield` in automation.

### Run the audit

```bash
# Via slash command in OpenCode
/security-scan .
/security-scan . --format json --min-severity medium
/security-scan . --format markdown --min-severity high

# Directly with the reviewed local binary
agentshield scan --path . --format markdown --min-severity medium
# Only after reviewing planned edits:
agentshield scan --path . --fix
```

Workflow: scan without `--fix` → separate active runtime findings (secrets,
broad permissions, executable hooks, risky/unpinned MCP servers, untrusted
prompt surfaces) from template/inventory findings → fix critical/high issues or
state the planned edits before `--fix` → re-run and report the before/after
grade → record the AgentShield version, source and integrity plus commands run
in the handoff.

CI gate example:

```yaml
- uses: affaan-m/agentshield@v1
  with:
    path: "."
    min-severity: "medium"
    fail-on-findings: true
```

## Hook controls

The standard hook profile is ECC's default and is used here (no project
override). Adjust per shell or for one command:

```bash
export ECC_HOOK_PROFILE=standard          # minimal | standard | strict
export ECC_DISABLED_HOOKS="pre:bash:tmux-reminder,post:edit:typecheck"
```

## Regenerate / verify / disable

```bash
git clone https://github.com/affaan-m/ECC.git /tmp/ECC
python3 factory/convert_ecc.py /tmp/ECC
npm install --prefix .opencode
python3 -m pytest -q factory/tests
python3 factory/doctor.py
```

The converter rewrites agents, commands, skills, rules, instructions, license,
vendored runtime directories, plugins/tools, package files and the version
manifest. `factory/doctor.py` verifies manifest counts/version/commit, mapped
agent models, adapted command references, runtime files, auto-loaded rule
globs, dependencies and the catalog counts. `factory/tests/` covers the
converter and doctor pass/fail cases.

To remove ECC from a project copy, delete the 72 ECC agent files (keep the 8
factory agents), the 105 ECC commands (keep `commands/factory.md`), and
`.opencode/{skills,rules,instructions,plugins,tools,scripts,manifests,schemas,contexts,hooks,.claude-plugin}`,
plus `.opencode/{package.json,package-lock.json,tsconfig.json,ECC-LICENSE,ecc-manifest.json}`;
remove the `instructions` entries for ECC from `opencode.json` (keep factory
guidance). Optionally remove this doc, `factory/convert_ecc.py` and
`factory/tests/`.

To use upstream ECC standalone instead, install `ecc-universal` from npm or run
OpenCode inside an ECC checkout (`git clone`, `npm install`,
`npm run build:opencode`).

Repo: <https://github.com/affaan-m/ECC> · Website: <https://ecc.tools>
AgentShield: <https://github.com/affaan-m/agentshield>
