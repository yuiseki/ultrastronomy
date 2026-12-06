# p650 acquisition stopped by preregistered size limit

The corrected exact-object HEAD request succeeded, but reported Content-Length `1,556,818,714` bytes (about 1.45 GiB), above the 256 MiB ceiling in `acquisition-erratum.md`. No bytes were downloaded and no time-series data were read. The acquisition is stopped for this partition; its planned search was not run and no patch was added to the exploration registry.
