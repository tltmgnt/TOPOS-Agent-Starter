"""Evidence provenance ledger.

This records what TOPOS was given or what its Evidence Analyst returned. URL syntax
validation is deliberately not described as source verification or source retrieval.
"""
import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

def _url_status(value: str | None) -> str:
    if not value:
        return "not_provided"
    parsed = urlparse(value)
    if parsed.scheme in {"http", "https"} and parsed.netloc and " " not in value:
        return "url_syntax_valid_unverified"
    return "not_a_valid_http_url"

def build_provenance_ledger(user_evidence: list[dict[str, Any]],
                            assessed_evidence: list[dict[str, Any]]) -> dict[str, Any]:
    captured_at = datetime.now(timezone.utc).isoformat()
    entries = []
    for origin, items in (("user_supplied", user_evidence), ("agent_assessed", assessed_evidence)):
        for index, item in enumerate(items):
            normalized = json.dumps(item, sort_keys=True, ensure_ascii=False, default=str)
            source = item.get("source")
            entries.append({
                "evidence_id": hashlib.sha256(f"{origin}:{index}:{normalized}".encode("utf-8")).hexdigest(),
                "origin": origin,
                "source": source,
                "source_url_status": _url_status(source),
                "content_sha256": hashlib.sha256(normalized.encode("utf-8")).hexdigest(),
                "captured_at": captured_at,
                "statement": item.get("statement", ""),
                "reliability_assessment": item.get("reliability", "not_assessed"),
                "caveats": item.get("caveats", []),
                "verification_status": "not_independently_verified"
            })
    return {
        "schema_version": "1.0",
        "generated_at": captured_at,
        "entries": entries,
        "interpretation": (
            "Hashes establish report-time content identity only. URL syntax checks do not establish "
            "that a source exists, is reachable, authentic, current, or supports the associated claim."
        )
    }
