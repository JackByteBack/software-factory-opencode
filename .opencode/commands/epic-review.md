---
description: Mark epic review requested, approved, or changes requested.
---

# /epic-review

Coordinate review state for an epic issue.

The ECC runtime is vendored under `.opencode/scripts/` and its dependencies are installed with `npm install --prefix .opencode`. Commands resolve the runtime via `${CLAUDE_PLUGIN_ROOT:-.opencode}` (the ECC plugin exports `CLAUDE_PLUGIN_ROOT`; `.opencode` is the local fallback).

```bash
ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"
if [ -z "$ECC_ROOT" ] || [ ! -f "$ECC_ROOT/scripts/github-coordination.js" ]; then
  echo 'ECC command script not found. Check the ECC plugin or install directory.' >&2
  exit 1
fi
node "$ECC_ROOT/scripts/github-coordination.js" review <issue-number> --repo <owner/repo> --review approved
```

What this does:

1. Updates the review state in the coordination block.
2. Syncs review labels to GitHub.
3. Records the review outcome in an audit comment.
4. Keeps the local cache aligned with the issue body.

Related workflows (not aliases):

- `/review-pr`
- `/code-review`
