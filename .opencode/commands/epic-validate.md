---
description: Check epic dependencies and record the result in coordination state.
---

# /epic-validate

Validate a single epic issue before publishing or review handoff.

The ECC runtime is vendored under `.opencode/scripts/` and its dependencies are installed with `npm install --prefix .opencode`. Commands resolve the runtime via `${CLAUDE_PLUGIN_ROOT:-.opencode}` (the ECC plugin exports `CLAUDE_PLUGIN_ROOT`; `.opencode` is the local fallback).

```bash
ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"
if [ -z "$ECC_ROOT" ] || [ ! -f "$ECC_ROOT/scripts/github-coordination.js" ]; then
  echo 'ECC command script not found. Check the ECC plugin or install directory.' >&2
  exit 1
fi
node "$ECC_ROOT/scripts/github-coordination.js" validate <issue-number> --repo <owner/repo>
```

What this checks:

- Checks whether declared dependencies are closed and records the result in coordination state.
- Missing or malformed coordination blocks fall back to defaults. This is not a successful-parse guarantee.
- Does not enforce `policy.validation` or verify CI success. It can overwrite an existing validation state with its result. Do not use it alone as a release or review approval gate.

Dependency checks scan the first 200 issues by default. A closed dependency outside that window is treated as missing. Increase the window with `--limit <N>` for larger repositories; both validate and publish honor this option.

Related workflows (not aliases):

- `/quality-gate`
