# Software Factory for OpenCode (free models)

![Software Factory for OpenCode overview](docs/images/factory-overview.svg)
*The factory at a glance: `/factory <feature>` or `/factory next` enters the OpenCode orchestrator, which runs spec, build, four parallel reviews and approval in its own git worktree per job, then merges to `main` or hands the job to a human.*

Port of `software-factory-claude-code` from zazencodes/zazencodes-season-3.

New to the factory? Follow the step-by-step [beginner guide](docs/beginner-guide.md)
to use it in any repository.

## How it works
```
feature -> spec-writer -> builder -> [security, ux, ui, code] -> wait for all
  any CHANGES: resume builder (max 2 times)
  all PASS: approver -> APPROVE: merge to main / ESCALATE: needs-human
```
Each job runs in its own git worktree (`../<repo>-factory/<job-id>/`) on a
`factory/<job-id>` branch. Job state and reviews live in `factory/jobs/<job-id>/`.

1. **Spec** — `spec-writer` reads `AGENTS.md` (or `CLAUDE.md`) and the code, then writes `spec.md` with context, requirements, testable acceptance criteria, out-of-scope notes and assumptions.
2. **Build** — `builder` works only in the job worktree, implements the spec, tests every acceptance criterion, runs the repo validation commands, commits on `factory/<job-id>` and writes `build.md` starting with `STATUS: READY` or `STATUS: BLOCKED`.
3. **Review** — `reviewer-security`, `reviewer-ux`, `reviewer-ui` and `reviewer-code` run in parallel and each writes one `round-N/review-*.md` starting with `VERDICT: PASS` or `VERDICT: CHANGES`. A round is done only when all four files exist. Any `CHANGES` resumes the same builder via `builder_task_id`; after 2 resumes (3 rounds max) the job goes to `needs-human`.
4. **Approve** — after all four pass, `approver` checks the spec evidence, all final reviews and merge conflicts, then writes `decision.md` starting with `APPROVE` or `ESCALATE`.
5. **Merge / needs-human** — `APPROVE` merges the branch into `main` when the main checkout is clean (`git merge --no-ff factory/<job-id>`), removes the worktree and branch, and never pushes. `ESCALATE` or `BLOCKED` keeps the branch and worktree for a human.

### Job lifecycle & state
Stages in `job.json`: `spec` (includes worktree setup), `build`, `review`, `approve`, `merged`, `needs-human`.

```json
{ "id": "003-rate-limiting", "feature": "Rate limit the signup form",
  "branch": "factory/003-rate-limiting",
  "worktree": "/Users/you/code/my-app-factory/003-rate-limiting",
  "stage": "review", "round": 2, "builder_task_id": "ses_abc123",
  "reviews": { "security": "CHANGES", "ux": "PASS", "ui": "pending", "code": "PASS" } }
```

| Path | Purpose |
|---|---|
| `factory/jobs/<job-id>/job.json` | Orchestrator-owned state: stage, round, `builder_task_id`, current-round verdicts |
| `factory/jobs/<job-id>/spec.md` | `spec-writer` output: requirements and acceptance criteria |
| `factory/jobs/<job-id>/build.md` | `builder` output: `STATUS`, evidence, validation, round log |
| `factory/jobs/<job-id>/round-N/review-{security,ux,ui,code}.md` | One review per lens per round |
| `factory/jobs/<job-id>/decision.md` | `approver` output: `APPROVE` or `ESCALATE` with reasons |
| `factory/jobs/<job-id>/rework-<k>.md` | Human rework note; `/factory rework` starts a fresh builder and resets `MAX_RESUMES` |
| `../<repo>-factory/<job-id>/` | Worktree on `factory/<job-id>`; agents never edit the main checkout except job files |
| `factory/backlog.md` | Queue for `/factory next`; `/factory next` claims the first unchecked item |

Job folders under `factory/jobs/` are runtime state and ignored by git (the three example jobs are explicit `.gitignore` exceptions).

## Review lenses
| Lens | Looks for | Also does |
|---|---|---|
| `reviewer-security` | Access control, input validation, XSS, data exposure, payments/identity, abuse/rate limits, secrets, new dependencies | Checks previous round findings were fixed |
| `reviewer-ux` | Flows, loading/empty/error states, roles, copy, accessibility, mobile width | Looks at pages with `agent-browser` session `<job-id>-ux` |
| `reviewer-ui` | Existing tokens/components, styling system, alignment, hierarchy, phone overflow, contrast | Screenshots desktop and phone with session `<job-id>-ui` |
| `reviewer-code` | Correctness, edge cases, simplicity, reuse, repo conventions, docs, commits | Runs `AGENTS.md` tests/build/lint and records results |

