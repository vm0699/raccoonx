from pydantic import BaseModel


class RetrievalDocument(BaseModel):
    id: str
    type: str
    text: str
    tags: list[str]
    source_path: str
