from services.ingestion_governance.chunkers import FixedChunker, SentenceWindowChunker, StructureAwareChunker


MARKDOWN = """# Root

## Access

First sentence. Second sentence. Third sentence. Fourth sentence.

### Exceptions

| Code | Meaning |
| --- | --- |
| ERR-1 | Example |
"""


def test_chunking_strategies_have_distinct_boundaries() -> None:
    fixed = FixedChunker(size=5, overlap=1).split(MARKDOWN)
    structured = StructureAwareChunker(size=100).split(MARKDOWN)
    windows = SentenceWindowChunker(sentences=2, overlap=1).split(MARKDOWN)

    assert len(fixed) > 2
    assert any(chunk.heading_path == ["Root", "Access"] for chunk in structured)
    assert any("ERR-1" in chunk.text and chunk.heading_path == ["Root", "Access", "Exceptions"] for chunk in structured)
    assert windows[0].text.endswith("Second sentence.")
    assert windows[1].text.startswith("Second sentence.")
