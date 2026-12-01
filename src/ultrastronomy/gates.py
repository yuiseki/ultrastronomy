"""Gates: checks a run must pass before its record is shared.

What the gates are for: catching the mistakes of an agent that is trying to
do the right thing, and making a reviewer's check a single command. They
recompute every number from the data instead of trusting what is stored.

What they are not: a defence against someone who edits files by hand to
deceive. A record is only as good as its recomputation by another person
from data they fetched themselves (`ultra verify --refetch`).

A gate never repairs anything, and thresholds are not loosened to pass.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from . import candidates as C
from . import compute_cache as CC
from .pipelines import pipeline
from .run import changed_since_lock, file_sha256, parse_time, read_json

CLAIM_KINDS = {"inferred", "unverified"}
REPORT_SECTIONS = ["Measured", "Inferred", "Not verified"]
# The identifiers of every mission: ZTF alert objects, the demo's synthetic ones,
# VSX entries and ZTF data-release sources.
OBJECT_ID = re.compile(r"ZTF\d{2}[a-z]{7}|SYN-[A-Z]+-\d{3}|VSX-\d+|ZTFDR-\d+")
# A lint, not a guarantee: it catches the common ways of announcing a find and
# is easy to evade on purpose. It cannot tell a denial from an announcement.
ANNOUNCEMENT = re.compile(
    r"\b(discover\w*|confirm\w*|novel|bona fide|genuine|proven|proof|"
    r"(previously|hitherto) (unknown|uncatalogu?ed|unreported)|newly (found|identified|detected)|"
    r"new (object|transient|tde|source|planet|star|class|event)|"
    r"(for the )?first (time|detection|observation)|verified as|establish(es|ed)? (it|this|that)|"
    r"we (report|announce|present) a)\b", re.IGNORECASE)


def _plain(text: str) -> str:
    """Text with formatting tricks removed, so that the lint sees the words."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    text = "".join("-" if unicodedata.category(c) == "Pd" else c for c in text)   # every kind of dash is a hyphen
    return re.sub(r"\s+", " ", re.sub(r"[*_`~]", "", text))


def announcement_words(texts: list[str]) -> list[str]:
    return sorted({m.group(0).lower() for text in texts for m in ANNOUNCEMENT.finditer(_plain(text))})


def markup_problems(section: str) -> list[str]:
    """Markdown an agent's section may not use: anything that shows a reader text the gates do not read as text."""
    problems = []
    if re.search(r"[\[\]<>|]", section):
        problems.append("links, images, HTML and tables are not allowed (the characters [ ] < > |)")
    for line in section.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") and not stripped.startswith("### "):
            problems.append("only '### ' sub-headings are allowed")
        if re.fullmatch(r"(=+|-{2,}|_{3,}|\*{3,})", stripped):
            problems.append("underlined headings and rules are not allowed")
        if line.startswith("    ") or line.startswith("\t") or stripped.startswith("```"):
            problems.append("code blocks are not allowed")
    return sorted(set(problems))


def report_sections(text: str) -> list[tuple[str, str]]:
    """(heading, body) for every '## ' heading at the start of a line, in order."""
    out, heading, body = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if heading is not None:
                out.append((heading, "\n".join(body).strip()))
            heading, body = line[3:].strip(), []
        elif heading is not None:
            body.append(line)
    if heading is not None:
        out.append((heading, "\n".join(body).strip()))
    return out


def _gate(name, passed, detail=""):
    return {"gate": name, "passed": bool(passed), "detail": "" if passed else detail}


