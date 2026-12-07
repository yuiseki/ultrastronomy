#!/usr/bin/env python3
"""Prepare, run, and record one frozen HATS exploratory-discovery patch."""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
# Logs, exit codes and workflow state of runs: untracked, so under tmp/ (AGENTS.md, "Where files go").
RUN_DIR = REPO / "tmp" / "hats-discovery"
TEMPLATE = "studies/2026-12-04-hats-n5-7831-p114/reproduce.py"
RADIUS_DEG = 0.08
QUALITY = "catflags == 0, r=[15.5,18.2]"


def git(*args: str, check: bool = True, capture: bool = True) -> str:
    p = subprocess.run(
        ["git", *args], cwd=REPO, check=check, text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
    )
    return p.stdout.strip() if capture else ""


def output(*args: str) -> str:
    return subprocess.run(args, cwd=REPO, check=True, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.strip()


def utc_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def default_data_dir() -> str:
    from ultrastronomy import data_paths
    return str(data_paths.data_dir())


def run_file(patch_id: str, suffix: str) -> Path:
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    return RUN_DIR / f"{patch_id}.{suffix}"


def study_path(value: str) -> Path:
    p = (REPO / value).resolve()
    if REPO not in p.parents or not p.is_dir():
        raise ValueError(f"study directory must be inside this repository: {value}")
    return p


def compute_report(summary: dict[str, Any]) -> str:
    n = int(summary["n_eligible_searched"])
    flagged = int(summary["n_flagged"])
    rejected = int(summary["n_rejected"])
    unresolved = int(summary["n_surviving_unresolved"])
    threshold = float(summary["patch_log10_fap_threshold"])
    cumulative = int(summary["cumulative_n_searched"])
    text = (
        f"# HATS exploration patch {summary['patch_id'].rsplit('-', 1)[-1]}\n\n"
        "## Result\n\n"
        f"The frozen `periods2` selection searched {n:,} eligible ZTF DR24 r-band light curves "
        f"in the {float(summary['radius_deg']):.2f}° cone. The sequential patch threshold was "
        f"`log10(FAP) < {threshold:.2f}`. {flagged} object(s) passed the raw threshold; "
        f"{rejected} were rejected during the recorded triage and {unresolved} remain unresolved. "
        f"The cumulative searched count is {cumulative:,}.\n\n"
        "This patch provides no independent confirmation by itself. Its result is limited to the "
        "cone and frozen pipeline described in its plan; no object is claimed as a discovery.\n"
    )
    return text


def _repo_root_check() -> None:
    if Path(git("rev-parse", "--show-toplevel")) != REPO:
        raise RuntimeError("run this tool from the ultrastronomy worktree")
    branch = git("branch", "--show-current")
    if branch != "main":
        raise RuntimeError(f"checkpoint workflow expects branch main, got {branch!r}")
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=REPO)
    if staged.returncode:
        raise RuntimeError("the Git index has staged changes; commit or unstage them before this workflow")


def _keep_activity(note: str) -> None:
    subprocess.run(
        ["bash", "-lc", 'source ~/.config/yuiclaw/.env; amem keep "$1" --kind activity --source codex', "_", note],
        cwd=REPO, check=True,
    )


def _apply_offline_mode(text: str) -> str:
    old = '''    if OFFLINE:
        raise RuntimeError(f"ULTRA_OFFLINE=1 and no cached response for {key}")'''
    new = '''    if OFFLINE:
        return {
            "ok": False,
            "status": None,
            "url": url,
            "checked_at": utc_now(),
            "body": "",
            "error": "offline mode: no cached response; request skipped",
        }'''
    if old not in text:
        raise RuntimeError("cannot apply offline behavior to the frozen HATS template")
    return text.replace(old, new, 1)


