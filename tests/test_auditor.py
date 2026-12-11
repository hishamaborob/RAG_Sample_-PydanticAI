from pathlib import Path

from services.ingestion_governance.auditor import audit
from services.ingestion_governance.loader import load_corpus


def test_audit_flags_the_superseded_pto_draft() -> None:
    documents = load_corpus(Path("data/sample_docs"))
    report = audit(documents)

    assert report.stale_document_ids == ["pto-policy-2024-draft"]
    assert report.invalid_supersession_ids == []
