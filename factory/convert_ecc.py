#!/usr/bin/env python3
"""Convert affaan-m/ECC Claude Code assets into this repo's OpenCode layout.

Usage: python3 factory/convert_ecc.py <path/to/ECC checkout>
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".opencode"
SKIP_COPY = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "node_modules")
MODEL_ALIASES = {
    "sonnet": "opencode/deepseek-v4.1-flash-free",
    "opus": "opencode/deepseek-v4.1-flash-free",
    "haiku": "opencode/hy4-flash-free",
}
# Directories ECC's CLI runtime scripts resolve relative to the ECC root.
RUNTIME_DIRS = ("scripts", "manifests", "schemas", "contexts", "hooks", ".claude-plugin")
ECC_REPO = "https://github.com/affaan-m/ECC"
ADDENDUM = """
## Converted ECC catalog in this repo

- Skills: `.opencode/skills/<id>/SKILL.md` (the 11 curated ECC skills load by
  description; the rest can be loaded by skill ID).
- Rules: `.opencode/rules/<language>/` (`common/` and `typescript/` are
  auto-loaded via `opencode.json`; read other language folders as needed).
- Agents: `.opencode/agents/<name>.md`; commands: `.opencode/commands/<name>.md`.
- ECC CLI runtime: `.opencode/scripts/` with dependencies in
  `.opencode/package.json`; run `npm install --prefix .opencode` once.
"""


def split_frontmatter(text):
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.S)
    if not match:
        raise ValueError("missing YAML frontmatter")
    return yaml.safe_load(match.group(1)) or {}, match.group(2)


def join_frontmatter(data, body):
    dumped = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10**6)
    return f"---\n{dumped.rstrip()}\n---\n{body}"


def rewrite_paths(text, known):
    """Point ECC's repo-relative catalog paths at the converted .opencode dirs."""
    text = text.replace("~/.claude/skills/", "~/.config/opencode/skills/")

    def repl(match):
        kind, name = match.group(1), match.group(2)
        stem = name[:-3] if name.endswith(".md") else name
        if stem in known[kind] or name.startswith("<") or name == "*":
            return f".opencode/{kind}/{name}"
        return match.group(0)

    return re.sub(r"(?<![\w./-])(skills|agents|commands)/([A-Za-z0-9_.*<>-]+)", repl, text)


def agent_frontmatter(meta):
    tools = meta.get("tools")
    if isinstance(tools, str):
        tools = [t.strip() for t in tools.split(",") if t.strip()]
    tools = set(tools or [])
    permission = {
        "read": "allow" if "Read" in tools else "deny",
        "glob": "allow" if "Glob" in tools else "deny",
        "grep": "allow" if "Grep" in tools else "deny",
        "bash": "allow" if "Bash" in tools else "deny",
        "edit": "allow" if tools & {"Write", "Edit"} else "deny",
        "webfetch": "allow" if "WebFetch" in tools else "deny",
        "websearch": "allow" if "WebSearch" in tools else "deny",
        "skill": "allow",
        "task": "deny",
        "external_directory": {"*": "ask"},
    }
    for tool in sorted(tools):
        if tool.startswith("mcp__"):
            server = tool.split("__")[1]
            permission[f"{server}_*"] = "allow"
    front = {"description": meta["description"], "mode": "subagent"}
    model = str(meta.get("model", "")).strip().lower()
    if model in MODEL_ALIASES:
        front["model"] = MODEL_ALIASES[model]
    front["permission"] = permission
    return front


def convert_agents(ecc, out, known):
    written = 0
    for src in sorted((ecc / "agents").glob("*.md")):
        meta, body = split_frontmatter(src.read_text())
        body = rewrite_paths(body, known)
        (out / "agents" / src.name).write_text(join_frontmatter(agent_frontmatter(meta), body))
        written += 1
    return written