def _apply_registration_guard(text: str) -> str:
    """LEDGER_ISSUES issue 15: a failed VSX or SIMBAD request is not an absence from them."""
    old = '''                entry["external_registration_status"] = (
                    "registered_in_simbad_not_vsx" if ext["simbad_15"]["n"] > 0 else "not_registered_in_vsx_simbad"
                )'''
    new = '''                if not (ext["vsx_60"].get("ok") and ext["simbad_15"].get("ok")):
                    entry["external_registration_status"] = "unknown_vsx_simbad_check_failed"
                else:
                    entry["external_registration_status"] = (
                        "registered_in_simbad_not_vsx" if ext["simbad_15"]["n"] > 0 else "not_registered_in_vsx_simbad"
                    )'''
    if old not in text:
        raise RuntimeError("cannot apply the registration guard to the frozen HATS template")
    return text.replace(old, new, 1)


def _template_text() -> str:
    # Read the frozen template from Git, never from a possibly modified worktree copy.
    text = git("show", f"HEAD:{TEMPLATE}")
    from ultrastronomy.vizier_response import patch_discovery_template
    try:
        text = patch_discovery_template(text)
        text = _apply_registration_guard(text)
        if os.environ.get("ULTRA_OFFLINE", "") == "1":
            text = _apply_offline_mode(text)
        return text
    except ValueError as exc:
        raise RuntimeError(str(exc)) from exc


def _write_state(patch_id: str, **values: Any) -> None:
    path = run_file(patch_id, "workflow.json")
    previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    previous.update(values)
    previous["updated_at"] = datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(previous, indent=2) + "\n", encoding="utf-8")


def _awaken(args: argparse.Namespace, patch_id: str, exit_code: int, log_path: Path, exit_path: Path) -> None:
    pane = getattr(args, "awaken_pane", None)
    expected_pid = getattr(args, "awaken_pid", None)
    if not pane or not expected_pid:
        return
    try:
        actual_pid = output("tmux", "display-message", "-p", "-t", pane, "#{pane_pid}")
        command = output("tmux", "display-message", "-p", "-t", pane, "#{pane_current_command}")
        tail = output("tmux", "capture-pane", "-pt", pane, "-S", "-8")
        if actual_pid != str(expected_pid) or command != "codex" or "› Ask Codex to do anything" not in tail:
            return
        message = (
            "<awaken-system-message>\n"
            f"HATS探索ワークフローが終了しました。終了コード: {exit_code}\n"
            f"ログ: {log_path}\n終了コード: {exit_path}\n"
            "結果を確認して、元の依頼の作業を続けてください。\n"
            "</awaken-system-message>"
        )
        subprocess.run(["tmux", "send-keys", "-t", pane, "-l", message], check=True)
        import time
        time.sleep(1)
        subprocess.run(["tmux", "send-keys", "-t", pane, "Enter"], check=True)
    except (OSError, subprocess.CalledProcessError):
        # Logs and workflow state remain authoritative if the Codex pane is gone.
        return


