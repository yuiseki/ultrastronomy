# p650 data-acquisition erratum (committed before any light-curve read)

The original p650 plan named the public S3 object without the HATS catalogue subdirectory. A single anonymous `HeadObject` against that incorrect key returned HTTP 404; no bytes were downloaded and no target time-series data were read.

Existing project records and the official IRSA access path specify the corrected object key:

`ztf/enhanced/dr24/lc/hats/ztf_dr24_lc-hats/dataset/Norder=5/Dir=0/Npix=6087/part0.snappy.parquet`

The local HATS-store destination remains `lc/dataset/Norder=5/Dir=0/Npix=6087/part0.snappy.parquet`. Before transfer, issue one anonymous HEAD request to the corrected key. Download only if Content-Length is at most 256 MiB; otherwise stop. Verify the downloaded object against the existing official local `lc/md5sums.txt` entry before atomic placement, then record its SHA-256 and byte count. No alternate path, neighboring partition, or retry of the failed key is authorized by this study.

This corrects only the acquisition locator. The preregistered sky cone, selection, frozen algorithm, threshold, offline external-check policy and selection limitations in `plan.md` remain unchanged. The plan and this correction both precede any read of the selected light curves.
