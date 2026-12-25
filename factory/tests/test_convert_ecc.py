import json

import yaml

import convert_ecc


def _front(path):
    text = path.read_text()
    assert text.startswith("---\n")
    return yaml.safe_load(text.split("---", 2)[1]), text.split("---", 2)[2]


def test_convert_outputs_manifest_agents_commands_and_runtime(fake_ecc, tmp_path):
    out = tmp_path / "out"
    manifest = convert_ecc.convert(fake_ecc, out)

    assert manifest["ecc_version"] == "2.2.3"
    assert manifest["ecc_commit"] == "unknown"
    assert manifest["model_aliases"] == {
        "sonnet": "opencode/deepseek-v4.1-flash-free",
        "opus": "opencode/deepseek-v4.1-flash-free",
        "haiku": "opencode/hy4-flash-free",
    }
    assert manifest["counts"]["agents"] == 2
    assert manifest["counts"]["commands"] == 2
    assert manifest["counts"]["skills"] == 3
    assert manifest["counts"]["advertised_skills"] == 1
    assert manifest["counts"]["rules"] == 2
    # 5 fixture scripts + scripts/package.json generated for CommonJS.
    assert manifest["counts"]["scripts"] == 6
    assert manifest["runtime"]["dependencies"] == {
        "@iarna/toml": "2.2.5",
        "ajv": "8.20.0",
        "js-yaml": "5.5.0",
        "zod": "4.6.7",
    }
    assert json.loads((out / "ecc-manifest.json").read_text()) == manifest


def test_convert_maps_agent_models_permissions_and_paths(fake_ecc, tmp_path):
    out = tmp_path / "out"
    convert_ecc.convert(fake_ecc, out)

    planner_front, planner_body = _front(out / "agents" / "planner.md")
    assert planner_front["model"] == "opencode/deepseek-v4.1-flash-free"
    assert planner_front["mode"] == "subagent"
    assert planner_front["permission"]["bash"] == "allow"
    assert planner_front["permission"]["github_*"] == "allow"
    assert ".opencode/skills/tdd-workflow/SKILL.md" in planner_body

    quick_front, _ = _front(out / "agents" / "quick.md")
    assert quick_front["model"] == "opencode/hy4-flash-free"

    factory_agents = [p.name for p in (out / "agents").glob("*.md")]
    assert sorted(factory_agents) == ["planner.md", "quick.md"]


def test_convert_hides_non_curated_skills(fake_ecc, tmp_path):
    out = tmp_path / "out"
    convert_ecc.convert(fake_ecc, out)

    curated = (out / "skills" / "tdd-workflow" / "SKILL.md").read_text()
    hidden = (out / "skills" / "hidden-skill" / "SKILL.md").read_text()
    assert "disable-model-invocation" not in curated
    assert "disable-model-invocation: true" in hidden


def test_convert_adapts_command_bodies(fake_ecc, tmp_path):
    out = tmp_path / "out"
    convert_ecc.convert(fake_ecc, out)

    front, body = _front(out / "commands" / "plan.md")
    assert front == {"description": "Make a plan", "agent": "planner", "subagent": True}
    assert "AGENTS.md" in body and "CLAUDE.md" not in body
    assert ".claude" not in body
    assert ".opencode/plans/old.plan.md" in body
    assert 'ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-.opencode}"' in body
    assert "legacy resolver" not in body
    assert "legacy" not in body
    assert "const _r = process.env.CLAUDE_PLUGIN_ROOT || '.opencode';" in body
    assert "${CLAUDE_PLUGIN_ROOT:-.opencode}/scripts/hooks/quality-gate.js" in body
    assert "node .opencode/scripts/loop-status.js --json" in body
    assert "npx --package ecc-universal" not in body
    assert "ecc-plan-canvas" not in body
    assert "node .opencode/scripts/plan-canvas.js open file.md" in body
    assert "node .opencode/scripts/install-plan.js" in body
    assert ".opencode/skills/tdd-workflow/SKILL.md" in body
    # The prose phrase "other scripts/ examples" must not become a prefixed path.
    assert "other scripts/ examples" in body

    _, scan_body = _front(out / "commands" / "security-scan.md")
    assert "agentshield scan --path" in scan_body
    assert "npx --yes ecc-agentshield@1.6.0 scan" in scan_body
    assert "## OpenCode surfaces" in scan_body
    assert ".claude/" not in scan_body
    assert "opencode.json" in scan_body

    skill = (out / "skills" / "security-scan" / "SKILL.md").read_text()
    assert "Audit your OpenCode configuration" in skill
    assert "agentshield scan" in skill
    assert "npx ecc-agentshield scan" not in skill
    assert "npx --yes ecc-agentshield@1.6.0 scan" in skill
    assert "CLAUDE.md" not in skill
    assert "## Reviewed install" in skill
    assert ".claude/" not in skill


def test_convert_patches_runtime_paths_and_package_json(fake_ecc, tmp_path):
    out = tmp_path / "out"
    convert_ecc.convert(fake_ecc, out)

    hookify = (out / "scripts" / "hooks" / "hookify-runtime.js").read_text()
    assert ".claude" not in hookify
    assert "'.opencode'" in hookify
    assert ".opencode/hookify.*.local.md" in hookify

    pm = (out / "scripts" / "lib" / "package-manager.js").read_text()
    assert ".claude" not in pm
    assert ".opencode/package-manager.json" in pm
    assert "path.join(projectDir, '.opencode')" in pm

    canvas = (out / "scripts" / "hooks" / "plan-canvas-sessions.js").read_text()
    assert "node .opencode/scripts/plan-canvas.js" in canvas
    assert "node .opencode/scripts/ui-canvas.js" in canvas

    assert json.loads((out / "scripts" / "package.json").read_text()) == {"type": "commonjs"}
    deps = json.loads((out / "package.json").read_text())["dependencies"]
    assert deps["@iarna/toml"] == "2.2.5"
    assert deps["zod"] == "4.6.7"

    instructions = (out / "instructions" / "INSTRUCTIONS.md").read_text()
    assert "Converted ECC catalog in this repo" in instructions
    assert (out / "ECC-LICENSE").read_text() == "MIT\n"
    assert (out / ".claude-plugin" / "marketplace.json").is_file()
    assert (out / "manifests" / "install-modules.json").is_file()