def adapt_command_body(text):
    """Replace Claude Code/ECC checkout assumptions with this repo's OpenCode layout."""
    # Collapse the legacy plugin-root discovery preamble to the local runtime root.
    text = re.sub(
        r"IFS= read -r ECC_ROOT <<'ECC_PLUGIN_ROOT_LITERAL'\n.*?\nECC_PLUGIN_ROOT_LITERAL\n"
        r'if \[ -z "\$ECC_ROOT" \].*?\nfi\n',
        'ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"\n',
        text,
        flags=re.S,
    )
    text = re.sub(
        r"^If a source-only plugin install reports missing .*?select executable scripts\.\n",
        "The ECC runtime is vendored under `.opencode/scripts/` and its dependencies are "
        "installed with `npm install --prefix .opencode`. Commands resolve the runtime via "
        "`${CLAUDE_PLUGIN_ROOT:-.opencode}` (the ECC plugin exports `CLAUDE_PLUGIN_ROOT`; "
        "`.opencode` is the local fallback).\n",
        text,
        flags=re.M | re.S,
    )
    lines = []
    i = 0
    raw_lines = text.splitlines(keepends=True)
    while i < len(raw_lines):
        line = raw_lines[i]
        indent = line[: len(line) - len(line.lstrip())]
        if 'ECC_ROOT="$(node -e "' in line:
            lines.append(indent + 'ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"\n')
            if "|| {" in line:
                i += 1
                while i < len(raw_lines) and raw_lines[i].strip() != "}":
                    i += 1
            i += 1
            continue
        if "const _r = (function(){" in line:
            lines.append(indent + "const _r = process.env.CLAUDE_PLUGIN_ROOT || '.opencode';\n")
            i += 1
            continue
        lines.append(line)
        i += 1
    text = "".join(lines)

    text = text.replace(
        'ECC_ROOT="$(git rev-parse --show-toplevel)"',
        'ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"',
    )
    text = text.replace("${CLAUDE_PLUGIN_ROOT:-$HOME/.claude}", "${CLAUDE_PLUGIN_ROOT:-.opencode}")
    text = text.replace("${CLAUDE_PLUGIN_ROOT}", "${CLAUDE_PLUGIN_ROOT:-.opencode}")
    text = text.replace("$CLAUDE_PLUGIN_ROOT/", "${CLAUDE_PLUGIN_ROOT:-.opencode}/")

    # Script-backed ECC commands run from the vendored runtime under .opencode.
    text = text.replace(
        "npx --package ecc-universal ecc loop-status",
        "node .opencode/scripts/loop-status.js",
    )
    text = text.replace("ecc loop-status", "node .opencode/scripts/loop-status.js")
    text = text.replace("ecc-plan-canvas", "node .opencode/scripts/plan-canvas.js")
    text = text.replace("ecc-ui-canvas", "node .opencode/scripts/ui-canvas.js")
    text = text.replace("./scripts/", ".opencode/scripts/")
    text = re.sub(r"(?<![\w./$}-])scripts/(?=[\w.<])", ".opencode/scripts/", text)

    text = text.replace("CLAUDE.md", "AGENTS.md")
    # Project-local Claude artifacts live under .opencode; leave ~/.claude runtime data alone.
    text = text.replace("./.claude/", ".opencode/")
    text = re.sub(r"(?<![\w~/$'\"])\.claude(?![A-Za-z0-9_-])", ".opencode", text)
    return text


def adapt_security_scan(body):
    old = (
        'npx ecc-agentshield scan --path "<path>" --format "<format>" '
        '--min-severity "<level>"'
    )
    new = (
        "# Preferred: reviewed local install, binary `agentshield` "
        "(record `agentshield --version`)\n"
        'agentshield scan --path "<path>" --format "<format>" --min-severity "<level>"\n\n'
        "# Or run the pinned reviewed release explicitly (never an unversioned npx download)\n"
        'npx --yes ecc-agentshield@1.6.0 scan --path "<path>" --format "<format>" '
        '--min-severity "<level>"'
    )
    body = body.replace(old, new)
    body = body.replace(
        "Use a `.opencode/` path, a repo root, or a checked-in template directory.",
        "Use the project root (`opencode.json`, `AGENTS.md`, `.opencode/`), a repo root, or a checked-in template directory.",
    ).replace(
        "Use a `.claude/` path, a repo root, or a checked-in template directory.",
        "Use the project root (`opencode.json`, `AGENTS.md`, `.opencode/`), a repo root, or a checked-in template directory.",
    )
    addendum = (
        "\n## OpenCode surfaces\n\n"
        "AgentShield audits `opencode.json`, `AGENTS.md`, `.opencode/agents/`, "
        "`.opencode/plugins/`, `.opencode/commands/`, `.opencode/rules/`, and ECC hook/script files. "
        "Install a reviewed release with `npm install --save-dev ecc-agentshield@1.6.0` "
        "(npm package `ecc-agentshield`, binary `agentshield`; source "
        "`https://github.com/affaan-m/agentshield`), or run the pinned `npx` line above. "
        "Record the version, source and release integrity in the audit handoff, and never "
        "run an unversioned one-shot download.\n"
    )
    if "## OpenCode surfaces" not in body:
        body = body.rstrip() + "\n" + addendum
    return body


