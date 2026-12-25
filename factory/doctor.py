#!/usr/bin/env python3
"""Check this repo's OpenCode software factory setup."""
import json
import re
import shutil
import subprocess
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
ECC_AGENTS = 72
ECC_COMMANDS = 105
ECC_SKILLS = 329
ECC_ADVERTISED_SKILLS = 11
ECC_RULES = 122
ECC_VERSION = "2.2.3"
ECC_COMMIT = "88e768f"
ECC_MODEL_ALIASES = {
    "sonnet": "opencode/deepseek-v4.1-flash-free",
    "opus": "opencode/deepseek-v4.1-flash-free",
    "haiku": "opencode/hy4-flash-free",
}
RUNTIME_DEPS = ["@iarna/toml", "ajv", "js-yaml", "sql.js", "zod"]
REQUIRED_RUNTIME = [
    ".opencode/scripts/lib/utils.js",
    ".opencode/scripts/lib/resolve-ecc-root.js",
    ".opencode/scripts/hooks/skill-run-tracker.js",
    ".opencode/scripts/hooks/hookify-runtime.js",
    ".opencode/scripts/ecc.js",
    ".opencode/scripts/package.json",
    ".opencode/manifests/install-modules.json",
    ".opencode/schemas/agent.schema.json",
]
RULE_GLOBS = [".opencode/rules/common/*.md", ".opencode/rules/typescript/*.md"]
MCP_SERVERS = [
    "rea",
    "context7",
    "playwright",
    "github",
    "repomix",
    "graphify",
    "dembrandt",
    "awwwards",
    "supabase",
    "neon",
]
REQUIRED = [
    ".opencode/commands/factory.md",
    "opencode.json",
    "AGENTS.md",
    "factory/backlog.md",
    "factory/dashboard.html",
    "docs/images/factory-overview.svg",
    "README.md",
    ".opencode/instructions/INSTRUCTIONS.md",
    ".opencode/plugins/ecc-hooks.ts",
    ".opencode/tools/index.ts",
    ".opencode/package.json",
    ".opencode/ECC-LICENSE",
    ".opencode/ecc-manifest.json",
]
errors = []
warnings = []


