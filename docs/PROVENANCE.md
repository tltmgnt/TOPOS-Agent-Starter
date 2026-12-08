# Evidence provenance and verification boundary

TOPOS now writes a provenance ledger for both user-supplied evidence and evidence items
returned by the Evidence Analyst.

Each ledger entry includes:

- a stable evidence identifier derived from origin, position, and normalized content;
- a SHA-256 fingerprint of the normalized evidence record;
- the source string, when present;
- a basic HTTP(S) URL syntax classification;
- report-time capture timestamp;
- the analyst reliability label and caveats, when available.

## What this does not prove

A syntactically valid URL is **not** evidence that the URL resolves, the page is authentic,
the page is current, or that it supports the claim. A SHA-256 fingerprint proves only that
the recorded content can later be compared for identity; it does not prove the content is true.

The current starter does not fetch and archive source documents, preserve complete search-result
metadata, independently verify quotations, or establish chain of custody. The ledger marks
all entries as `not_independently_verified` so consumers cannot mistake bookkeeping for
source validation.

## Report location

The ledger is stored at `evidence_provenance` in every investigation JSON report.
