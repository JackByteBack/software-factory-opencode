import sys
from pathlib import Path

import pytest

FACTORY_DIR = Path(__file__).resolve().parent.parent
if str(FACTORY_DIR) not in sys.path:
    sys.path.insert(0, str(FACTORY_DIR))


@pytest.fixture
def fake_ecc(tmp_path):
    """Minimal affaan-m/ECC checkout covering converter behavior."""
    ecc = tmp_path / "ECC"
    for folder in ("agents", "commands", "skills", "rules/common", "rules/typescript"):
        (ecc / folder).mkdir(parents=True)
    (ecc / "VERSION").write_text("2.2.3\n")
    (ecc / "LICENSE").write_text("MIT\n")
    (ecc / "package.json").write_text(
        '{"dependencies": {"@iarna/toml": "2.2.5", "ajv": "8.20.0", "js-yaml": "5.5.0"}}'
    )

    (ecc / "agents" / "planner.md").write_text(
        "---\n"
        "name: planner\n"
        "description: Plans work\n"
        "tools: Read, Grep, Bash, mcp__github__list_issues\n"
        "model: sonnet\n"
        "---\n"
        "Read skills/tdd-workflow/SKILL.md and agents/reviewer.md.\n"
    )
    (ecc / "agents" / "quick.md").write_text(
        "---\n"
        "name: quick\n"
        "description: Quick helper\n"
        "tools: Read\n"
        "model: haiku\n"
        "---\n"
        "Body\n"
    )

    (ecc / "commands" / "plan.md").write_text(
        "---\n"
        "description: Make a plan\n"
        "agent: ecc:planner\n"
        "subtask: true\n"
        "argument-hint: <task>\n"
        "---\n"
        "Read CLAUDE.md and .claude/plans/old.plan.md.\n"
        "ECC_ROOT=\"$(node -e \"console.log('legacy resolver')\")\"\n"
        "node -e \"const _r = (function(){ return 'legacy'; })(); require(_r + '/scripts/lib/x.js')\"\n"
        "node \"${CLAUDE_PLUGIN_ROOT}/scripts/hooks/quality-gate.js\"\n"
        "ecc loop-status --json\n"
        "npx --package ecc-universal ecc loop-status\n"
        "node ./scripts/install-plan.js\n"
        "ecc-plan-canvas open file.md\n"
        "See skills/tdd-workflow/SKILL.md and other scripts/ examples.\n"
    )
    (ecc / "commands" / "security-scan.md").write_text(
        "---\n"
        "description: Scan\n"
        "agent: security-reviewer\n"
        "---\n"
        "Use a `.claude/` path, a repo root, or a checked-in template directory.\n"
        "```bash\n"
        'npx ecc-agentshield scan --path "<path>" --format "<format>" --min-severity "<level>"\n'
        "```\n"
    )

    (ecc / "skills" / "tdd-workflow").mkdir()
    (ecc / "skills" / "tdd-workflow" / "SKILL.md").write_text("---\nname: tdd-workflow\ndescription: TDD\n---\nBody\n")
    (ecc / "skills" / "hidden-skill").mkdir()
    (ecc / "skills" / "hidden-skill" / "SKILL.md").write_text("---\nname: hidden-skill\ndescription: Hidden\n---\nBody\n")
    (ecc / "skills" / "security-scan").mkdir()
    (ecc / "skills" / "security-scan" / "SKILL.md").write_text(
        "---\nname: security-scan\ndescription: Scan your Claude Code configuration (.claude/ directory)\n---\n"
        "Audit your Claude Code configuration with CLAUDE.md and `.claude/settings.json`.\n"
        "# Check for a local, global, or cached copy without installing\n"
        "npx --no-install ecc-agentshield --version\n\n"
        "# Install globally (recommended)\n"
        "npm install -g ecc-agentshield\n\n"
        "# Or run directly via npx (no install needed)\n"
        "npx ecc-agentshield scan .\n"
        "```bash\nnpx ecc-agentshield scan .\n```\n"
    )
    (ecc / "rules" / "common" / "style.md").write_text("# Style\n")
    (ecc / "rules" / "typescript" / "types.md").write_text("# Types\n")

    op = ecc / ".opencode"
    (op / "instructions").mkdir(parents=True)
    (op / "instructions" / "INSTRUCTIONS.md").write_text("# ECC instructions\n")
    (op / "plugins").mkdir()
    (op / "plugins" / "ecc-hooks.ts").write_text("export const Hooks = {};\n")
    (op / "tools").mkdir()
    (op / "tools" / "index.ts").write_text("export const tools = {};\n")
    (op / "commands").mkdir()
    (op / "package.json").write_text(
        '{"name": "ecc-universal", "version": "2.2.3", "type": "module", '
        '"dependencies": {"zod": "4.6.7"}}'
    )
    (op / "opencode.json").write_text(
        '{"instructions": ["skills/tdd-workflow/SKILL.md"]}'
    )

    for folder in ("scripts/hooks", "scripts/lib", "manifests", "schemas", "contexts", "hooks", ".claude-plugin"):
        (ecc / folder).mkdir(parents=True)
    (ecc / "scripts" / "lib" / "utils.js").write_text("module.exports = {};\n")
    (ecc / "scripts" / "hooks" / "quality-gate.js").write_text("// quality gate\n")
    (ecc / "scripts" / "hooks" / "hookify-runtime.js").write_text(
        "const rulesDir = path.join(path.resolve(projectRoot), '.claude');\n"
        "['-C', projectRoot, 'ls-files', '-z', '--', ':(icase,glob).claude/hookify.*.local.md'];\n"
    )
    (ecc / "scripts" / "lib" / "package-manager.js").write_text(
        "// Project-specific config (in .claude/package-manager.json)\n"
        "path.join(projectDir, '.claude', 'package-manager.json');\n"
        "path.join(projectDir, '.claude');\n"
    )
    (ecc / "scripts" / "hooks" / "plan-canvas-sessions.js").write_text(
        "// node scripts/plan-canvas.js open\n// node scripts/ui-canvas.js open\n"
    )
    (ecc / "manifests" / "install-modules.json").write_text("{}\n")
    (ecc / "schemas" / "agent.schema.json").write_text("{}\n")
    (ecc / "contexts" / "rules.md").write_text("# Context\n")
    (ecc / "hooks" / "hooks.json").write_text("{}\n")
    (ecc / ".claude-plugin" / "marketplace.json").write_text("{}\n")
    return ecc
