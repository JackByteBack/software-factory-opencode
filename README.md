# Software Factory for OpenCode (free models)

Port of `software-factory-claude-code` from zazencodes/zazencodes-season-3.



## How it works
```
feature -> spec-writer -> builder -> [security, ux, ui, code] -> wait for all
  any CHANGES: resume builder (max 2 times)
  all PASS: approver -> APPROVE: merge to main / ESCALATE: needs-human
```
Each job runs in its own git worktree (`../<repo>-factory/<job-id>/`) on a
`factory/<job-id>` branch. Job state and reviews live in `factory/jobs/<job-id>/`.

## Files
| Path | Purpose |
|---|---|
| `.opencode/agents/factory.md` | Orchestrator |
| `.opencode/agents/*.md` | Spec writer, builder, 4 reviewers, approver |
| `.opencode/commands/factory.md` | `/factory` command |
| `opencode.json` | Model for each agent |
| `AGENTS.md` | Your project's commands (template, fill in) |
| `factory/` | Backlog, dashboard, example jobs, job folders |
| `BUILD_PROMPT.md` | Original prompt that built the factory (reference only) |

## Test status
Dry run on OpenCode 1.19.6 with a scripted fake model passed: parallel reviews,
one builder rework, merge. Not yet run with the real free models.

## Setup
1. `npm i -g opencode-ai`
2. Copy everything here (including `.opencode/`) into your git repo root. If you
   already have AGENTS.md, opencode.json or .gitignore, merge them by hand.
3. Delete the two example jobs in `factory/jobs/` and reset
   `factory/backlog.md` for your own features (example jobs stay tracked via
   `.gitignore` exceptions).
4. Fill in `AGENTS.md` with your real commands.
5. Optional, for UI/UX review: `npm i -g agent-browser && agent-browser install`
6. Commit on `main` (the factory branches from `main`).
7. Run `opencode`, then `/factory <feature>`.

## Commands
    /factory <feature>
    /factory next
    /factory approve <job-id>
    /factory rework <job-id> <note>

## Dashboard
    cd factory && python3 -m http.server
Open http://localhost:8000/dashboard.html

Two example jobs are included so the board is not empty; delete them before
using the factory for real. `BUILD_PROMPT.md` is the original prompt kept for
reference (Claude Code syntax); ignore it when copying this folder.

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
| UX, code | Hy4 flash Free |

- Free models are time-limited and rotate. Run `/models` or `opencode models opencode` and swap ids when one disappears.
- Both were listed as zero-retention, no training (opencode.ai/docs/zen, Dec 2026). Recheck for any replacement.
- Free limits are unpublished. If you hit them, wait, or tell the orchestrator to run reviewers one at a time.
- Free models are weaker than Opus. Read `decision.md` and the diff before trusting auto-merge. To always merge by hand, make the approver always ESCALATE.
- Shell commands run without prompts (only `git push` is blocked by pattern). Use it on a repo you can recover.

## License
GPL-3.0, same as the source repo (see LICENSE). Modified in Dec 2026: converted from Claude Code to OpenCode.
