---
description: Claim an epic issue, stamp coordination state, and sync local ownership.
---

# /epic-claim

Claim one epic issue as the source of truth for a unit of work.

Use the coordination script:

The ECC runtime is vendored under `.opencode/scripts/` and its dependencies are installed with `npm install --prefix .opencode`. Commands resolve the runtime via `${CLAUDE_PLUGIN_ROOT:-.opencode}` (the ECC plugin exports `CLAUDE_PLUGIN_ROOT`; `.opencode` is the local fallback).

```bash
ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"
if [ -z "$ECC_ROOT" ] || [ ! -f "$ECC_ROOT/scripts/github-coordination.js" ]; then
  echo 'ECC command script not found. Check the ECC plugin or install directory.' >&2
  exit 1
fi
node "$ECC_ROOT/scripts/github-coordination.js" claim <issue-number> --repo <owner/repo> --actor <login>
```

What this does:

1. Loads the issue body and coordination block.
2. Marks the epic as claimed in GitHub issue state.
3. Updates labels and the local SQLite cache.
4. Appends an audit comment for the claim.

Related workflows (not aliases):

- `/orch-add-feature`
- `/orch-change-feature`
- `/prp-implement`