def _replace_once(text: str, pattern: str, replacement: str) -> str:
    new, count = re.subn(pattern, replacement, text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise RuntimeError(f"expected one template match for {pattern!r}, found {count}")
    return new


def _cone_points(ra: float, dec: float, radius: float) -> list[tuple[float, float]]:
    points = [(ra, dec)]
    for i in range(72):
        theta = 2.0 * math.pi * i / 72.0
        points.append((
            (ra + radius * math.cos(theta) / max(math.cos(math.radians(dec)), 1e-9)) % 360.0,
            dec + radius * math.sin(theta),
        ))
    return points


def _select_region(registry: dict[str, Any], data_dir: Path, *, seed: int) -> tuple[list[int], float, float]:
    from ultrastronomy.exploration_registry import ExplorationRegistry
    from ultrastronomy.hats_store import ang2pix_nest

    lc_root = data_dir / "hats" / "ztf_dr24" / "lc" / "dataset"
    if not lc_root.exists():
        # Respect an explicit alternate HATS root if the usual layout is not used.
        from ultrastronomy import data_paths
        lc_root = data_paths.hats_dir() / "lc" / "dataset"
    files = sorted(lc_root.glob("Norder=*/Dir=*/Npix=*/part0.snappy.parquet"))
    if not files:
        raise FileNotFoundError(f"no local ZTF DR24 light-curve partitions found under {lc_root}")

    explored: dict[tuple[int, int, int], int] = {}
    searched_by_partition: dict[tuple[int, int, int], int] = {}
    anchors_by_partition: dict[tuple[int, int, int], list[tuple[float, float]]] = {}
    for patch in registry.get("patches", []):
        key = tuple(int(x) for x in patch["partition"])
        explored[key] = explored.get(key, 0) + 1
        searched_by_partition[key] = searched_by_partition.get(key, 0) + int(patch.get("n_searched", 0))
        anchors_by_partition.setdefault(key, []).append(
            (float(patch["ra_deg"]), float(patch["dec_deg"]))
        )

    choices: list[tuple[float, int, tuple[int, int, int]]] = []
    for path in files:
        order = int(path.parents[2].name.split("=", 1)[1])
        dir_num = int(path.parents[1].name.split("=", 1)[1])
        npix = int(path.parent.name.split("=", 1)[1])
        part = (order, dir_num, npix)
        # A partition whose recorded patches all returned zero eligible stars
        # has no demonstrated footprint here. Do not spend another sequential
        # patch index sampling it while other local partitions remain available.
        if explored.get(part, 0) and searched_by_partition.get(part, 0) == 0:
            continue
        # Prefer larger local partitions and fewer patches per byte; this uses only
        # file metadata, never light-curve values or candidate outcomes.
        size = max(path.stat().st_size, 1)
        score = explored.get(part, 0) / size
        choices.append((score, -size, part))
    choices.sort()

    reg = ExplorationRegistry(REPO / "studies" / "exploration-registry.json")
    rng = random.Random(seed)
    for _, _, part in choices:
        order, _dir_num, npix = part
        anchors = anchors_by_partition.get(part, [])
        # Existing cone centers are known to lie inside the local HATS pixel.
        # Jitter around them to sample its remaining area efficiently; a global
        # uniform sky draw would hit an order-5 pixel only a few times in 50k.
        for _ in range(50_000):
            if anchors:
                anchor_ra, anchor_dec = rng.choice(anchors)
                dec = max(-89.5, min(89.5, anchor_dec + rng.uniform(-1.4, 1.4)))
                ra = (anchor_ra + rng.uniform(-1.4, 1.4) / max(math.cos(math.radians(dec)), 1e-9)) % 360.0
            else:
                ra = rng.random() * 360.0
                dec = math.degrees(math.asin(rng.uniform(-1.0, 1.0)))
            if any(ang2pix_nest(order, x, y) != npix for x, y in _cone_points(ra, dec, RADIUS_DEG)):
                continue
            if reg.check_overlap(ra, dec, RADIUS_DEG):
                continue
            return list(part), ra, dec
    raise RuntimeError("could not find a non-overlapping cone in any local partition after 50,000 attempts each")


def cmd_prepare(args: argparse.Namespace) -> int:
    _repo_root_check()
    registry_path = REPO / "studies" / "exploration-registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    patch_index = len(registry.get("patches", [])) + 1
    recorded = {str(p["patch_id"]) for p in registry.get("patches", [])}
    unrecorded_plans = []
    for path in (REPO / "studies").glob("*-hats-n*-p*/plan.md"):
        m = re.search(r"(hats-n\d+-\d+-p\d+)", path.parent.name)
        if m and m.group(1) not in recorded:
            terminal = path.parent / "evidence" / "terminal-state.json"
            if terminal.is_file():
                state = json.loads(terminal.read_text(encoding="utf-8"))
                if state.get("state") == "closed_before_time_series_read" and state.get("counts_as_trial") is False:
                    continue
            unrecorded_plans.append(path.parent.name)
    if unrecorded_plans:
        raise RuntimeError(f"finish or resume planned patches before preparing another: {sorted(unrecorded_plans)}")
    data_dir = Path(args.data_dir).expanduser().resolve()
    if args.partition:
        part = [int(x) for x in args.partition.split(",")]
        if len(part) != 3:
            raise ValueError("--partition must be NORDER,DIR,NPIX")
        if args.ra is None or args.dec is None:
            raise ValueError("explicit --partition requires both --ra and --dec")
        ra, dec = args.ra, args.dec
    else:
        part, ra, dec = _select_region(registry, data_dir, seed=patch_index)
    from ultrastronomy.exploration_registry import ExplorationRegistry
    from ultrastronomy.hats_store import ang2pix_nest
    if not -89.5 < dec < 89.5:
        raise ValueError("declination too close to a pole for this cone")
    if any(ang2pix_nest(part[0], x, y) != part[2] for x, y in _cone_points(ra, dec, RADIUS_DEG)):
        raise ValueError("cone center and perimeter must remain in the selected NESTED HEALPix partition")
    reg = ExplorationRegistry(registry_path)
    overlaps = reg.check_overlap(ra, dec, RADIUS_DEG)
    if overlaps:
        raise ValueError(f"proposed cone overlaps earlier work: {overlaps}")
    suffixes = []
    for path in (REPO / "studies").iterdir():
        match = re.search(r"-p(\d+)$", path.name)
        if match:
            suffixes.append(int(match.group(1)))
    patch_suffix = max(suffixes, default=0) + 1
    patch_id = f"hats-n{part[0]}-{part[2]}-p{patch_suffix:03d}"
    name = f"{utc_date()}-{patch_id}"
    rel = Path("studies") / name
    dest = REPO / rel
    if dest.exists():
        raise FileExistsError(dest)
    expected_partition = data_dir / "hats" / "ztf_dr24" / "lc" / "dataset" / f"Norder={part[0]}" / f"Dir={part[1]}" / f"Npix={part[2]}" / "part0.snappy.parquet"
    if not expected_partition.exists():
        from ultrastronomy import data_paths
        if not data_paths.hats_partition("lc", *part).exists():
            raise FileNotFoundError(f"light-curve partition is not available locally: {part}")
    script = _template_text().replace("hats-n5-7831-p114", patch_id)
    script = _replace_once(script, r'^PATCH_ID = ".*"$', f'PATCH_ID = "{patch_id}"')
    script = _replace_once(script, r'^PARTITION = \[.*\]$', f"PARTITION = {part!r}")
    script = _replace_once(script, r"^RA_CENTER = .*?$", f"RA_CENTER = {ra:.6f}")
    script = _replace_once(script, r"^DEC_CENTER = .*?$", f"DEC_CENTER = {dec:.6f}")
    if os.environ.get("ULTRA_OFFLINE", "") == "1":
        novelty_plan = "`ULTRA_OFFLINE=1`; no external catalogue, Pan-STARRS, or ATLAS request will be made. Any survivor remains `insufficiently_checked` unless existing evidence is complete."
    else:
        novelty_plan = "schedule aliases, brighter ZTF neighbours within 5 arcseconds and matched clean g-band periodicity precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete all-catalogue inventory remains `insufficiently_checked`."
    plan = f"""# Exploratory Discovery Plan: Patch `{patch_id}`

- **Date:** `{utc_date()}`.
- **Mode:** Exploratory discovery; human-readable patch label p{patch_suffix:03d}.
- **Patch index:** `k = {patch_index}` in `studies/exploration-registry.json` ({patch_index - 1} recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `{part}`.
- **Sky cone:** center `(RA, Dec) = ({ra:.6f}°, {dec:+.6f}°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `{part}`; registry overlap check is clear.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. Survival threshold is the sequential rule for k={patch_index} and eligible count n: `log10 FAP < -5 - log10({patch_index} × {patch_index + 1}) - log10(max(n, 1))`.
- **Novelty checks:** {novelty_plan}
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

This plan and reproduction script are committed before reading light curves in this cone.
"""
    dest.mkdir(parents=True)
    args.created_study = str(rel)
    (dest / "plan.md").write_text(plan, encoding="utf-8")
    (dest / "reproduce.py").write_text(script, encoding="utf-8")
    git("add", str(rel / "plan.md"), str(rel / "reproduce.py"), capture=False)
    git("diff", "--cached", "--check", capture=False)
    git("commit", "-m", f"Plan HATS discovery patch p{patch_index:03d}", capture=False)
    git("push", "origin", "main", capture=False)
    _keep_activity(f"ultrastronomy: prepared {patch_id} with a non-overlapping cone and pushed its frozen plan before reading light curves.")
    print(f"Prepared and pushed {rel}; partition={part}, RA={ra:.6f}, Dec={dec:.6f}, radius={RADIUS_DEG}°")
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    """Prepare and publish a frozen plan, then execute and record that patch."""
    if cmd_prepare(args) != 0:
        return 1
    run_args = argparse.Namespace(
        study=args.created_study,
        data_dir=args.data_dir,
        awaken_pane=args.awaken_pane,
        awaken_pid=args.awaken_pid,
    )
    return cmd_run(run_args)


def _validate_and_record(study: Path, patch_id: str) -> None:
    summary_path = study / "evidence" / "discovery-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary.get("patch_id") != patch_id or not summary.get("completed_at"):
        raise RuntimeError("discovery summary is incomplete or belongs to another patch")
    (study / "report.md").write_text(compute_report(summary), encoding="utf-8")
    candidate_path = study / "candidates.json"
    result = subprocess.run(
        ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=8G",
         "-p", "MemorySwapMax=0", "-p", "CPUQuota=400%", "--",
         "uv", "run", "ultra", "candidates", str(candidate_path.relative_to(REPO))],
        cwd=REPO,
    )
    if result.returncode:
        raise RuntimeError(f"candidate validator exited {result.returncode}")
    rel = study.relative_to(REPO)
    paths = [
        str(rel / "candidates.json"), str(rel / "evidence" / "discovery-summary.json"),
        str(rel / "report.md"), "studies/exploration-registry.json", "studies/EXPLORATION_LEDGER.md",
    ]
    git("add", *paths, capture=False)
    git("diff", "--cached", "--check", capture=False)
    git("commit", "-m", f"Record HATS discovery patch {patch_id.rsplit('-', 1)[-1]}", capture=False)
    git("push", "origin", "main", capture=False)
    note = (
        f"ultrastronomy: {patch_id} completed; searched {summary['n_eligible_searched']} stars, "
        f"threshold flags {summary['n_flagged']}, unresolved {summary['n_surviving_unresolved']}; "
        "report, evidence and ledger committed and pushed."
    )
    _keep_activity(note)


