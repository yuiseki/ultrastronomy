# p665 execution failure: HATS partition file absent

The preregistered cone was not searched. The expected local path
`$ULTRA_HATS_DIR/lc/dataset/Norder=5/Dir=0/Npix=6087/part0.snappy.parquet`
did not exist. The `Npix=6087` directory itself existed but was empty. A bounded
DuckDB metadata/read probe returned `IO Error: No files found`; no time-series
rows were read, no download was attempted, and no discovery-registry entry was
created. Therefore p665 has no eligible count, threshold result, or candidate
result and must not be treated as a completed search.

This corrects the plan's mistaken inference from a partition directory to a
locally available Parquet file. The plan and fixed script remain unchanged as
the pre-data record. Future selection must verify the exact Parquet file exists
before committing a patch plan. The next patch is separately numbered.
