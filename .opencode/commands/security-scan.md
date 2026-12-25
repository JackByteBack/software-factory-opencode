---
description: Run AgentShield against agent, hook, MCP, permission, and secret surfaces. This is the slash-command entrypoint for that audit; prefer the security-scan skill for the same AgentShield audit in conversation.
agent: security-reviewer
subagent: true
---

# Security Scan Command

Run AgentShield against the current project or a target path, then turn the findings into a prioritized remediation plan.

## Usage

`/security-scan [path] [--format text|json|markdown|html] [--min-severity low|medium|high|critical] [--fix]`

- `path` (optional): defaults to the current project. Use the project root (`opencode.json`, `AGENTS.md`, `.opencode/`), a repo root, or a checked-in template directory.
- `--format`: output format. Use `json` for CI, `markdown` for handoffs, and `html` for standalone review reports.
- `--min-severity`: filters lower-priority findings.
- `--fix`: applies only AgentShield fixes explicitly marked as safe and auto-fixable.

## Deterministic Engine

Prefer the packaged scanner. Fill in the path, format, and minimum severity the user passed; use `.` and `text` when the path or format is omitted, and drop `--min-severity` when it is omitted:

```bash
# Preferred: reviewed local install, binary `agentshield` (record `agentshield --version`)
agentshield scan --path "<path>" --format "<format>" --min-severity "<level>"

# Or run the pinned reviewed release explicitly (never an unversioned npx download)
npx --yes ecc-agentshield@1.6.0 scan --path "<path>" --format "<format>" --min-severity "<level>"
```

If the user passed `--fix`, run this scan without it first, state the planned edits, then run the same command with `--fix` added.

For local AgentShield development, run from the AgentShield checkout:

```bash
npm run scan -- --path "<path>" --format "<format>" --min-severity "<level>"
```

Do not invent findings. Use AgentShield output as the source of truth and separate scanner facts from follow-up judgment.

## Review Checklist

1. Identify active runtime findings first:
   - hardcoded secrets
   - broad permissions
   - executable hooks
   - MCP servers with shell, filesystem, remote transport, or unpinned `npx`
   - agent prompts that handle untrusted content without defenses
2. Separate lower-confidence inventory:
   - docs examples
   - template examples
   - plugin manifests
   - project-local optional settings
3. For each critical or high finding, return:
   - file path
   - severity
   - runtime confidence
   - why it matters
   - exact remediation
   - whether it is safe to auto-fix
4. If `--fix` is requested, state the planned edits before applying fixes.
5. Re-run the scan after fixes and report the before/after score.

## Output Contract

Return:

1. Security grade and score.
2. Counts by severity and runtime confidence.
3. Critical/high findings with exact paths.
4. Lower-confidence findings grouped separately.
5. A remediation order.
6. Commands run and whether the scan was local, CI, or npx-backed.

## CI Pattern

Use AgentShield in GitHub Actions for enforced gates:

```yaml
- uses: affaan-m/agentshield@v1
  with:
    path: "."
    min-severity: "medium"
    fail-on-findings: true
```

## Links

- Skill: `.opencode/skills/security-scan/SKILL.md`
- Agent: `.opencode/agents/security-reviewer.md`
- Scanner: <https://github.com/affaan-m/agentshield>

## Arguments

$ARGUMENTS:
- optional target path
- optional AgentShield flags

## OpenCode surfaces

AgentShield audits `opencode.json`, `AGENTS.md`, `.opencode/agents/`, `.opencode/plugins/`, `.opencode/commands/`, `.opencode/rules/`, and ECC hook/script files. Install a reviewed release with `npm install --save-dev ecc-agentshield@1.6.0` (npm package `ecc-agentshield`, binary `agentshield`; source `https://github.com/affaan-m/agentshield`), or run the pinned `npx` line above. Record the version, source and release integrity in the audit handoff, and never run an unversioned one-shot download.
