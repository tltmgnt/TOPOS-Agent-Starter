from topos.provenance import build_provenance_ledger

def test_ledger_hashes_and_marks_unverified_sources():
    ledger = build_provenance_ledger(
        [{"statement": "User observation", "source": "https://example.org/data"}],
        [{"statement": "Agent summary", "source": "not a url", "reliability": "low"}],
    )
    assert len(ledger["entries"]) == 2
    assert ledger["entries"][0]["source_url_status"] == "url_syntax_valid_unverified"
    assert ledger["entries"][1]["source_url_status"] == "not_a_valid_http_url"
    assert ledger["entries"][0]["verification_status"] == "not_independently_verified"
    assert len(ledger["entries"][0]["content_sha256"]) == 64

def test_ledger_is_stable_for_same_content():
    item = [{"statement": "Same input"}]
    a = build_provenance_ledger(item, [])["entries"][0]["content_sha256"]
    b = build_provenance_ledger(item, [])["entries"][0]["content_sha256"]
    assert a == b
