---
disable-model-invocation: true
name: security-scan
description: Scan your OpenCode configuration (opencode.json, AGENTS.md, .opencode/) for security vulnerabilities, misconfigurations, and injection risks using AgentShield. Checks AGENTS.md, settings.json, MCP servers, hooks, and agent definitions. Use when auditing an OpenCode project — AGENTS.md, settings.json, MCP servers, hooks, or agent definitions.
metadata:
  origin: ECC
---

# Security Scan Skill

Audit your OpenCode configuration for security issues using [AgentShield](https://github.com/affaan-m/agentshield).

## When to Activate

- Setting up a new OpenCode project
- After modifying `opencode.json`, `AGENTS.md`, or MCP configs
- Before committing configuration changes
- When onboarding to a new repository with existing OpenCode configs
- Periodic security hygiene checks

## What It Scans

| File | Checks |
|------|--------|
| `AGENTS.md` | Hardcoded secrets, auto-run instructions, prompt injection patterns |
| `settings.json` | Overly permissive allow lists, missing deny lists, dangerous bypass flags |
| `mcp.json` | Risky MCP servers, hardcoded env secrets, npx supply chain risks |
| `hooks/` | Command injection via interpolation, data exfiltration, silent error suppression |
| `agents/*.md` | Unrestricted tool access, prompt injection surface, missing model specs |

## Prerequisites

AgentShield must be installed. Check and install if needed:

```bash
# Check for a reviewed local install (package `ecc-agentshield`, binary `agentshield`)
agentshield --version

# Install a pinned, reviewed release (record version, source and integrity)
npm install --save-dev ecc-agentshield@1.6.0

# Or run the pinned reviewed release explicitly (never an unversioned npx download)
npx --yes ecc-agentshield@1.6.0 scan .
```

## Usage

### Basic Scan

Run against the current project's `.opencode/` directory:

```bash
# Scan current project
agentshield scan

# Scan a specific path
agentshield scan --path /path/to/.claude

# Scan with minimum severity filter
agentshield scan --min-severity medium
```

### Output Formats

```bash
# Terminal output (default) — colored report with grade
agentshield scan

# JSON — for CI/CD integration
agentshield scan --format json

# Markdown — for documentation
agentshield scan --format markdown

# HTML — self-contained dark-theme report
agentshield scan --format html > security-report.html
```

### Auto-Fix

Apply safe fixes automatically (only fixes marked as auto-fixable):

```bash
agentshield scan --fix
```

This will:
- Replace hardcoded secrets with environment variable references
- Tighten wildcard permissions to scoped alternatives
- Never modify manual-only suggestions

### Opus 4.6 Deep Analysis

Run the adversarial three-agent pipeline for deeper analysis:

```bash
# Requires ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=your-key
agentshield scan --opus --stream
```

This runs:
1. **Attacker (Red Team)** — finds attack vectors
2. **Defender (Blue Team)** — recommends hardening
3. **Auditor (Final Verdict)** — synthesizes both perspectives

### Initialize Secure Config

Scaffold Claude-style config files from scratch (for OpenCode, also update `opencode.json`):

```bash
agentshield init
```

Creates:
- `settings.json` with scoped permissions and deny list
- `AGENTS.md` with security best practices
- `mcp.json` placeholder

### GitHub Action

Add to your CI pipeline:

```yaml
- uses: affaan-m/agentshield@v1
  with:
    path: '.'
    min-severity: 'medium'
    fail-on-findings: true
```

## Severity Levels

| Grade | Score | Meaning |
|-------|-------|---------|
| A | 90-100 | Secure configuration |
| B | 75-89 | Minor issues |
| C | 60-74 | Needs attention |
| D | 40-59 | Significant risks |
| F | 0-39 | Critical vulnerabilities |

## Interpreting Results

### Critical Findings (fix immediately)
- Hardcoded API keys or tokens in config files
- `Bash(*)` in the allow list (unrestricted shell access)
- Command injection in hooks via `${file}` interpolation
- Shell-running MCP servers

### High Findings (fix before production)
- Auto-run instructions in AGENTS.md (prompt injection vector)
- Missing deny lists in permissions
- Agents with unnecessary Bash access

### Medium Findings (recommended)
- Silent error suppression in hooks (`2>/dev/null`, `|| true`)
- Missing PreToolUse security hooks
- `npx -y` auto-install in MCP server configs

### Info Findings (awareness)
- Missing descriptions on MCP servers
- Prohibitive instructions correctly flagged as good practice

## Links

- **GitHub**: [github.com/affaan-m/agentshield](https://github.com/affaan-m/agentshield)
- **npm**: [npmjs.com/package/ecc-agentshield](https://www.npmjs.com/package/ecc-agentshield)

## Reviewed install

Use the npm package `ecc-agentshield@1.6.0` (source `https://github.com/affaan-m/agentshield`, integrity `sha512-lpeHG96DtEn7ofq7Iiyvq29piQOwParaiZOdDB206i4ZeCL4yjwT6xN5BSGI4yhCEAN0eO0f9F9hxHLBuRqf/g==`). Check `agentshield --version`, record the version/source/integrity in the audit handoff, and avoid unversioned one-shot downloads.
