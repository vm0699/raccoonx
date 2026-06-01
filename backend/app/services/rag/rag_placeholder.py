from app.core.errors import ApiError


class RagPlaceholder:
    def search(self) -> None:
        raise ApiError(
            "RAG_NOT_IMPLEMENTED_IN_MVP1",
            "Vector search and embeddings are not implemented in MVP1.",
            501,
        )