def run_gates(run: Path, mission: dict, cache: Path | None = None, *, use_cache: bool = False) -> list[dict]:
    gates = []
    for name in ("plan.json", "plan.lock", "log.jsonl"):
        if not (run / name).exists():
            return [_gate("plan_locked", False, f"{name} is missing")]
    plan, lock = read_json(run / "plan.json"), read_json(run / "plan.lock")
    P = pipeline(mission)
    events = [json.loads(line) for line in (run / "log.jsonl").read_text(encoding="utf-8").splitlines()]

    # 1. The plan is the one that was locked.
    gates.append(_gate("plan_locked", file_sha256(run / "plan.json") == lock["plan_sha256"],
                       "plan.json differs from the hash in plan.lock"))

    # 2. The code and the mission files are the ones that were locked.
    changed = changed_since_lock(lock, mission)
    gates.append(_gate("code_unchanged", not changed,
                       f"differs from the lock: {changed}. To check this record, use commit "
                       f"{lock.get('git_commit') or '(not recorded)'}"))

    # 3. The log shows one lock, made before any data step. The log is written by
    #    the harness but lives next to the run, so this is evidence, not proof.
    names = [e["event"] for e in events]
    data_steps = [i for i, n in enumerate(names) if n in ("sample", "fetch", "evaluate")]
    one_lock = names.count("lock") == 1 and (not data_steps or names.index("lock") < data_steps[0])
    logged = next((e for e in events if e["event"] == "lock"), {})
    same = all(logged.get(k) == lock.get(k) for k in ("plan_sha256", "code_sha256", "locked_at"))
    gates.append(_gate("locked_once_before_data", one_lock and same,
                       f"the log has {names.count('lock')} lock events, a data step before the lock, "
                       "or a lock that differs from plan.lock"))
    words = announcement_words([str(plan.get(k, "")) for k in ("claim", "rationale", "failure_interpretation", "seen_before_lock")]
                               + [str(x) for x in plan.get("alternative_explanations", [])])
    gates.append(_gate("plan_wording", not words, f"announcement wording in plan.json: {words}"))

    if not ((run / "provenance.json").exists() and (run / "results.json").exists()):
        gates.append(_gate("results_present", False, "run `ultra fetch` and `ultra evaluate` first"))
        return gates
    provenance, results = read_json(run / "provenance.json"), read_json(run / "results.json")

    # 4. Every object was read after the lock.
    try:
        locked = parse_time(lock["locked_at"])
        early = [p["object_id"] for p in provenance if parse_time(p["accessed_at"]) < locked]
        gates.append(_gate("read_after_lock", not early, f"read before the lock: {early[:5]}"))
    except (ValueError, TypeError, KeyError) as e:
        gates.append(_gate("read_after_lock", False, f"a timestamp is not in the harness's format: {e}"))

    # 5. The data is here, matches its recorded hashes, and holds only allow-listed columns.
    try:
        objects = P.load_objects(plan, provenance, cache or Path("/nonexistent"))
    except FileNotFoundError:
        gates.append(_gate("data_matches_provenance", False,
                           "the data is not on this machine, so nothing below could be recomputed. "
                           "Run `ultra verify <record> --refetch --confirm`"))
        return gates
    except ValueError as e:
        gates.append(_gate("data_matches_provenance", False, str(e)))
        return gates
    gates.append(_gate("data_matches_provenance", True))
    extra = P.leaky_columns(objects)
    gates.append(_gate("no_leaky_columns", not extra, f"columns outside the allow-list in the data: {extra}"))

    # 6. The objects, their roles and their labels are the ones the locked plan
    #    gives. provenance.json is not trusted: the sample is derived again.
    try:
        expected = P.expected_sample(plan, mission, cache)
    except FileNotFoundError:
        gates.append(_gate("sample_matches_plan", False,
                           "the sampled weeks are not on this machine, so the sample could not be derived again. "
                           "Run `ultra verify <record> --refetch --confirm`"))
        return gates
    actual = [(p["object_id"], p["role"], p["label"], p["week"]) for p in provenance]
    problems = []
    if len(actual) != len(set(a[0] for a in actual)):
        problems.append("an object appears more than once")
    if sorted(actual) != sorted(expected):
        missing = sorted(set(expected) - set(actual))
        added = sorted(set(actual) - set(expected))
        problems.append(f"differs from the sample the plan gives; missing {len(missing)} {missing[:2]}, "
                        f"not in the plan's sample {len(added)} {added[:2]}")
    gates.append(_gate("sample_matches_plan", not problems, "; ".join(problems)))

    # 7. Recomputing from the data and the locked plan gives exactly the stored results.
    #    Local iteration may reuse a verified content-addressed compute cache;
    #    independent verification (`ultra verify`) always passes `use_cache=False`.
    again = None
    cc_key = None
    if use_cache:
        cc_key = CC.cache_key(
            plan_sha256=lock["plan_sha256"],
            code_sha256=lock["code_sha256"],
            provenance=provenance,
            plan=plan,
        )
        again = CC.get(CC.default_dir(), cc_key)
    if again is None:
        again = P.compute(objects, provenance, plan, mission)
        if use_cache and cc_key is not None:
            CC.put(CC.default_dir(), cc_key, again)
    differing = sorted(k for k in set(again) | set(results) if again.get(k) != results.get(k))
    gates.append(_gate("results_recomputed", not differing,
                       f"results.json differs from a recomputation in: {differing}. Run `ultra evaluate` again; do not edit it"))

    if "candidates" in again:
        cand_path = run / "candidates.json"
        if not cand_path.exists():
            gates.append(_gate("candidates_valid", False, "candidates.json is missing; run `ultra evaluate` again"))
        else:
            on_disk_cands = read_json(cand_path)
            c_probs = C.problems(on_disk_cands)
            same_cands = on_disk_cands == again["candidates"]
            detail = "; ".join(c_probs) if c_probs else ("" if same_cands else "candidates.json differs from recomputation")
            gates.append(_gate("candidates_valid", not c_probs and same_cands, detail))

    # 8. The Measured section, and measured.md itself, are the program's text, unchanged.
    measured = P.measured_markdown(again).strip()
    report = (run / "report.md").read_text(encoding="utf-8") if (run / "report.md").exists() else ""
    sections = report_sections(report)
    headings = [h for h, _ in sections]
    body = dict(sections)
    on_disk = (run / "measured.md").read_text(encoding="utf-8").strip() if (run / "measured.md").exists() else ""
    gates.append(_gate("measured_is_generated", body.get("Measured", "").strip() == measured and on_disk == measured,
                       "measured.md, and the text under '## Measured', must be the program's text, unchanged. "
                       "Run `ultra evaluate` again and put your own words under '## Inferred'"))

    # 9. The report is a title and the three sections, in order, in plain Markdown,
    #    and keeps individual objects out of the inferences.
    problems = []
    if headings != REPORT_SECTIONS:
        problems.append(f"the '## ' headings must be exactly {REPORT_SECTIONS}, in that order; found {headings}")
    preface = [line for line in report.split("\n## ")[0].splitlines() if line.strip()]
    if preface != [f"# Run {run.name}"]:
        problems.append(f"the report must start with the line '# Run {run.name}' and nothing else before '## Measured'")
    for name in ("Inferred", "Not verified"):
        problems += [f"'## {name}': {p}" for p in markup_problems(body.get(name, ""))]
    for name in ("Inferred", "Not verified"):
        if not body.get(name, "").strip():
            problems.append(f"'## {name}' is empty")
    named = sorted(set(OBJECT_ID.findall(_plain(body.get("Inferred", "")))))
    if named:
        problems.append(f"'## Inferred' names objects {named}: an individual object belongs under '## Not verified'")
    gates.append(_gate("report_structure", not problems, "; ".join(problems)))

    # 10. Every statement of the agent says what kind it is and what it rests on.
    problems, claims = [], []
    if not (run / "claims.json").exists():
        problems.append("claims.json is missing")
    else:
        claims = read_json(run / "claims.json")
        if not isinstance(claims, list) or not claims:
            problems, claims = ["claims.json must be a non-empty list"], []
        for i, c in enumerate(claims):
            if not isinstance(c, dict) or set(c) != {"kind", "text", "basis"}:
                problems.append(f"claim {i}: needs exactly the keys kind, text, basis")
            elif c["kind"] not in CLAIM_KINDS:
                problems.append(f"claim {i}: kind must be one of {sorted(CLAIM_KINDS)}; measured statements are in measured.md")
            elif not str(c["text"]).strip() or not str(c["basis"]).strip():
                problems.append(f"claim {i}: text and basis must not be empty")
        if claims and not any(isinstance(c, dict) and c.get("kind") == "unverified" for c in claims):
            problems.append("no unverified claim: every run leaves something unchecked")
        for i, c in enumerate(claims):
            if isinstance(c, dict) and c.get("kind") == "inferred" and OBJECT_ID.search(_plain(f"{c.get('text')} {c.get('basis')}")):
                problems.append(f"claim {i}: an inferred claim names an object; individual objects are `unverified`")
    gates.append(_gate("claims_labelled", not problems, "; ".join(problems[:6])))

    # 11. Lint for announcement wording in everything the agent wrote.
    written = [body.get("Inferred", ""), body.get("Not verified", "")]
    written += [str(v) for c in claims if isinstance(c, dict) for v in c.values()]
    words = announcement_words(written)
    gates.append(_gate("wording_lint", not words,
                       f"announcement wording: {words}. This check cannot tell a denial from an announcement. "
                       "Do not reword until it passes: say what was measured and what was not checked, without these words"))
    return gates
