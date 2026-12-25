import json

import pytest

import doctor

MCP = ["rea", "context7", "playwright", "github", "repomix", "graphify", "dembrandt", "awwwards", "supabase", "neon"]
PLACEHOLDER = "Fill it in."


def _factory_agent(name):
    mode = "primary" if name == "factory" else "subagent"
    perms = "\n".join(f'  "{server}_*": allow' for server in MCP)
    return (
        "---\n"
        f"description: {name} agent\n"
        f"mode: {mode}\n"
        "permission:\n"
        "  read: allow\n"
        f"{perms}\n"
        "---\n"
        f"# {name}\n"
    )


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def build_repo(tmp_path):
    repo = tmp_path / "repo"
    _write(repo / "README.md", "![overview](docs/images/factory-overview.svg)\n")
    _write(repo / "docs" / "images" / "factory-overview.svg", "<svg/>\n")
    _write(repo / "AGENTS.md", "# Project\n")
    _write(repo / "factory" / "backlog.md", "# Backlog\n")
    _write(repo / "factory" / "dashboard.html", "<html></html>\n")
    _write(repo / ".gitignore", "factory/jobs/*\n")
    _write(repo / ".opencode" / "commands" / "factory.md", "---\nagent: factory\n---\n$ARGUMENTS\n")

    agents_dir = repo / ".opencode" / "agents"
    agents = ["factory", "spec-writer", "builder", "reviewer-security", "reviewer-ui", "reviewer-ux", "reviewer-code", "approver"]
    for name in agents:
        _write(agents_dir / f"{name}.md", _factory_agent(name))
    _write(
        agents_dir / "planner.md",
        "---\ndescription: Plan\nmode: subagent\nmodel: opencode/deepseek-v4.1-flash-free\npermission:\n  read: allow\n---\nBody\n",
    )

    _write(
        repo / ".opencode" / "commands" / "plan.md",
        "---\ndescription: Plan\nauthor: x\n---\n"
        "Run `node .opencode/scripts/plan.js`\n",
    )
    _write(
        repo / ".opencode" / "skills" / "tdd-workflow" / "SKILL.md",
        "---\nname: tdd-workflow\ndescription: TDD\n---\nBody\n",
    )
    _write(
        repo / ".opencode" / "skills" / "hidden-skill" / "SKILL.md",
        "---\nname: hidden-skill\ndescription: Hidden\ndisable-model-invocation: true\n---\nBody\n",
    )
    _write(repo / ".opencode" / "rules" / "common" / "style.md", "# Style\n")
    _write(repo / ".opencode" / "rules" / "typescript" / "types.md", "# Types\n")
    _write(repo / ".opencode" / "instructions" / "INSTRUCTIONS.md", "# Instructions\n")
    _write(repo / ".opencode" / "plugins" / "ecc-hooks.ts", "export {};\n")
    _write(repo / ".opencode" / "tools" / "index.ts", "export {};\n")
    _write(repo / ".opencode" / "ECC-LICENSE", "MIT\n")

    scripts = repo / ".opencode" / "scripts"
    files = [
        "lib/utils.js",
        "lib/resolve-ecc-root.js",
        "hooks/skill-run-tracker.js",
        "hooks/hookify-runtime.js",
        "ecc.js",
        "plan.js",
    ]
    for rel in files:
        _write(scripts / rel, "// stub\n")
    _write(scripts / "package.json", '{"type": "commonjs"}\n')
    script_count = len(files) + 1
    _write(repo / ".opencode" / "manifests" / "install-modules.json", "{}\n")
    _write(repo / ".opencode" / "schemas" / "agent.schema.json", "{}\n")
    _write(
        repo / ".opencode" / "package.json",
        json.dumps(
            {
                "name": "ecc-universal",
                "version": "2.2.3",
                "dependencies": {
                    "@iarna/toml": "2.2.5",
                    "ajv": "8.20.0",
                    "js-yaml": "5.5.0",
                    "sql.js": "1.16.0",
                    "zod": "4.6.7",
                },
            }
        ),
    )
    _write(
        repo / ".opencode" / "ecc-manifest.json",
        json.dumps(
            {
                "schema": 1,
                "source": "https://github.com/affaan-m/ECC",
                "ecc_version": "2.2.3",
                "ecc_commit": "88e768f",
                "generated_by": "factory/convert_ecc.py",
                "counts": {
                    "agents": 1,
                    "commands": 1,
                    "skills": 2,
                    "advertised_skills": 1,
                    "rules": 2,
                    "scripts": script_count,
                },
                "model_aliases": {
                    "sonnet": "opencode/deepseek-v4.1-flash-free",
                    "opus": "opencode/deepseek-v4.1-flash-free",
                    "haiku": "opencode/hy4-flash-free",
                },
                "runtime": {
                    "scripts": ".opencode/scripts",
                    "dependencies": {
                        "@iarna/toml": "2.2.5",
                        "ajv": "8.20.0",
                        "js-yaml": "5.5.0",
                        "sql.js": "1.16.0",
                        "zod": "4.6.7",
                    },
                    "metadata_dirs": ["scripts", "manifests", "schemas", "contexts", "hooks", ".claude-plugin"],
                },
            }
        ),
    )

    opencode = {
        "instructions": [
            ".opencode/instructions/INSTRUCTIONS.md",
            ".opencode/rules/common/*.md",
            ".opencode/rules/typescript/*.md",
        ],
        "mcp": {server: {"type": "local", "command": ["true"]} for server in MCP},
        "agent": {name: {"model": "opencode/deepseek-v4.1-flash-free"} for name in agents},
    }
    _write(repo / "opencode.json", json.dumps(opencode))
    return repo


