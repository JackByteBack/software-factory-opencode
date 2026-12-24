#!/usr/bin/env python3
"""Check this repo's OpenCode software factory setup."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKERS = [
    "spec-writer",
    "builder",
    "reviewer-security",
    "reviewer-ux",
    "reviewer-ui",
    "reviewer-code",
    "approver",
]
AGENTS = ["factory", *WORKERS]
REQUIRED = [
    ".opencode/commands/factory.md",
    "opencode.json",
    "AGENTS.md",
    "factory/backlog.md",
    "factory/dashboard.html",
    "docs/images/factory-overview.svg",
    "README.md",
]
errors = []
warnings = []


def fail(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def main():
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            fail(f"missing {rel}")

    try:
        config = json.loads((ROOT / "opencode.json").read_text())
    except Exception as exc:
        fail(f"opencode.json is not valid JSON: {exc}")
        config = {}
    configured = config.get("agent", {})
    for name in AGENTS:
        if name not in configured or not configured[name].get("model"):
            fail(f"opencode.json missing model for agent '{name}'")
        else:
            provider, _, model = configured[name]["model"].partition("/")
            if not model or not provider:
                fail(f"opencode.json model for '{name}' should be provider/model")
        path = ROOT / ".opencode" / "agents" / f"{name}.md"
        if not path.is_file():
            fail(f"missing agent file {path.relative_to(ROOT)}")
            continue
        body = path.read_text()
        if not body.startswith("---\n"):
            fail(f"{path.name} has no YAML frontmatter")
            continue
        front = body.split("---", 2)[1]
        if "description:" not in front:
            fail(f"{path.name} frontmatter missing description")
        want_mode = "primary" if name == "factory" else "subagent"
        if f"mode: {want_mode}" not in front:
            fail(f"{path.name} frontmatter should declare mode: {want_mode}")
        if "permission:" not in front:
            fail(f"{path.name} frontmatter missing permissions")

    cmd = ROOT / ".opencode" / "commands" / "factory.md"
    if cmd.is_file():
        text = cmd.read_text()
        for needed in ("agent: factory", "$ARGUMENTS"):
            if needed not in text:
                fail(f".opencode/commands/factory.md missing '{needed}'")

    readme = ROOT / "README.md"
    if readme.is_file() and "docs/images/factory-overview.svg" not in readme.read_text():
        fail("README.md does not embed docs/images/factory-overview.svg")

    agents_md = ROOT / "AGENTS.md"
    if agents_md.is_file() and "Fill it in." in agents_md.read_text():
        warn("AGENTS.md still has the template placeholder 'Fill it in.'")

    gitignore = ROOT / ".gitignore"
    if not gitignore.is_file() or "factory/jobs/*" not in gitignore.read_text():
        warn("root .gitignore should ignore factory/jobs/*")

    example_jobs = sorted((ROOT / "factory" / "jobs").glob("*/job.json"))
    for job_file in example_jobs:
        try:
            job = json.loads(job_file.read_text())
        except Exception as exc:
            fail(f"{job_file.relative_to(ROOT)} is not valid JSON: {exc}")
            continue
        for key in ("id", "branch", "worktree", "stage", "round", "reviews"):
            if key not in job:
                fail(f"{job_file.relative_to(ROOT)} missing '{key}'")

    for tool, why in (("opencode", "required to run /factory"), ("agent-browser", "optional, needed for UI/UX review")):
        if shutil.which(tool):
            print(f"ok    {tool} found")
        elif tool == "opencode":
            warn(f"{tool} not found on PATH ({why})")
        else:
            warn(f"{tool} not found on PATH ({why})")

    for msg in warnings:
        print(f"warn  {msg}")
    for msg in errors:
        print(f"FAIL  {msg}")
    if errors:
        print(f"\n{len(errors)} problem(s) found")
        return 1
    print(f"\nOK: {len(AGENTS)} agents, {len(example_jobs)} example job(s) checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
