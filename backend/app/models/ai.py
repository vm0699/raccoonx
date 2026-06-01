from pydantic import BaseModel


class AiStatusResponse(BaseModel):
    provider: str
    model: str
    configured: bool
