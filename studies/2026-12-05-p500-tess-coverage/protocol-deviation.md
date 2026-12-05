# MAST metadata parser deviation

The committed one-shot Mashup request returned a complete response, but the result parser assumed `paging` was an indexable list. The service returned a different shape and the parser raised `KeyError: 0` before counting TESS rows. After the request budget was exhausted, `run.py` was corrected to accept either list- or mapping-shaped paging metadata. The corrected parser was **not rerun**: the response body was deliberately not stored and the precommitted request budget prohibits retrying. The saved evidence preserves only the response hash, byte count, page row count, and error. Coverage remains unknown. No candidate status was changed.

The corrected parser is a code repair only; it supplies no retrospective TESS coverage result. Any future request requires a new frozen plan and request budget.
