---
description: Sweep blocked epic issues and move coordination state to ready when dependencies are closed. Does not reopen GitHub issues.
---

# /epic-unblock

Sweep blocked epics whose declared dependencies are complete.

The ECC runtime is vendored under `.opencode/scripts/` and its dependencies are installed with `npm install --prefix .opencode`. Commands resolve the runtime via `${CLAUDE_PLUGIN_ROOT:-.opencode}` (the ECC plugin exports `CLAUDE_PLUGIN_ROOT`; `.opencode` is the local fallback).

```bash
ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"
if [ -z "$ECC_ROOT" ] || [ ! -f "$ECC_ROOT/scripts/github-coordination.js" ]; then
  echo 'ECC command script not found. Check the ECC plugin or install directory.' >&2
  exit 1
fi
node "$ECC_ROOT/scripts/github-coordination.js" unblock --repo <owner/repo>
```

What this does:

1. Scans epic issues in the repository.
2. Checks each blocked epic's dependency list.
3. Moves epics whose dependency check passes to ready.
4. Updates labels, comments, and local snapshots.

The default scan limit is 100 results per query. Use `--limit <N>` for larger repositories. This bounded scan does not guarantee that every epic or dependency is found.

Blocked epics with no dependencies also move to ready, regardless of why they were blocked. A changes-requested review is not cleared; ready does not mean review approval.

Related workflows (not aliases):

- `/loop-status`
