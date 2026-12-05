# Gaia DR3 4281707018268524928: target-centered ZTF check

## Result

The cached Gaia DR3 30-arcsec response identifies the target at 0.094 arcsec from the query center (`G=15.771872`). Its nearest distinct Gaia source is `4281707018265731072`, at 4.618 arcsec with `G=19.905422`. The response contains no Gaia neighbour coordinates, so this analysis cannot compare the neighbour's position angle with a ZTF centroid.

Using the pre-existing Norder=5, Npix=7605 ZTF DR24 partition, a 15-arcsec target-centered query, `catflags=0`, `HMJD<61041`, positive finite errors, and at least 100 epochs per band yielded four local sources:

| ZTF object | Band | Separation from Gaia target | Clean epochs | Best period (d) | Nominal log10(FAP) | Within 1% of 0.312283 d |
|---|---:|---:|---:|---:|---:|---|
| 488212400034592 | r | 0.0002″ | 1,042 | 0.312283 | -45.550 | yes |
| 488112400000642 | g | 0.0138″ | 545 | 0.312285 | -7.638 | yes |
| 488212400046505 | r | 4.8023″ | 476 | 0.101913 | -0.058 | no |
| 488212400034609 | r | 12.8626″ | 271 | 8.472897 | -1.549 | no |

The target-centered ZTF r and g point-source centroids recover the previously recorded 0.312283-day signal. The nominal FAP values are descriptive outputs of the frozen pipeline and are not independently calibrated here. The nearby source at 4.8023 arcsec has a different, weak best period; without the Gaia neighbour's coordinates this does not identify or exclude it as the Gaia neighbour.

## Interpretation and limits

This is local-source evidence that supports variability at the ZTF centroid coincident with Gaia DR3 4281707018268524928. It does not localize the modulation within the ATLAS aperture or resolve the distinct Gaia source 4.618 arcsec away. The cached response's omitted neighbour coordinates are the specific blocker to the planned neighbour-position comparison. No external request was made, no new candidate status was assigned, and no discovery or novelty claim is made.

The analysis is retrospective and exploratory. It used the existing `periods2.best_period` unchanged; the calculated nominal FAP is not calibrated by this check. Reproduction command and compact machine-readable output are in this directory.
