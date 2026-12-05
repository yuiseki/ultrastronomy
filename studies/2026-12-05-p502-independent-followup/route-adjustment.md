# Pre-registered route adjustment for p502 follow-up

The frozen official-CDS-host VizieR request was made once at 2026-12-05T14:39:06Z and returned HTTP 404. It is not repeated. A single request is authorized to the current `webviz.cds.unistra.fr` VizieR deployment, documented by the CDS help pages, using the same fixed 5-arcsec position and global-catalogue VOTable query. Record only status, counts, response size and SHA-256; retain no raw response or rows. Any failure or non-OK query status ends this inventory attempt and leaves novelty incomplete.

The frozen TESS-SPOC exact-TIC query returned zero rows. That is not a no-coverage result. One exact-TIC query is now authorized for provenance `TGLC`, which is more suitable for this source: its MAST documentation describes Gaia-DR3-informed PSF deblending and light curves down to Tmag 16; the p502 TIC match is Tmag 15.809. QLP is not selected because its documented magnitude limit is Tmag 13.5. No bulk target lists or sector products are queried.

If the TGLC query returns products, one `Mast.Caom.Products` metadata request may identify product file size/type for the returned observation IDs. Retrieve at most one PSF light-curve product from one sector, only if ≤128 MiB; do not download raw FFIs or unrelated products. Apply the p502 plan's fixed 1.0764–1.1203 d independent-recovery window and ≥20 d baseline rule. TGLC's Gaia-informed deblending is relevant but does not independently establish source attribution; report its product/method limitations. Keep data outside Git and record provenance hashes/counts only.

Official documentation used for this adjustment:
- VizieR current help: https://webviz.cds.unistra.fr/vizier/vizHelp/faq.htx
- MAST TGLC method, depth and product access: https://archive.stsci.edu/hlsp/tglc
- MAST QLP depth: https://archive.stsci.edu/hlsp/qlp