Every reviewer reads `AGENTS.md`, `spec.md`, `build.md`, the branch diff, and its own previous-round review from round 2 onward.

## Gates, permissions & safety limits
- **Builder gates**: confirm the branch; test every acceptance criterion; run the repo validation commands from `AGENTS.md`; lint only changed files (never repo-wide `--fix`); record evidence in `build.md`; stage explicit paths and leave the tree clean.
- **Approver gates**: every acceptance criterion has convincing evidence (spot-check at least one yourself); all four final reviews are `PASS` with no real problems in Notes; `git merge-tree --write-tree main <branch>` reports no conflicts.
- **Always escalate**: money, access or identity (payments, auth, permissions, database/storage security rules); deploy, CI or hosting config or build scripts; schema migrations, email, production data or new dependencies; product/business decisions such as pricing or public copy.
- **Permissions** (from `.opencode/agents/*.md`): shell commands are allowed except `git push*`; the orchestrator edits only `factory/jobs/*` and `factory/backlog.md`; spec/reviewers/approver edit only `factory/jobs/*`; builder edits code in its worktree; external directories are allowed only under `*-factory/*`; only the orchestrator can spawn subagents (`task` is denied on every worker).
- **No OS or network sandbox**: this is a small OpenCode agent loop, not a container sandbox. Agents run shell commands with your user permissions. Keep secrets out of the repo and read `decision.md` and the diff before trusting an auto-merge.
- **Free models are weaker than Opus**: read `decision.md` and the diff before trusting auto-merge. To always merge by hand, make the approver always `ESCALATE`.

## Files
| Path | Purpose |
|---|---|
| `.opencode/agents/factory.md` | Orchestrator |
| `.opencode/agents/*.md` | Spec writer, builder, 4 reviewers, approver, plus 72 converted ECC subagents |
| `.opencode/commands/factory.md` | `/factory` command |
| `.opencode/commands/*.md` | 105 converted ECC slash commands (`/plan`, `/tdd`, `/code-review`, …) |
| `.opencode/skills/*/SKILL.md` | 329 converted ECC skills (11 advertised, 318 loadable by ID) |
| `.opencode/rules/`, `.opencode/instructions/` | Converted ECC rules (reference) and globally loaded instructions |
| `.opencode/plugins/`, `.opencode/tools/` | Converted ECC OpenCode hooks plugin and custom tools (run `npm install` in `.opencode`) |
| `.opencode/ECC-LICENSE` | Upstream ECC MIT license notice |
| `opencode.json` | Model for each agent, ECC instructions entry, MCP servers |
| `AGENTS.md` | Your project's commands (template, fill in) |
| `factory/` | Backlog, dashboard, example jobs, job folders, `doctor.py`, `convert_ecc.py` |
| `factory/doctor.py` | Validates files, `opencode.json`, factory wiring, ECC catalog and example jobs |
| `docs/images/factory-overview.svg` | Workflow overview embedded above |
| `docs/beginner-guide.md` | Step-by-step guide for using the factory in any repo |
| `docs/rea-tools.md` | Reference for the 229 REA MCP tools, prompt recipes and troubleshooting |
| `docs/mcp-servers.md` | What each wired MCP server does, auth needs and how to disable it |
| `docs/ecc.md` | Converted affaan-m/ECC catalog, what is where, conversion mapping and how to regenerate |
| `BUILD_PROMPT.md` | Original prompt that built the factory (reference only) |

## Test status
Dry run on OpenCode 1.19.6 with a scripted fake model passed: parallel reviews,
one builder rework, merge. Not yet run with the real free models.

## Setup
1. `npm i -g opencode-ai`
2. Copy everything here (including `.opencode/`) into your git repo root. If you
   already have AGENTS.md, opencode.json or .gitignore, merge them by hand.
3. Run `npm install --prefix .opencode` once for the ECC hooks/tools
   dependencies (`@opencode-ai/plugin` and `zod`). `node_modules` is ignored.
4. Delete the three example jobs in `factory/jobs/` and reset
   `factory/backlog.md` for your own features (example jobs stay tracked via
   `.gitignore` exceptions).
