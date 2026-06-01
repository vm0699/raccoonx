from pydantic import BaseModel


class VaultStatusResponse(BaseModel):
    exists: bool
    path: str
    user_id: str
    project_count: int