def adapt_security_scan_skill(text):
    replacements = [
        ("Scan your Claude Code configuration (.claude/ directory)", "Scan your OpenCode configuration (opencode.json, AGENTS.md, .opencode/)"),
        ("auditing a .claude/ directory", "auditing an OpenCode project"),
        ("Audit your Claude Code configuration", "Audit your OpenCode configuration"),
        ("Setting up a new Claude Code project", "Setting up a new OpenCode project"),
        ("After modifying `.claude/settings.json`, `CLAUDE.md`, or MCP configs", "After modifying `opencode.json`, `AGENTS.md`, or MCP configs"),
        ("existing Claude Code configs", "existing OpenCode configs"),
        ("`CLAUDE.md`", "`AGENTS.md`"),
        ("CLAUDE.md", "AGENTS.md"),
        ("`.claude/settings.json`", "`opencode.json`"),
        ("`.claude/`", "`.opencode/`"),
        (
            "# Check for a local, global, or cached copy without installing\n"
            "npx --no-install ecc-agentshield --version\n\n"
            "# Install globally (recommended)\n"
            "npm install -g ecc-agentshield\n\n"
            "# Or run directly via npx (no install needed)\n"
            "npx ecc-agentshield scan .",
            "# Check for a reviewed local install (package `ecc-agentshield`, binary `agentshield`)\n"
            "agentshield --version\n\n"
            "# Install a pinned, reviewed release (record version, source and integrity)\n"
            "npm install --save-dev ecc-agentshield@1.6.0\n\n"
            "# Or run the pinned reviewed release explicitly (never an unversioned npx download)\n"
            "npx --yes ecc-agentshield@1.6.0 scan .",
        ),
    ]
    updated = text
    for old, new in replacements:
        updated = updated.replace(old, new)
    updated = updated.replace("npx ecc-agentshield scan", "agentshield scan")
    updated = updated.replace("npx ecc-agentshield init", "agentshield init")
    updated = updated.replace(
        "Scaffold a new secure `.opencode/` configuration from scratch:",
        "Scaffold Claude-style config files from scratch (for OpenCode, also update `opencode.json`):",
    )
    if "## Reviewed install" not in updated:
        updated = updated.rstrip() + (
            "\n\n## Reviewed install\n\n"
            "Use the npm package `ecc-agentshield@1.6.0` (source "
            "`https://github.com/affaan-m/agentshield`, integrity "
            "`sha512-lpeHG96DtEn7ofq7Iiyvq29piQOwParaiZOdDB206i4ZeCL4yjwT6xN5BSGI4yhCEAN0eO0f9F9hxHLBuRqf/g==`). "
            "Check `agentshield --version`, record the version/source/integrity in the audit handoff, "
            "and avoid unversioned one-shot downloads.\n"
        )
    return updated


def convert_command(src, known):
    meta, body = split_frontmatter(src.read_text())
    out = {}
    if meta.get("description"):
        out["description"] = meta["description"]
    agent = meta.get("agent")
    if agent:
        agent = str(agent).removeprefix("ecc:")
        if agent in known["agents"]:
            out["agent"] = agent
    if meta.get("subtask") or meta.get("subagent"):
        out["subagent"] = True
    body = adapt_command_body(rewrite_paths(body, known))
    if src.name == "security-scan.md":
        body = adapt_security_scan(body)
    return join_frontmatter(out, body)


