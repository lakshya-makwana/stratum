from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str
    detail: dict[str, str]


class ErrorEnvelope(BaseModel):
    error: ErrorDetail
