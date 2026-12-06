# HATS discovery automation

`uv run python tools/hats_discovery.py` is the procedural entry point for future ZTF DR24 HATS patches.

Use `next` to run the normal workflow from cone selection through a pushed result in one command. It still commits and pushes the frozen plan before it reads light curves.

Set `ULTRA_OFFLINE=1` to skip all external novelty services for a patch. In this mode, the generated plan explicitly records that no external catalogue, Pan-STARRS, or ATLAS request will be made, and any survivor without existing complete evidence remains `insufficiently_checked`.

## One-patch workflow

1. `prepare` chooses a cone from locally available partitions using file metadata, prior cone centers, the registry, and a seeded random sequence. It skips partitions whose recorded searches all returned zero eligible stars, samples around known in-pixel centers to find open space efficiently, rejects overlap and any cone whose center or perimeter leaves the selected HEALPix pixel, and writes a plan plus frozen per-patch reproduction script. It commits and pushes both before any light curves are read.
2. `run studies/<patch>` runs the committed script under the repository's memory and CPU limits. The study script retains its checkpoint, so rerunning the command resumes an interrupted search. A nonzero result stops before finalization.
3. On success, the command makes a report from the recorded summary, runs `ultra candidates`, commits only the study result, registry, and ledger, pushes, and writes an activity entry with `amem`.
4. `status studies/<patch>` shows the exit code and last log lines.

The command refuses to prepare another patch while a planned patch remains absent from the result registry, unless that study has a machine-readable `evidence/terminal-state.json` explicitly closing it before any time-series read with `counts_as_trial: false`. This preserves the statistical index while allowing a documented acquisition stop or missing-file result to be closed. The human-readable patch suffix is unique across study directories and is separate from the registry's sequential statistical index.

## Examples

```sh
uv run python tools/hats_discovery.py next
uv run python tools/hats_discovery.py prepare
uv run python tools/hats_discovery.py run studies/2026-12-04-hats-n5-363-p116
uv run python tools/hats_discovery.py status studies/2026-12-04-hats-n5-363-p116
```

Pass `--data-dir` when the HATS data root is not in `ULTRA_DATA_DIR` or the default `tmp/data`. Logs, exit codes and workflow state go to `tmp/hats-discovery/`; caches and checkpoints of each patch to `tmp/studies/<patch>/`. `prepare` also accepts a manually selected `--partition NORDER,DIR,NPIX --ra RA --dec DEC`; the same geometry and overlap checks still apply.

## Human boundary

The workflow automates patch selection and bookkeeping, not the scientific meaning of a result. Catalogue incompleteness stays `insufficiently_checked`; a ZTF-only signal is not independent support. Human review, external registration, and any claim that an object is new or discovered remain human actions.
