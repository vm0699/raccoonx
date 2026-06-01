from pydantic import BaseModel


class PromptSaveRequest(BaseModel):
    user_id: str
    prompt: str
    source: str = "text"
    template_id: str | None = None


class PromptSession(BaseModel):
    id: str
    project_id: str
    user_id: str
    source: str
    template_id: str | None = None
    prompt: str
    status: str
    next_step: str
    created_at: str
    updated_at: str


class PromptSessionResponse(BaseModel):
    session: PromptSession


class ClarificationQuestion(BaseModel):
    id: str
    question: str
    type: str
    required: bool = True


class ClarificationAnswer(BaseModel):
    question_id: str
    answer: str


class ClarificationCreateRequest(BaseModel):
    user_id: str
    questions: list[ClarificationQuestion]
    answers: list[ClarificationAnswer] = []


class ClarificationUpdateRequest(BaseModel):
    user_id: str
    answers: list[ClarificationAnswer]


class ClarificationStatus(BaseModel):
    project_id: str
    status: str
    question_count: int | None = None
    answer_count: int


class ClarificationResponse(BaseModel):
    clarification: ClarificationStatus