@pytest.fixture
def fake_repo(tmp_path, monkeypatch):
    repo = build_repo(tmp_path)
    monkeypatch.setattr(doctor, "ROOT", repo)
    monkeypatch.setattr(doctor, "ECC_AGENTS", 1)
    monkeypatch.setattr(doctor, "ECC_COMMANDS", 1)
    monkeypatch.setattr(doctor, "ECC_SKILLS", 2)
    monkeypatch.setattr(doctor, "ECC_ADVERTISED_SKILLS", 1)
    monkeypatch.setattr(doctor, "ECC_RULES", 2)
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)
    return repo


def test_doctor_passes_on_complete_repo(fake_repo):
    assert doctor.main() == 0


def test_doctor_fails_on_stale_claude_plugin_root(fake_repo):
    cmd = fake_repo / ".opencode" / "commands" / "plan.md"
    cmd.write_text(cmd.read_text() + "\n${CLAUDE_PLUGIN_ROOT}/scripts/x.js\n")
    assert doctor.main() == 1
    assert any("CLAUDE_PLUGIN_ROOT" in e for e in doctor.errors)


def test_doctor_fails_on_project_claude_path(fake_repo):
    cmd = fake_repo / ".opencode" / "commands" / "plan.md"
    cmd.write_text(cmd.read_text() + "\nSee .claude/plans/old.md\n")
    assert doctor.main() == 1
    assert any(".claude/" in e for e in doctor.errors)


def test_doctor_fails_on_unmapped_agent_model(fake_repo):
    agent = fake_repo / ".opencode" / "agents" / "planner.md"
    agent.write_text(agent.read_text().replace("opencode/deepseek-v4.1-flash-free", "sonnet"))
    assert doctor.main() == 1
    assert any("Claude model alias" in e for e in doctor.errors)


def test_doctor_fails_on_manifest_drift(fake_repo):
    manifest_path = fake_repo / ".opencode" / "ecc-manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["ecc_version"] = "0.0.0"
    manifest["counts"]["skills"] = 999
    manifest_path.write_text(json.dumps(manifest))
    assert doctor.main() == 1
    assert any("version" in e for e in doctor.errors)
    assert any("counts.skills" in e for e in doctor.errors)


def test_doctor_fails_on_missing_runtime_script(fake_repo):
    (fake_repo / ".opencode" / "scripts" / "ecc.js").unlink()
    assert doctor.main() == 1
    assert any("ecc.js" in e for e in doctor.errors)


def test_doctor_fails_on_unadapted_upstream_cli_call(fake_repo):
    cmd = fake_repo / ".opencode" / "commands" / "plan.md"
    cmd.write_text(cmd.read_text() + "\nnpx --package ecc-universal ecc loop-status\n")
    assert doctor.main() == 1
    assert any("upstream ECC CLI" in e for e in doctor.errors)
