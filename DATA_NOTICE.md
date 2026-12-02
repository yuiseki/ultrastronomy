# Data notice

The Apache License 2.0 in `LICENSE` covers the code and the text written for this project. It does not cover third-party data committed under `studies/`: catalogue rows, cached service responses, image cutouts, and figures made from survey light curves. Those stay under their providers' terms. The audit of those terms, with quotations, links and the date read, is `docs/data-terms.md`.

## Sources and credits

| Source | Terms in short | Credit required or requested |
|---|---|---|
| ZTF, via NASA/IPAC IRSA | CC0; acknowledgement expected | The ZTF acknowledgement for ZTF Science Data Products, and "This research has made use of the NASA/IPAC Infrared Science Archive, which is funded by the National Aeronautics and Space Administration and operated by the California Institute of Technology." Full ZTF text: https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_explanatory_supplement.pdf and IRSA's acknowledgement page |
| ESA Gaia DR3 | CC BY-NC 3.0 IGO: non-commercial use with credit | "ESA, Gaia DPAC" |
| CDS SIMBAD | ODbL for the database; cite the original papers | "CDS/SIMBAD"; "This research has made use of the SIMBAD database, operated at CDS, Strasbourg, France" |
| CDS VizieR | Free for scientific use; cite the catalogue's authors and publication; commercial use depends on origin; CDS metadata reserved to CDS | "CDS/VizieR", DOI 10.26093/cds/vizier, and each catalogue's reference |
| Pan-STARRS1, via MAST | CC0 per NASA policy (PS1 is not among MAST's exceptions); acknowledgement requested | The PS1 acknowledgement text from https://archive.stsci.edu/publishing/mission-acknowledgements |
| DESI Legacy Surveys image cutouts | CC BY 4.0 | "Legacy Surveys / D. Lang (Perimeter Institute)", unaltered |
| ATLAS forced photometry | No licence stated; citations required for publications | Tonry et al. (2018); Heinze et al. (2018) for variable-star science; Shingles et al. (2021) for the service; and the ATLAS acknowledgement from https://fallingstar-data.com/forcedphot/ |
| 2MASS, AllWISE, TESS Input Catalog, SDSS | Public, acknowledgement expected | The respective mission acknowledgements |
| AAVSO VSX | Personal, non-commercial use; no mirroring; otherwise written permission | "AAVSO International Variable Star Index (VSX)". See the open issue below |

Figures that show a cutout or a light curve carry the credit of their source. Where a committed figure lacks it, this notice supplies it until the figure is regenerated.

## Open

Verbatim AAVSO VSX records and the bulk VizieR all-catalogue responses inside `evidence/external-cache.json` files are not clearly redistributable (`docs/data-terms.md`, verdict c). They are kept as committed until the maintainer decides; new studies do not commit cached service responses, only the query, its time, a hash of the response, and the values the study uses (`studies/README.md`). Tracked in `studies/LEDGER_ISSUES.md`.