def convert_commands(ecc, out, known, root_commands):
    written = 0
    for src in sorted((ecc / "commands").glob("*.md")):
        (out / "commands" / src.name).write_text(convert_command(src, known))
        written += 1
    # Commands ECC only ships in OpenCode form.
    for src in sorted((ecc / ".opencode" / "commands").glob("*.md")):
        if src.name in root_commands:
            continue
        (out / "commands" / src.name).write_text(convert_command(src, known))
        written += 1
    return written


def convert_skills(ecc, out):
    config = json.loads((ecc / ".opencode" / "opencode.json").read_text())
    curated = {
        m.group(1)
        for entry in config.get("instructions", [])
        if (m := re.match(r"skills/([^/]+)/SKILL\.md$", entry))
    }
    copied = 0
    for src in sorted((ecc / "skills").iterdir()):
        if not src.is_dir():
            continue
        dst = out / "skills" / src.name
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=SKIP_COPY)
        skill_file = dst / "SKILL.md"
        if src.name not in curated and skill_file.is_file():
            text = skill_file.read_text()
            head = text.split("---", 2)[1] if text.startswith("---\n") else ""
            if "disable-model-invocation:" not in head:
                skill_file.write_text(text.replace("---\n", "---\ndisable-model-invocation: true\n", 1))
        if src.name == "security-scan" and skill_file.is_file():
            skill_file.write_text(adapt_security_scan_skill(skill_file.read_text()))
        copied += 1
    return copied, len(curated)


def convert_instructions(ecc, out):
    src = ecc / ".opencode" / "instructions" / "INSTRUCTIONS.md"
    dst = out / "instructions" / "INSTRUCTIONS.md"
    dst.parent.mkdir(parents=True, exist_ok=True)
    text = src.read_text()
    if "## Converted ECC catalog in this repo" not in text:
        text = text.rstrip() + "\n" + ADDENDUM
    dst.write_text(text)


def replace_in_file(path, replacements):
    if not path.is_file():
        return
    text = path.read_text()
    updated = text
    for old, new in replacements:
        updated = updated.replace(old, new)
    if updated != text:
        path.write_text(updated)


def patch_runtime(out):
    """Keep vendored ECC scripts aligned with this repo's .opencode project dir."""
    replace_in_file(
        out / "scripts" / "hooks" / "hookify-runtime.js",
        [
            ("'.claude'", "'.opencode'"),
            (":(icase,glob).claude/hookify.*.local.md", ":(icase,glob).opencode/hookify.*.local.md"),
        ],
    )
    replace_in_file(
        out / "scripts" / "lib" / "package-manager.js",
        [
            ("Project-specific config (in .claude/package-manager.json)", "Project-specific config (in .opencode/package-manager.json)"),
            ("path.join(projectDir, '.claude', 'package-manager.json')", "path.join(projectDir, '.opencode', 'package-manager.json')"),
            ("path.join(projectDir, '.claude')", "path.join(projectDir, '.opencode')"),
        ],
    )
    replace_in_file(
        out / "scripts" / "setup-package-manager.js",
        [
            ("saves to .claude/package-manager.json", "saves to .opencode/package-manager.json"),
            ("Saved to: .claude/package-manager.json", "Saved to: .opencode/package-manager.json"),
        ],
    )
    replace_in_file(
        out / "scripts" / "hooks" / "plan-canvas-sessions.js",
        [
            ("node scripts/plan-canvas.js", "node .opencode/scripts/plan-canvas.js"),
            ("node scripts/ui-canvas.js", "node .opencode/scripts/ui-canvas.js"),
        ],
    )