5. Fill in `AGENTS.md` with your real commands.
6. Optional, for UI/UX review: `npm i -g agent-browser && agent-browser install`
7. Commit on `main` (the factory branches from `main`).
8. Run `python3 factory/doctor.py` to check the setup, then `opencode` and `/factory <feature>`.

## Commands
    /factory <feature>
    /factory next
    /factory approve <job-id>
    /factory rework <job-id> <note>

`/factory next` claims the first unchecked item in `factory/backlog.md`.
`/factory approve <job-id>` merges a `needs-human` job when the main checkout is clean.
`/factory rework <job-id> <note>` writes `rework-<k>.md` and resumes with a fresh builder.

## Dashboard
    cd factory && python3 -m http.server
Open http://localhost:8000/dashboard.html

Three example jobs are included so the board is not empty (001 and 002 are
web-app changes, 003 is a REA APK audit); delete them before
using the factory for real. `BUILD_PROMPT.md` is the original prompt kept for
reference (Claude Code syntax); ignore it when copying this folder.

The dashboard polls `factory/jobs/*/job.json` every two seconds, shows jobs as
cards per stage with round review chips, and opens each job's markdown files.

## Parallel jobs
Every job gets its own git worktree and branch, so several OpenCode sessions can
run `/factory` at once. Job state is per-folder (`factory/jobs/<job-id>/`), and
each job gets its own dev server ports (`5100 + 10n` builder, `5101 + 10n` UX,
`5102 + 10n` UI) and `agent-browser` sessions (`<job-id>-builder`, `<job-id>-ux`,
`<job-id>-ui`). Only the final merge touches the main checkout.

## REA tools (MCP)
The repo wires the REA reverse-engineering MCP server (`rea-agents@6.8.0`):

- `opencode.json` → `mcp.rea`: local server `npx -y rea-agents@6.8.0 mcp` (the first run downloads the package with `npx`).
- All 8 agents allow its tools with `"rea_*": allow` in their frontmatter. Tools are named `rea_<tool>` (in Code Mode: `tools.rea.<tool>()`).
- Full reference for all 229 tools, grouped by area: [docs/rea-tools.md](docs/rea-tools.md).

| Area | Example tools | Use for |
|---|---|---|
| Session & evidence | `open_binary`, `binary_session`, `close_binary`, `get_evidence_bundle`, `record_unknown` | Open a local artifact, retain/inspect Evidence, track residual unknowns |
| Binary analysis | `binary_overview`, `list_procedures`, `analyze_function`, `procedure_pseudo_code`, `xrefs`, `search_strings`, `trace_call_path` | Static analysis via Hopper, Ghidra or Rizin providers |
| Format parsers | `inspect_macho`, `inspect_managed_artifact`, `inspect_pe_imports`, `inspect_elf_notes`, `inspect_go_binary`, `inspect_python_pyc`, `inspect_wasm_artifact`, `inspect_sqlite_database`, `inspect_model_artifact` | Parse local binaries, bundles, archives, crashes and databases without executing them |
| Web, Electron & JS | `list_browser_targets`, `inspect_web_page`, `analyze_web_bundle`, `analyze_javascript_application`, `compare_web_captures`, `inspect_web_network_capture` | Passive CDP inspection, bundle/route graphs, version and capture comparison |
| Native UI & dynamic debug | `observe_native_ui`, `start_frida_session`, `start_gdb_session`, `start_rizin_debug_session`, `cutter_command` | Observe running apps and drive debugger/Frida sessions (process-mutating) |
| Android, APK & ADB | `list_adb_devices`, `inspect_adb_device`, `list_adb_packages`, `inspect_android_package`, `decode_android_resources`, `open_jeb_project` | Device inspection, APK/JEB analysis, Android resources |
| Packet capture & signals | `inspect_packet_capture`, `inspect_packet_fields`, `inspect_signal_decoders`, `decode_signal_recording` | Inspect local pcap and logic-analyzer recordings |
| Comparison & reconstruction | `compare_functions`, `compare_artifacts`, `compare_process_captures`, `find_changed_behavior`, `verify_reconstruction`, `correlate_static_and_runtime` | Diff artifacts/functions/captures and evaluate reconstruction claims |

