# Beginner guide: use the factory in any repo

This guide walks you from zero to your first finished job. The factory is
repo-agnostic: it works in a JavaScript, Python, Go, Rust or any other repo as
long as `AGENTS.md` says how to set up, run, test, build and lint your project.

## 1. What you need

- A git repo with a `main` branch and at least one commit.
- [OpenCode](https://opencode.ai): `npm i -g opencode-ai`
- Node or the runtime your project needs.
- Optional, for UX/UI browser reviews: `npm i -g agent-browser && agent-browser install`
- Optional, for reverse-engineering work: the REA MCP server is already in
  `opencode.json` (`npx -y rea-agents@6.8.0 mcp`); it only needs Node/npx and
  downloads on first use. External helpers it can drive (adb, Frida, GDB,
  Rizin, Hopper, Ghidra, JEB, TShark, etc.) are detected from `PATH` or
  `REA_*` env vars and are never installed by REA.

## 2. Copy the factory into your repo

From your project root, copy the factory files from this template repo:

```bash
cp -R /path/to/software-factory-opencode/.opencode .
cp -R /path/to/software-factory-opencode/factory .
cp -R /path/to/software-factory-opencode/docs .
```

Then copy or merge these files by hand (don't overwrite your existing setup):

- `AGENTS.md` — your project instructions (step 3).
- `opencode.json` — agent-to-model mapping. If you already have one, add the
  `agent` entries for `factory`, `spec-writer`, `builder`, `reviewer-security`,
  `reviewer-ux`, `reviewer-ui`, `reviewer-code` and `approver`.
- `.gitignore` — add:

  ```gitignore
  factory/jobs/*
  !factory/jobs/.gitkeep
  ```

- Delete the example jobs in `factory/jobs/` and reset `factory/backlog.md` for
  your own features. If you copied this repo's `.gitignore` with example-job
  exceptions, remove those exception lines too.

The copied `.opencode/` also includes the converted ECC catalog (72 subagents,
105 commands, 329 skills, rules, instructions, hooks, tools and the vendored
CLI runtime under `.opencode/scripts/`). ECC model aliases are mapped to the
repo's models; `common/` and `typescript/` rules are auto-loaded via
`opencode.json`, other language rules are reference-only. Run
`npm install --prefix .opencode` once so the hooks plugin, tools and runtime
scripts can load their dependencies (`@iarna/toml`, `ajv`, `js-yaml`, `sql.js`,
`zod`); `node_modules` stays untracked. Details, AgentShield audit setup,
conversion mapping and removal steps: [ecc.md](ecc.md).

`BUILD_PROMPT.md` is optional historical reference; you can skip it.

## 3. Fill in `AGENTS.md`

This is the most important step. Every agent reads `AGENTS.md` (or `CLAUDE.md`)
for repo-specific commands, so nothing is hard-coded in the factory agents.

Replace the template sections with real commands. Node example:

```markdown
# Project instructions

## Setup (fresh checkout)
`npm ci`

## Dev server
`npm run dev -- --port <port>`

## Validation
- Test: `npm test`
- Build: `npm run build`
- Lint: `npm run lint`

## Conventions
- Use TypeScript strict mode.
- Add tests for new behavior.
```

Python example:

```markdown
## Setup (fresh checkout)
`python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`

## Dev server
`python3 -m app.py --port <port>`

## Validation
- Test: `pytest`
- Build: `python3 -m compileall app`
- Lint: `ruff check .`
```

Keep commands exact and runnable from a fresh checkout. The builder and code
reviewer run your validation commands; the UX/UI reviewers use the dev server
port when a page needs checking.

## 4. Check your setup

```bash
python3 factory/doctor.py
```

It checks the agent files, `opencode.json`, the `/factory` command, the
converted ECC catalog (including manifest, runtime files, mapped agent models,
auto-loaded rule globs and adapted commands), the diagram and example jobs. Fix
any `FAIL` lines. The converter/doctor regression tests run with
`python3 -m pytest -q factory/tests`. The `AGENTS.md` placeholder warning goes
away once you fill it in. `agent-browser` is optional and only needed for
UI/UX reviews; the `.opencode` npm warning goes away after
`npm install --prefix .opencode`. For an AgentShield security audit, install a
reviewed pinned `ecc-agentshield@1.6.0` (binary `agentshield`) and run
`/security-scan .`; see [ecc.md](ecc.md#agentshield-security-audit).

## 5. Commit on `main`

The factory creates every job worktree from `main`, and a merge only happens
when the main checkout is clean and on `main`.

```bash
git add .
git commit -m "Add software factory"
```

If you use a remote, pushing this commit first is a good idea (`git push`).

## 6. Run your first job

Start OpenCode in your repo root:

```bash
opencode
```

Then type:

```text
/factory Add a /health endpoint that returns {"ok": true}
```

What happens next:

1. The orchestrator creates `factory/jobs/003-health-endpoint/` and a git
   worktree at `../<your-repo>-factory/003-health-endpoint/` on branch
   `factory/003-health-endpoint`.
2. `spec-writer` writes `spec.md`.
3. `builder` implements and tests it in the worktree, commits there, and writes
   `build.md`.
4. Four reviewers run in parallel and write `round-1/review-*.md`.
5. If any says `VERDICT: CHANGES`, the same builder is resumed to fix the
   findings (up to 2 resumes / 3 rounds total).
6. When all four pass, `approver` writes `decision.md`:
   - `APPROVE` → the orchestrator merges into `main`, removes the worktree and
     branch. It never pushes; push yourself when you're happy.
   - `ESCALATE` → the job moves to `needs-human` and waits for you.

Keep the OpenCode session open while it runs. For a visual board in another
terminal:

```bash
cd factory && python3 -m http.server
# open http://localhost:8000/dashboard.html
```

## 7. What to do when a job needs a human

A job lands in `needs-human` when the approver escalates, the builder is
`BLOCKED`, or review rounds run out. Read these files first:

- `factory/jobs/<job-id>/decision.md` — why it escalated and what it needs
- `factory/jobs/<job-id>/build.md` — what was built, evidence, and any blockers
- `factory/jobs/<job-id>/round-N/review-*.md` — reviewer findings

Then choose:

```text
/factory approve <job-id>
/factory rework <job-id> <note>
```

- `/factory approve <job-id>` merges the branch into `main` (requires a clean
  checkout on `main`).
- `/factory rework <job-id> <note>` writes `rework-<k>.md`, starts a fresh
  builder with your note, and resets the resume counter.

You can inspect the branch yourself with `git log` / `git diff` from either the
main checkout or the worktree path shown in `job.json`.

## 8. Use the backlog and parallel jobs

Add unchecked items to `factory/backlog.md`:

```markdown
- [ ] Add a 404 page for unknown routes
- [ ] Show reading time on blog cards
```

Then run `/factory next` to claim and build the first unchecked item.

To build several features at once, open another OpenCode session in the same
repo root and run `/factory <feature>` or `/factory next`. Each job has its own
worktree, branch, job folder, dev-server ports and browser sessions, so the
sessions do not collide. Only the final merge touches `main`.

## 9. Beginner safety notes

- **Read before trusting auto-merge.** Free models are weaker than premium
  models. Read `decision.md` and the diff for any job you care about. If you
  want every change to wait for you, make the approver always write `ESCALATE`
  in `.opencode/agents/approver.md`.
- **No sandbox.** Agents run shell commands with your user permissions. Use a
  repo you can recover, don't put secrets in it, and review the diff.
- **The factory never pushes.** Check `git log --oneline` and push yourself when
  satisfied.
- **If main is busy.** Merge waits for a clean checkout on `main`; if it isn't
  clean, the job goes to `needs-human`. Clean up and run
  `/factory approve <job-id>`.
- **If a model disappears.** Free model IDs change. Run `/models`, update
  `opencode.json` with an available model ID, then rerun
  `python3 factory/doctor.py`.

## 10. Can I use another AI agent?

This template's commands and subagents are written for OpenCode (`task` tool,
`saved task_id`, `permission:` frontmatter and `opencode.json`). The workflow is
plain markdown in `.opencode/agents/factory.md` and `.opencode/agents/*.md`, so
other agents that can read local instructions and run subagents can follow the
same loop. To adapt it:

1. Read `.opencode/agents/factory.md` and the seven agent files.
2. Replace OpenCode-only parts (`task` / `subagent_type` / `task_id`,
   `permission:` frontmatter, model config) with your agent's equivalents.
3. Keep the file contracts: `spec.md`, `build.md`, `round-N/review-*.md`,
   `decision.md`, `job.json`, one worktree per job, and the `VERDICT` /
   `APPROVE` / `ESCALATE` first lines.
4. Keep repo commands in `AGENTS.md` so any agent reads the same source of
   truth.

## 11. Optional: REA reverse-engineering tools

The factory also wires the REA MCP server (`rea-agents@6.8.0`), so any agent
can inspect local binaries, app bundles, JavaScript/Electron apps, APKs, packet
captures and more as `rea_*` tools. It is configured under `mcp.rea` in
`opencode.json` and allowed in every agent with `"rea_*": allow`.

- Check it: `opencode mcp list` should show `rea` connected.
- Tool reference: [rea-tools.md](rea-tools.md) (229 tools grouped by area).
- Typical use: ask the builder or a reviewer to "open the binary with
  `rea_open_binary` and analyze function X with `rea_analyze_function`", or to
  inspect an APK with `rea_inspect_android_package`.
- It is optional: remove `mcp.rea` from `opencode.json` and the `"rea_*"`
  permission lines from the agent files to take it out.
- Other MCP servers (context7, playwright, github, repomix, graphify,
  dembrandt, awwwards, supabase, neon) are wired the same way; see
  [mcp-servers.md](mcp-servers.md) for what each needs and how to disable it.

## Quick reference

| Action | Command |
|---|---|
| Start a feature | `/factory <feature>` |
| Build next backlog item | `/factory next` |
| Merge a needs-human job | `/factory approve <job-id>` |
| Send a job back with feedback | `/factory rework <job-id> <note>` |
| Check setup | `python3 factory/doctor.py` |
| View dashboard | `cd factory && python3 -m http.server` → http://localhost:8000/dashboard.html |
| See a job's state | `factory/jobs/<job-id>/job.json` |
