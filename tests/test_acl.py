from packages.contracts import AccessContext, AccessRole, ChunkRecord
from services.ingestion_governance.acl import filter_accessible


def chunk(identifier: str, roles: set[AccessRole]) -> ChunkRecord:
    return ChunkRecord(
        chunk_id=identifier, document_id=identifier, collection_id="test", ordinal=0, text="restricted text",
        content_sha256="a" * 64, allowed_roles=roles, token_count=2,
    )


def test_pre_retrieval_acl_isolation() -> None:
    chunks = [
        chunk("finance", {AccessRole.FINANCE}),
        chunk("engineering", {AccessRole.ENGINEERING}),
        chunk("public", {AccessRole.PUBLIC}),
    ]
    engineering = AccessContext(user_id="eng-1", roles={AccessRole.ENGINEERING})

    accessible = filter_accessible(chunks, engineering)

    assert [item.chunk_id for item in accessible] == ["engineering", "public"]
    assert "finance" not in {item.chunk_id for item in accessible}