def copy_runtime(ecc, out):
    for name in ("plugins", "tools"):
        shutil.copytree(ecc / ".opencode" / name, out / name, dirs_exist_ok=True, ignore=SKIP_COPY)
    for name in RUNTIME_DIRS:
        src = ecc / name
        if src.is_dir():
            dst = out / name
            # Replace vendored runtime dirs cleanly so removed upstream files do not linger.
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=SKIP_COPY)
    # ECC's scripts are CommonJS; .opencode/package.json is type: module for the plugin.
    (out / "scripts" / "package.json").write_text('{\n  "type": "commonjs"\n}\n')
    patch_runtime(out)

    pkg = {}
    src_pkg = ecc / ".opencode" / "package.json"
    if src_pkg.is_file():
        pkg = json.loads(src_pkg.read_text())
    elif (out / "package.json").is_file():
        pkg = json.loads((out / "package.json").read_text())
    deps = dict(pkg.get("dependencies", {}))
    runtime_deps = {}
    root_pkg_file = ecc / "package.json"
    if root_pkg_file.is_file():
        root_pkg = json.loads(root_pkg_file.read_text())
        for name, version in root_pkg.get("dependencies", {}).items():
            deps.setdefault(name, version)
            runtime_deps[name] = deps[name]
    pkg["dependencies"] = deps
    (out / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")
    for name in ("tsconfig.json",):
        src = ecc / ".opencode" / name
        if src.is_file():
            shutil.copy2(src, out / name)
    return dict(deps)


def ecc_version(ecc):
    version_file = ecc / "VERSION"
    if version_file.is_file() and version_file.read_text().strip():
        return version_file.read_text().strip()
    pkg = ecc / "package.json"
    if pkg.is_file():
        return json.loads(pkg.read_text()).get("version", "unknown")
    return "unknown"


def ecc_commit(ecc):
    try:
        proc = subprocess.run(
            ["git", "-C", str(ecc), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return proc.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_manifest(ecc, out, counts, runtime_deps):
    manifest = {
        "schema": 1,
        "source": ECC_REPO,
        "ecc_version": ecc_version(ecc),
        "ecc_commit": ecc_commit(ecc),
        "generated_by": "factory/convert_ecc.py",
        "counts": counts,
        "model_aliases": MODEL_ALIASES,
        "runtime": {
            "scripts": ".opencode/scripts",
            "dependencies": runtime_deps,
            "metadata_dirs": list(RUNTIME_DIRS),
        },
    }
    (out / "ecc-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def convert(ecc, out=OUT):
    if not (ecc / "agents").is_dir() or not (ecc / "commands").is_dir():
        raise ValueError(f"not an ECC checkout: {ecc}")
    root_commands = {p.name for p in (ecc / "commands").glob("*.md")}
    known = {
        "skills": {p.name for p in (ecc / "skills").iterdir() if p.is_dir()},
        "agents": {p.stem for p in (ecc / "agents").glob("*.md")},
        "commands": {Path(name).stem for name in root_commands}
        | {p.stem for p in (ecc / ".opencode" / "commands").glob("*.md")},
        "root_commands": root_commands,
    }
    for sub in ("agents", "commands", "skills", "rules", "instructions"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    agents = convert_agents(ecc, out, known)
    commands = convert_commands(ecc, out, known, known["root_commands"])
    skills, curated = convert_skills(ecc, out)
    shutil.copytree(ecc / "rules", out / "rules", dirs_exist_ok=True, ignore=SKIP_COPY)
    if (ecc / "LICENSE").is_file():
        shutil.copy2(ecc / "LICENSE", out / "ECC-LICENSE")
    convert_instructions(ecc, out)
    runtime_deps = copy_runtime(ecc, out)
    counts = {
        "agents": agents,
        "commands": commands,
        "skills": skills,
        "advertised_skills": curated,
        "rules": len(list((out / "rules").rglob("*.md"))),
        "scripts": len([p for p in (out / "scripts").rglob("*") if p.is_file()]),
    }
    manifest = write_manifest(ecc, out, counts, runtime_deps)
    return manifest


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    ecc = Path(sys.argv[1]).expanduser().resolve()
    try:
        manifest = convert(ecc, OUT)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    counts = manifest["counts"]
    print(
        f"converted {counts['agents']} agents, {counts['commands']} commands, "
        f"{counts['skills']} skills ({counts['advertised_skills']} auto-listed), "
        f"{counts['rules']} rules, {counts['scripts']} runtime files, "
        f"instructions + ECC {manifest['ecc_version']} ({manifest['ecc_commit']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
