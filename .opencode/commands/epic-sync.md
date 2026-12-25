---
description: Sync epic issue bodies, labels, and local coordination snapshots from GitHub.
---

# /epic-sync

Run a deterministic sync for epic issues.

The ECC runtime is vendored under `.opencode/scripts/` and its dependencies are installed with `npm install --prefix .opencode`. Commands resolve the runtime via `${CLAUDE_PLUGIN_ROOT:-.opencode}` (the ECC plugin exports `CLAUDE_PLUGIN_ROOT`; `.opencode` is the local fallback).

```bash
ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"
if [ -z "$ECC_ROOT" ] || [ ! -f "$ECC_ROOT/scripts/github-coordination.js" ]; then
  echo 'ECC command script not found. Check the ECC plugin or install directory.' >&2
  exit 1
fi
node "$ECC_ROOT/scripts/github-coordination.js" sync --repo <owner/repo>
```

What this does:

1. Reads issue bodies as the canonical epic state.
2. Reconciles the coordination block with labels.
3. Writes a fresh local snapshot for each epic issue.
4. Keeps the SQLite cache aligned with GitHub.

The default scan limit is 100 results per query. Use `--limit <N>` for larger repositories. This bounded scan does not guarantee that every epic or dependency is found.

Related workflows (not aliases):

- `/projects`
- `/work-items sync-github`
