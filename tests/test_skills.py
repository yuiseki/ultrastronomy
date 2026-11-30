"""Skills follow the Agent Skills specification (https://agentskills.io/specification)."""

import re
from pathlib import Path

import pytest

SKILLS = sorted((Path(__file__).resolve().parents[1] / ".agents" / "skills").glob("*/SKILL.md"))
# What each skill must cover, by the heading that covers it.
SECTIONS = ["When to use", "Inputs", "Tools and data", "Success", "Typical failures", "Verification", "Example"]


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert match, f"{path}: no YAML frontmatter"
    return dict(line.split(": ", 1) for line in match.group(1).splitlines())


def test_there_are_skills():
    assert SKILLS


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_follows_the_specification(path):
    meta = frontmatter(path)
    name = meta["name"]
    assert name == path.parent.name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and len(name) <= 64
    assert 1 <= len(meta["description"]) <= 1024
    assert len(meta.get("compatibility", "x")) <= 500
    assert len(path.read_text(encoding="utf-8").splitlines()) <= 500


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_says_when_how_and_how_to_check(path):
    text = path.read_text(encoding="utf-8")
    for heading in SECTIONS:
        assert f"## {heading}" in text, f"{path.parent.name} has no '{heading}' section"
    assert "Use when" in frontmatter(path)["description"] or "Use before" in frontmatter(path)["description"]


def test_agents_md_names_every_skill():
    agents = (Path(__file__).resolve().parents[1] / "AGENTS.md").read_text(encoding="utf-8")
    for path in SKILLS:
        assert path.parent.name in agents


ROOT = Path(__file__).resolve().parents[1]
EVERYTHING = sorted((ROOT / ".agents" / "skills").rglob("*.md"))


def test_the_situations_agents_met_have_a_skill():
    names = {p.parent.name for p in SKILLS}
    assert {"ultra-troubleshoot", "ultra-explain", "ultra-verify-record", "ultra-read-results",
            "ultra-follow-up", "ultra-new-mission", "ultra-prior-work"} <= names


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_stays_short_and_links_its_references(path):
    text = path.read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 200, "move detail into references/"
    for ref in sorted(path.parent.glob("references/*.md")):
        assert f"references/{ref.name}" in text, f"{ref.name} is not linked from SKILL.md"
    for link in re.findall(r"\]\((references/[^)]+)\)", text):
        assert (path.parent / link).exists(), f"{link} does not exist"


def test_every_gate_is_explained():
    gates = set(re.findall(r'_gate\("([a-z_]+)"', (ROOT / "src/ultrastronomy/gates.py").read_text(encoding="utf-8")))
    text = (ROOT / ".agents/skills/ultra-report/references/gates.md").read_text(encoding="utf-8")
    assert gates and not {g for g in gates if f"`{g}`" not in text}


def test_skills_name_only_commands_that_exist():
    from ultrastronomy import cli
    known = set(re.findall(r'add_parser\("([a-z]+)"', Path(cli.__file__).read_text(encoding="utf-8")))
    known |= set(re.findall(r'^        \("([a-z]+)", cmd_', Path(cli.__file__).read_text(encoding="utf-8"), re.M))
    for path in EVERYTHING:
        used = set(re.findall(r"`(?:uv run )?ultra ([a-z]+)", path.read_text(encoding="utf-8")))
        assert used <= known, f"{path}: unknown commands {used - known}"


def test_skills_quote_messages_the_program_really_prints():
    """A troubleshooting table that quotes a message the program no longer prints sends agents nowhere."""
    source = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "src/ultrastronomy").glob("*.py"))
    text = (ROOT / ".agents/skills/ultra-troubleshoot/SKILL.md").read_text(encoding="utf-8")
    quoted = re.findall(r'^\| "([^"]+)"', text, re.M)
    assert len(quoted) >= 8
    assert not [q for q in quoted if q not in source]