Agent notes:
- Open an artifact with `open_binary`, work through the tools, then release the provider with `close_binary`; one-shot `inspect_*` tools need no session.
- Prefer static `inspect_*` tools over launching targets. Frida, GDB, Rizin debugger, `observe_native_ui`/`capture_native_ui_scenario`, and mutating ADB tools run against live processes/devices.
- Keep the `evidence_id` from REA results and carry `confidence`, `authority`, `limitations` and unknowns into findings; never claim more than the Evidence shows.
- REA never installs external tools. Providers and helpers are BYO through `PATH` or env vars (for example `REA_ADB_PATH`, `REA_APKTOOL_COMMAND`, `REA_TSHARK_COMMAND`, `REA_CAPINFOS_COMMAND`): Hopper/Ghidra/Rizin/Cutter, Frida, GDB, JEB, adb, apktool, TShark, binwalk, unblob, sigrok-cli, objdump, WABT and Wakaru. Missing tools are reported as explicit limitations.
- Like the rest of the factory, these tools run with your user permissions and can read local files and drive local processes/devices.
- Check with `opencode mcp list` (look for `rea` connected) and `python3 factory/doctor.py`. To turn it off, remove `mcp.rea` (or set `"enabled": false`) and drop `"rea_*": allow` from the agent files.

## Other MCP servers
`opencode.json` also wires the MCP servers from the author's setup for every
factory agent: `context7` (library docs), `playwright` (browser automation),
`github`, `repomix` (repo packing), `graphify` (code graph), `dembrandt`
(design tokens), `awwwards` (design references), `supabase` and `neon`
(database projects). Each agent allows them with `"<server>_*": allow`.

- Details, auth/env vars and how to turn one off: [docs/mcp-servers.md](docs/mcp-servers.md).
- `github` and `graphify` expect their launcher on `PATH`; `neon` reads
  `NEON_API_KEY` (the token is never stored in the repo); `supabase` is scoped
  to the URL's project ref — edit it for your project.
- MCP servers add context to every model call. If a free model hits limits or
  the factory feels slow, remove the servers you do not use.
- Check with `opencode mcp list` or `python3 factory/doctor.py`.

## ECC catalog (converted)