def cmd_run(args: argparse.Namespace) -> int:
    _repo_root_check()
    study = study_path(args.study)
    rel = study.relative_to(REPO)
    for name in ("plan.md", "reproduce.py"):
        path = str(rel / name)
        git("cat-file", "-e", f"HEAD:{path}")
        worktree_diff = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", path], cwd=REPO)
        index_diff = subprocess.run(["git", "diff", "--cached", "--quiet", "HEAD", "--", path], cwd=REPO)
        if worktree_diff.returncode != 0 or index_diff.returncode != 0:
            raise RuntimeError(f"{path} differs from the committed plan; refusing to read data")
    patch_id = re.search(r"hats-n\d+-\d+-p\d+", study.name)
    if not patch_id:
        raise ValueError(f"cannot infer patch id from directory {study.name}")
    patch_id = patch_id.group(0)
    if bool(args.awaken_pane) != bool(args.awaken_pid):
        raise ValueError("--awaken-pane and --awaken-pid must be supplied together")
    log_path = run_file(patch_id, "log")
    exit_path = run_file(patch_id, "exit")
    env = os.environ.copy()
    if args.data_dir:
        env["ULTRA_DATA_DIR"] = str(Path(args.data_dir).expanduser().resolve())
    env.setdefault("ULTRA_DATA_DIR", default_data_dir())
    command = [
        "systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=8G",
        "-p", "MemorySwapMax=0", "-p", "CPUQuota=400%", "--",
        "uv", "run", "python", str(rel / "reproduce.py"),
    ]
    _write_state(patch_id, state="running", study_dir=str(rel), log=str(log_path))
    exit_code = 1
    try:
        with log_path.open("w", encoding="utf-8") as log_file:
            proc = subprocess.run(command, cwd=REPO, env=env, stdout=log_file, stderr=subprocess.STDOUT)
        exit_code = proc.returncode
        exit_path.write_text(f"{exit_code}\n", encoding="utf-8")
        print(f"run exit={exit_code}; log={log_path}; exit={exit_path}")
        if exit_code:
            _write_state(patch_id, state="interrupted", run_exit_code=exit_code)
            return exit_code
        _write_state(patch_id, state="finalizing", run_exit_code=0)
        _validate_and_record(study, patch_id)
        _write_state(patch_id, state="complete", run_exit_code=0)
        return 0
    except Exception as exc:
        _write_state(patch_id, state="finalization_failed", run_exit_code=exit_code,
                     error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        _awaken(args, patch_id, exit_code, log_path, exit_path)


def cmd_status(args: argparse.Namespace) -> int:
    study = study_path(args.study)
    patch_id = re.search(r"hats-n\d+-\d+-p\d+", study.name)
    if not patch_id:
        raise ValueError(f"cannot infer patch id from directory {study.name}")
    patch_id = patch_id.group(0)
    exit_path = run_file(patch_id, "exit")
    log_path = run_file(patch_id, "log")
    print(f"patch={patch_id}")
    state_path = run_file(patch_id, "workflow.json")
    if state_path.exists():
        print(f"workflow={json.dumps(json.loads(state_path.read_text(encoding='utf-8')), ensure_ascii=False)}")
    print(f"exit={exit_path.read_text().strip() if exit_path.exists() else 'running or not started'}")
    if log_path.exists():
        print("\n".join(log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-12:]))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="choose a deterministic non-overlapping cone; commit and push its plan")
    p.add_argument("--data-dir", default=default_data_dir())
    p.add_argument("--partition", help="optional NORDER,DIR,NPIX; pair with --ra and --dec")
    p.add_argument("--ra", type=float)
    p.add_argument("--dec", type=float)
    p.set_defaults(fn=cmd_prepare)
    p = sub.add_parser("next", help="prepare, push, run, validate, report, commit, and push one patch")
    p.add_argument("--data-dir", default=default_data_dir())
    p.add_argument("--partition", help="optional NORDER,DIR,NPIX; pair with --ra and --dec")
    p.add_argument("--ra", type=float)
    p.add_argument("--dec", type=float)
    p.add_argument("--awaken-pane", help="tmux Codex pane to notify when the workflow ends")
    p.add_argument("--awaken-pid", help="expected pane PID; stale pane IDs are ignored")
    p.set_defaults(fn=cmd_next)
    p = sub.add_parser("run", help="run/resume a committed patch, validate, report, commit, push, and amem")
    p.add_argument("study")
    p.add_argument("--data-dir", default=default_data_dir())
    p.add_argument("--awaken-pane", help="tmux Codex pane to notify when the workflow ends")
    p.add_argument("--awaken-pid", help="expected pane PID; stale pane IDs are ignored")
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("status", help="show the saved status and last log lines for a patch")
    p.add_argument("study")
    p.set_defaults(fn=cmd_status)
    args = parser.parse_args(argv)
    try:
        return args.fn(args)
    except Exception as exc:
        print(f"hats_discovery: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