def fail(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def check_manifest(actual_counts):
    path = ROOT / ".opencode" / "ecc-manifest.json"
    if not path.is_file():
        return
    try:
        manifest = json.loads(path.read_text())
    except Exception as exc:
        fail(f".opencode/ecc-manifest.json is not valid JSON: {exc}")
        return
    if manifest.get("ecc_version") != ECC_VERSION:
        fail(
            f"ecc-manifest.json version is {manifest.get('ecc_version')!r}; expected {ECC_VERSION!r}"
        )
    if not str(manifest.get("ecc_commit", "")).startswith(ECC_COMMIT):
        fail(
            f"ecc-manifest.json commit is {manifest.get('ecc_commit')!r}; expected {ECC_COMMIT!r}"
        )
    if manifest.get("model_aliases") != ECC_MODEL_ALIASES:
        fail("ecc-manifest.json model_aliases does not match the OpenCode model mapping")
    counts = manifest.get("counts", {})
    for key, actual in actual_counts.items():
        if counts.get(key) != actual:
            fail(
                f"ecc-manifest.json counts.{key} is {counts.get(key)!r}; actual is {actual}"
            )
    runtime = manifest.get("runtime", {})
    if runtime.get("scripts") != ".opencode/scripts":
        fail("ecc-manifest.json runtime.scripts should be .opencode/scripts")
    deps = runtime.get("dependencies", {})
    for dep in RUNTIME_DEPS:
        if dep not in deps:
            fail(f"ecc-manifest.json runtime.dependencies missing {dep}")


def main():
    errors.clear()
    warnings.clear()

    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            fail(f"missing {rel}")

    try:
        config = json.loads((ROOT / "opencode.json").read_text())
    except Exception as exc:
        fail(f"opencode.json is not valid JSON: {exc}")
        config = {}
    configured = config.get("agent", {})
    mcp = config.get("mcp", {})
    servers = {**mcp, **mcp.get("servers", {})}
    instructions = config.get("instructions", [])
    if ".opencode/instructions/INSTRUCTIONS.md" not in instructions:
        fail("opencode.json instructions should include .opencode/instructions/INSTRUCTIONS.md")
    for glob in RULE_GLOBS:
        if glob not in instructions:
            fail(f"opencode.json instructions should include {glob}")
        folder = ROOT / Path(glob).parent
        if not folder.is_dir() or not list(folder.glob("*.md")):
            fail(f"no rule files found for auto-loaded glob {glob}")
    for server in MCP_SERVERS:
        entry = servers.get(server)
        if not entry:
            fail(f"opencode.json missing mcp.{server} (MCP server)")
        elif not entry.get("command") and not entry.get("url"):
            fail(f"opencode.json mcp.{server} needs a command or url")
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
        for server in MCP_SERVERS:
            if f'"{server}_*"' not in front:
                fail(f"{path.name} frontmatter should allow {server}_* tools")

    cmd = ROOT / ".opencode" / "commands" / "factory.md"
    if cmd.is_file():
        text = cmd.read_text()
        for needed in ("agent: factory", "$ARGUMENTS"):
            if needed not in text:
                fail(f".opencode/commands/factory.md missing '{needed}'")

    # Converted ECC catalog: agents, commands, skills, rules, runtime.
    agent_dir = ROOT / ".opencode" / "agents"
    agent_files = sorted(agent_dir.glob("*.md")) if agent_dir.is_dir() else []
    if len(agent_files) < len(AGENTS) + ECC_AGENTS:
        fail(
            f".opencode/agents has {len(agent_files)} files; "
            f"expected {len(AGENTS)} factory + {ECC_AGENTS} ECC agents"
        )
    mapped_models = set()
    for path in agent_files:
        body = path.read_text()
        if not body.startswith("---\n"):
            fail(f"{path.name} has no YAML frontmatter")
            continue
        front = body.split("---", 2)[1]
        if "mode:" not in front:
            fail(f"{path.name} frontmatter missing mode")
        if "permission:" not in front:
            fail(f"{path.name} frontmatter missing permissions")
        if path.stem not in AGENTS:
            model_match = re.search(r"^model:\s*(\S+)\s*$", front, re.M)
            if not model_match:
                fail(f"{path.name} frontmatter missing mapped model")
            elif model_match.group(1) in ECC_MODEL_ALIASES:
                fail(f"{path.name} still uses Claude model alias '{model_match.group(1)}'")
            elif model_match.group(1) not in ECC_MODEL_ALIASES.values():
                fail(f"{path.name} uses unexpected model '{model_match.group(1)}'")
            else:
                mapped_models.add(model_match.group(1))

    command_dir = ROOT / ".opencode" / "commands"
    command_files = sorted(command_dir.glob("*.md")) if command_dir.is_dir() else []
    if len(command_files) < 1 + ECC_COMMANDS:
        fail(
            f".opencode/commands has {len(command_files)} files; "
            f"expected /factory + {ECC_COMMANDS} ECC commands"
        )
    agent_names = {path.stem for path in agent_files}
    scripts_root = ROOT / ".opencode" / "scripts"
    for path in command_files:
        body = path.read_text()
        if body.startswith("---\n"):
            front = body.split("---", 2)[1]
            match = re.search(r"^agent:\s*(\S+)\s*$", front, re.M)
            if match and match.group(1) not in agent_names:
                fail(f"{path.name} references unknown agent '{match.group(1)}'")
        if path.name == "factory.md":
            continue
        if re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}", body):
            fail(f"{path.name} still has an unresolved ${{CLAUDE_PLUGIN_ROOT}}")
        if "CLAUDE.md" in body:
            fail(f"{path.name} still references CLAUDE.md (use AGENTS.md)")
        if 'ECC_ROOT="$(node -e' in body or "const _r = (function(){" in body:
            fail(f"{path.name} still has a legacy inline ECC root resolver")
        if re.search(r"npx --package ecc-universal|\becc-plan-canvas\b|\becc-ui-canvas\b|\becc loop-status\b", body):
            fail(f"{path.name} still calls the upstream ECC CLI; use .opencode/scripts")
        if re.search(r"(?<![\w./$}-])scripts/(?=[\w.<])", body):
            fail(f"{path.name} has a relative scripts/ path not prefixed with .opencode/")
        if re.search(r"(?<![\w~/$\"'])\.claude(?![A-Za-z0-9_-])", body):
            fail(f"{path.name} still references a project .claude/ path")
        for ref in re.findall(
            r"(?:\.opencode/scripts|\$ECC_ROOT/scripts|\$\{CLAUDE_PLUGIN_ROOT:-\.opencode\}/scripts)/"
            r"([A-Za-z0-9_./-]+\.(?:js|mjs|cjs|py|sh))",
            body,
        ):
            if "<" in ref or not (scripts_root / ref).is_file():
                fail(f"{path.name} references missing runtime script .opencode/scripts/{ref}")

    skill_dir = ROOT / ".opencode" / "skills"
    skill_files = sorted(skill_dir.glob("*/SKILL.md")) if skill_dir.is_dir() else []
    if len(skill_files) < ECC_SKILLS:
        fail(f".opencode/skills has {len(skill_files)} skills; expected {ECC_SKILLS} ECC skills")
    advertised = 0
    for path in skill_files:
        text = path.read_text()
        head = text.split("---", 2)[1] if text.startswith("---\n") else ""
        if "disable-model-invocation: true" not in head:
            advertised += 1
    if advertised != ECC_ADVERTISED_SKILLS:
        fail(
            f"{advertised} ECC skills are model-invocable; "
            f"expected exactly the {ECC_ADVERTISED_SKILLS} curated skills"
        )

    rules_dir = ROOT / ".opencode" / "rules"
    rule_files = list(rules_dir.rglob("*.md")) if rules_dir.is_dir() else []
    if len(rule_files) < ECC_RULES:
        fail(f".opencode/rules has {len(rule_files)} markdown files; expected {ECC_RULES} ECC rules")

    for rel in REQUIRED_RUNTIME:
        if not (ROOT / rel).is_file():
            fail(f"missing ECC runtime file {rel}")
    script_files = [p for p in scripts_root.rglob("*") if p.is_file()] if scripts_root.is_dir() else []
    try:
        scripts_pkg = json.loads((scripts_root / "package.json").read_text())
        if scripts_pkg.get("type") != "commonjs":
            fail(".opencode/scripts/package.json must set type: commonjs")
    except Exception:
        pass
    try:
        package = json.loads((ROOT / ".opencode" / "package.json").read_text())
        deps = package.get("dependencies", {})
        for dep in RUNTIME_DEPS:
            if dep not in deps:
                fail(f".opencode/package.json dependencies missing {dep}")
    except Exception as exc:
        fail(f".opencode/package.json is not valid JSON: {exc}")

    check_manifest(
        {
            "agents": len([p for p in agent_files if p.stem not in AGENTS]),
            "commands": len([p for p in command_files if p.name != "factory.md"]),
            "skills": len(skill_files),
            "advertised_skills": advertised,
            "rules": len(rule_files),
            "scripts": len(script_files),
        }
    )

    deps_dir = ROOT / ".opencode" / "node_modules"
    missing_deps = [dep for dep in ["@opencode-ai/plugin", *RUNTIME_DEPS] if not (deps_dir / dep).is_dir()]
    if missing_deps:
        warn(
            "run `npm install --prefix .opencode` so the ECC hooks plugin, tools and CLI "
            f"runtime can resolve dependencies (missing: {', '.join(missing_deps)})"
        )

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

    if shutil.which("opencode") and (ROOT / "opencode.json").is_file():
        try:
            proc = subprocess.run(
                ["opencode", "mcp", "list"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = proc.stdout + proc.stderr
            for server in MCP_SERVERS:
                line = next(
                    (ln.strip() for ln in output.splitlines() if f" {server} " in f" {ln.strip()} "),
                    None,
                )
                if line and ("connected" in line or "✓" in line):
                    print(f"ok    mcp {server} connected")
                elif line:
                    warn(f"mcp {server}: {line}")
                else:
                    warn(f"mcp {server} not listed by `opencode mcp list`")
        except subprocess.TimeoutExpired:
            warn("`opencode mcp list` timed out; skipping MCP connection check")
        except OSError as exc:
            warn(f"could not run `opencode mcp list`: {exc}")

    for msg in warnings:
        print(f"warn  {msg}")
    for msg in errors:
        print(f"FAIL  {msg}")
    if errors:
        print(f"\n{len(errors)} problem(s) found")
        return 1
    print(
        f"\nOK: {len(AGENTS)} factory agents, {len(agent_files) - len(AGENTS)} ECC agents, "
        f"{len(command_files) - 1} ECC commands, {len(skill_files)} skills, "
        f"{len(rule_files)} rules, {len(script_files)} runtime files, "
        f"{len(example_jobs)} example job(s) checked"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
