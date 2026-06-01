from pydantic import BaseModel


class ValidationIssue(BaseModel):
    field: str
    message: str
