# ATLAS Forced Photometry Reference

## 1. Output Columns (`resultdesc`)

Space-separated plain text file (`###MJD m dm uJy duJy F err chi/N RA Dec x y maj min phi apfit mag5sig Sky Obs`) produced by `tphot` (Tonry 2011; Sonnett et al. 2013):

| Column | Meaning | Usage in validation |
|---|---|---|
| `MJD` | Modified Julian Date at start of 30 s exposure (geocentric, not barycentric/heliocentric) | Keep explicit as MJD; do not mix silently with ZTF `HMJD` |
| `m`, `dm` | AB magnitude and 1-sigma uncertainty (`m < 0` indicates upper limit) | Require `m > 0`, `dm > 0`, `dm <= 0.25` |
| `uJy`, `duJy` | Flux in microJanskys and 1-sigma uncertainty | Require `uJy > 0`, `duJy > 0`, `uJy / duJy >= 5` |
| `F` | Filter: `c` (cyan, 420 to 650 nm) or `o` (orange, 560 to 820 nm) | Always analyse `c` and `o` separately first |
| `err` | `tphot` error code (`0` = normal 2-parameter fit) | Require `err == 0` |
| `chi/N` | Reduced $\chi^2$ of PSF fit | Exclude bad PSF fits (e.g., `chi/N <= 10`) |
| `RA`, `Dec` | Forced photometry position (decimal degrees) | Verify match to Gaia DR3 J2000 input |
| `maj`, `min`, `phi` | PSF semi-major/minor axes (pixels, 1.86"/pix) and orientation | Diagnostic for poor seeing / trailed images |
| `apfit` | Aperture correction (mag) | Photometric calibration diagnostic |
| `mag5sig` | 5-sigma limiting magnitude | Assess survey sensitivity vs target magnitude |
| `Sky` | Sky surface brightness (mag / arcsec$^2$) | Moonlight / twilight diagnostic |
| `Obs` | ATLAS exposure identifier | Provenance / outlier tracing |

For persistent periodic variable stars, request reduced images (`use_reduced = true`) so that total source flux is measured directly rather than difference flux relative to a reference template.

## 2. Web UI & REST API Workflow

Whether a request may be sent at all is decided by the conditions in `docs/research-workflow.md`, "ATLAS forced photometry", and the approval of the person running the agent. Nothing on this page approves a request.

- Web UI: a person signs in at https://fallingstar-data.com/forcedphot/ with their own account, enters the Gaia DR3 J2000 `RA`/`Dec`, sets `mjd_min` / `mjd_max`, selects reduced images, submits, and records the task id.
- REST API (https://fallingstar-data.com/forcedphot/apiguide/), used by `submit_atlas_task` and `check_atlas_task` in `src/ultrastronomy/atlas_queue.py`:
  - The code reads the token from the environment variable `FORCEDPHOT_API_TOKEN` and sends it as `Authorization: Token ...`. Never read, print or log it, or any `.env` file.
  - `GET https://fallingstar-data.com/forcedphot/queue/<task_id>/` returns the task's status.
  - When `finishtimestamp` is non-null and `result_url` is set, download `result_url` to `job<task_id>.txt` in the ATLAS data directory outside the repository, named in the person's environment.
  - Do not issue `DELETE` on a task unless the person explicitly asks for it.

## 3. Worked Example: Task `5424357`

- Target: Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`)
- Input coordinates: `ra = 244.123523`, `dec = +0.674412` (Gaia DR3 J2000)
- Window and mode: `mjd_min = 57800.0`, `mjd_max = 61041.0`, `use_reduced = true`
- Queue URL: `https://fallingstar-data.com/forcedphot/queue/5424357/`
- Pre-registered test: `studies/2026-12-01-ztfdr-430213200005392-independent-validation/plan.md` ($P = 0.634616\text{ d}$, $2P = 1.269232\text{ d}$, blind `periods2` $\log_{10}\text{FAP} < -3.0$ and `periods.match != "none"`).

## 4. Required Citations and Official Acknowledgement

When publishing or reporting results using ATLAS Forced Photometry for variable stars, cite:

- ATLAS survey: Tonry, J. L., et al. (2018), PASP, 130, 064505 (`2018PASP..130f4505T`)
- ATLAS transient/photometry pipeline: Smith, K. W., et al. (2020), PASP, 132, 085002 (`2020PASP..132h5002S`)
- ATLAS variable-star science: Heinze, A. N., et al. (2018), AJ, 156, 241 (`2018AJ....156..241H`)
- Forced Photometry web service: Shingles, L., et al. (2021), TNS AstroNote 2021-7 (`2021TNSAN...7....1S`, https://www.wis-tns.org/node/97546)

Official ATLAS acknowledgement text (from https://fallingstar-data.com/forcedphot/):

> This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project. The Asteroid Terrestrial-impact Last Alert System (ATLAS) project is primarily funded to search for near earth asteroids through NASA grants NN12AR55G, 80NSSC18K0284, and 80NSSC18K1575; byproducts of the NEO search include images and catalogs from the survey area. This work was partially funded by Kepler/K2 grant J1944/80NSSC19K0112 and HST GO-15889, and STFC grants ST/T000198/1 and ST/S006109/1. The ATLAS science products have been made possible through the contributions of the University of Hawaii Institute for Astronomy, the Queen's University Belfast, the Space Telescope Science Institute, the South African Astronomical Observatory, and The Millennium Institute of Astrophysics (MAS), Chile.