This repo also includes [affaan-m/ECC](https://github.com/affaan-m/ECC)'s full
catalog converted to OpenCode format under `.opencode/` by
`factory/convert_ecc.py`:

- 72 ECC subagents (`planner`, `architect`, `code-reviewer`,
  `security-reviewer`, `e2e-runner`, `tdd-guide`, language reviewers and
  resolvers, …) and 105 slash commands (`/plan`, `/tdd`, `/code-review`,
  `/security`, `/build-fix`, `/orchestrate`, `/security-scan`, …) with no name
  collisions against the 8 factory agents or `/factory`. Claude model aliases
  are mapped: `sonnet`/`opus` → `opencode/deepseek-v4.1-flash-free`,
  `haiku` → `opencode/hy4-flash-free`.
- 329 skills (11 curated skills auto-advertised; the other 318 are loadable by
  ID with `@<skill-id>`), 122 rule files in `.opencode/rules/`
  (`common/*.md` and `typescript/*.md` auto-loaded via `opencode.json`;
  other languages are reference-only), and ECC instructions loaded via
  `opencode.json`.
- ECC's CLI runtime vendored under `.opencode/scripts/` with root metadata
  (`manifests/`, `schemas/`, `contexts/`, `hooks/`, `.claude-plugin/`) and
  dependencies (`@iarna/toml`, `ajv`, `js-yaml`, `sql.js`, `zod`). Command
  bodies are adapted to the local runtime (project artifacts under
  `.opencode/`, `CLAUDE.md` → `AGENTS.md`, `.opencode/scripts/...`).
- ECC hooks plugin and custom tools under `.opencode/plugins/` and
  `.opencode/tools/` (run `npm install --prefix .opencode` once).
- `.opencode/ecc-manifest.json` records ECC `2.2.3` (`88e768f`), counts, model
  mapping and runtime dependency versions. Details, AgentShield audit setup,
  regeneration and removal steps: [docs/ecc.md](docs/ecc.md).

## Security audit (AgentShield)

`/security-scan` runs [AgentShield](https://github.com/affaan-m/agentshield)
against this project's OpenCode and ECC surfaces. Use a reviewed pinned
release, never an unversioned one-shot download:

```bash
npm install --save-dev ecc-agentshield@1.6.0   # npm package; bin is `agentshield`
./node_modules/.bin/agentshield --version
/security-scan . --format markdown --min-severity medium
```

Record the package version, source repo and lockfile/integrity hash in the
audit handoff. Exact provenance, CI snippet and pinned one-off fallback:
[docs/ecc.md](docs/ecc.md#agentshield-security-audit).

## Check your setup
    python3 factory/doctor.py

Checks required files, `opencode.json` models, instructions/rules and all 10
MCP servers, the 8 factory agent files and frontmatter permissions, the
`/factory` command, the converted ECC catalog (80 agents, 106 commands, 329
skills, 122 rules, adapted command references, mapped agent models, vendored
runtime scripts/metadata, `ecc-manifest.json` counts/version/commit, hooks/tools
and dependencies), the README diagram and example `job.json` files, then runs
`opencode mcp list` and reports each wired server's connection state. It warns
(but does not fail) if `AGENTS.md` still has the template placeholder,
`agent-browser` is missing, `npm install --prefix .opencode` has not been run,
or an optional MCP server needs auth/setup.

Converter/doctor tests live in `factory/tests/`:

```bash
python3 -m pytest -q factory/tests
```

## Claude Code -> OpenCode
| Claude Code | OpenCode |
|---|---|
| `.claude/skills/factory/SKILL.md` | `.opencode/agents/factory.md` + `.opencode/commands/factory.md` |
| `.claude/agents/*.md` | `.opencode/agents/*.md` |
| `tools:` | `permission:` |
| `model: opus / sonnet` | `opencode.json` |
| `SendMessage` to resume builder | `task` with saved `task_id` |
| `CLAUDE.md` | `AGENTS.md` |

## Models (change in opencode.json)
| Agent | Model |
|---|---|
| orchestrator, spec, builder, security, UI, approver | DeepSeek V4.1 Flash Free |
| UX, code | Hy4 Flash Free |

- Free models are time-limited and rotate. Run `/models` or `opencode models opencode` and swap ids when one disappears.
- Both were listed as zero-retention, no training (opencode.ai/docs/zen, Dec 2026). Recheck for any replacement.
- Free limits are unpublished. If you hit them, wait, or tell the orchestrator to run reviewers one at a time.

## Prior art and references
These projects were reviewed for workflow, gate and safety ideas; this repo stays
a small markdown-and-agent port, not a full control plane.

- [zazencodes/zazencodes-season-3 `software-factory-claude-code`](https://github.com/zazencodes/zazencodes-season-3/tree/main/src/software-factory-claude-code) — original Claude Code factory this repo ports.
- [agentrail-co/software-factory](https://github.com/agentrail-co/software-factory) — control-plane ideas, rule-of-two security, offline gates, exact-commit approvals.
- [disler/super-simple-software-factory](https://github.com/disler/super-simple-software-factory) — code-owned sequencing and gates, bounded agent phases, SQLite traces.
- [coleam00/ai-software-factory](https://github.com/coleam00/ai-software-factory) — policy/rules files, ledger, runtime host and self-check tooling.
- [vercel-labs/eve-software-factory-template](https://github.com/vercel-labs/eve-software-factory-template) — intake channels, triage/implementer split, approvals, artifacts and memory.
- [AlexPEClub/software-factory](https://github.com/AlexPEClub/software-factory) — issue-driven runner, per-job containers, playbook plus architecture/build/QA workflow, previews and metrics.
- [piomin/ai-software-factory](https://github.com/piomin/ai-software-factory) — self-hosted OpenCode factory, Tekton/OpenShift, sandbox policy and the reference `factory-overview.svg` style.
- [affaan-m/ECC](https://github.com/affaan-m/ECC) — agent harness optimization system with skills, agents, hooks, rules, memory and security scanning for OpenCode and other harnesses; its catalog is converted into `.opencode/` here, see [docs/ecc.md](docs/ecc.md).

## Contributors
- [JackByteBack](https://github.com/JackByteBack) — ported the factory to OpenCode and maintains this repo
- [Claude](https://github.com/claude) (Anthropic) — original Claude Code factory workflow, ported here
- [OpenCode](https://opencode.ai) — agent runtime, CLI and free-model orchestration

## License
GPL-3.0, same as the source repo (see LICENSE). Modified in Dec 2026: converted from Claude Code to OpenCode.

Built with OpenCode and Claude.
