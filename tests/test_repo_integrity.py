"""Repository manifest, agent, skill, and documentation integrity tests."""
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

CASE_TYPE_SKILLS = [
    "anticipatory-bail-draft",
    "application-draft",
    "bail-draft",
    "bnss-313-statement-draft",
    "criminal-complaint-draft",
    "criminal-revision-draft",
    "petition-draft",
    "plaint-ws-draft",
    "pleadings-draft",
    "specific-relief-suit-draft",
]

AGENTS = ["reader", "format", "drafter", "verifier", "refiner", "overseer"]

EXEMPLARS = [
    "andhra-pradesh-telangana.md",
    "bihar-jharkhand.md",
    "delhi.md",
    "gujarat.md",
    "jammu-kashmir-ladakh.md",
    "karnataka.md",
    "kerala.md",
    "madhya-pradesh-chhattisgarh.md",
    "maharashtra.md",
    "north-east-states.md",
    "odisha.md",
    "punjab-haryana-chandigarh.md",
    "rajasthan.md",
    "tamil-nadu.md",
    "uttar-pradesh-uttarakhand.md",
    "west-bengal.md",
]


def test_plugin_manifest_and_changelog_sync():
    plugin = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    for key in ("name", "version", "description", "repository"):
        assert key in plugin
    assert isinstance(plugin["repository"], str)
    assert "(shipping in v0.2.0)" not in plugin["description"]

    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(r"^## \[([^\]]+)\]", changelog, re.MULTILINE)
    assert match is not None
    assert plugin["version"] == match.group(1)


def test_requirements_declares_python_docx():
    req = (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "python-docx" in req


def test_agents_inputs_and_safety_conventions():
    for agent in AGENTS:
        path = REPO_ROOT / "agents" / agent / f"{agent}.md"
        assert path.exists(), f"Missing agent: {path}"

    for agent in ("format", "drafter", "verifier", "refiner", "overseer"):
        text = (REPO_ROOT / "agents" / agent / f"{agent}.md").read_text(encoding="utf-8")
        assert "state-config.md" in text, f"{agent}.md missing state-config.md"

    reader = (REPO_ROOT / "agents" / "reader" / "reader.md").read_text(encoding="utf-8")
    assert "textutil" not in reader
    assert "~/.claude/working-copies/" not in reader
    assert "untrusted data" in reader

    format_md = (REPO_ROOT / "agents" / "format" / "format.md").read_text(encoding="utf-8")
    assert "STYLE.FAIL_STOP" not in format_md

    overseer = (REPO_ROOT / "agents" / "overseer" / "overseer.md").read_text(encoding="utf-8")
    assert "final-draft.md" in overseer
    assert "Section 480 BNSS / 437 CrPC" in overseer


def test_case_type_skills_and_statute_consistency():
    for skill in CASE_TYPE_SKILLS:
        skill_dir = REPO_ROOT / "skills" / skill
        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        assert (skill_dir / "format-from-user.md").exists()
        assert "Fail-stop until populated" not in skill_md

    rev = (REPO_ROOT / "skills" / "criminal-revision-draft" / "SKILL.md").read_text(encoding="utf-8")
    assert "Sections 438 and 440" in rev

    bail = (REPO_ROOT / "skills" / "bail-draft" / "SKILL.md").read_text(encoding="utf-8")
    assert "Section 478 BNSS / Section 436 CrPC" in bail
    assert "Section 485 BNSS / Section 441 CrPC" in bail

    petition = (REPO_ROOT / "skills" / "petition-draft" / "SKILL.md").read_text(encoding="utf-8")
    assert "Section 144 BNSS (corresponding to Section 125 CrPC)" in petition


def test_state_exemplars_and_readme_accuracy():
    for name in EXEMPLARS:
        assert (REPO_ROOT / "state-config" / "exemplars" / name).exists()

    wb = (REPO_ROOT / "state-config" / "exemplars" / "west-bengal.md").read_text(encoding="utf-8")
    assert "West Bengal Court-Fees Act, 1970" in wb

    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "case-facts-questions.md" not in readme
    assert "Reader agent invokes the gateway" not in readme
    assert "Cloud LLM vendors never see your client's real PII" not in readme
