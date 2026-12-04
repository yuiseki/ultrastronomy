# VizieR novelty recheck: `ZTFDR-488212400007436`

## Result

The unrestricted 5-arcsecond VizieR inventory remains incomplete. The original CfA response ended with `IncompleteRead` after 867,987 bytes. In the planned retry, the CDS endpoint returned an unavailable-page 404; the IDIA mirror transferred 463,082 bytes before a 60-second timeout; and the CfA mirror timed out without a response. None produced a complete VOTable, so no catalogue-absence conclusion can be drawn from these attempts.

The p122 candidate therefore remains `unresolved`, with catalogue novelty `insufficiently_checked`. The prior targeted checks are preserved in the p122 evidence. No ATLAS request is eligible while the all-catalogue novelty check is incomplete.

The partial mirror responses and their hashes are retained in `evidence/vizier-inventory-recheck.json`; the incomplete response bodies are retained alongside it. These partial results are not used as evidence that the object is absent from any catalogue.
