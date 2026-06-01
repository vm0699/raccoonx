from pydantic import BaseModel, Field


class ClarificationQuestion(BaseModel):
    id: str
    question: str
    type: str
    required: bool = True
    helper_text: str = ""
    options: list[str] = Field(default_factory=list)


class ClarificationAnswer(BaseModel):
    question_id: str
    answer: str


class ClarificationGenerateRequest(BaseModel):
    user_id: str


class ClarificationGenerateResult(BaseModel):
    project_id: str
    status: str
    questions: list[ClarificationQuestion]


class ClarificationGenerateResponse(BaseModel):
    clarification: ClarificationGenerateResult


class ClarificationAnswersRequest(BaseModel):
    user_id: str
    answers: list[ClarificationAnswer]


class ClarificationAnswersResult(BaseModel):
    project_id: str
    status: str
    answer_count: int


class ClarificationAnswersResponse(BaseModel):
    clarification: ClarificationAnswersResult
