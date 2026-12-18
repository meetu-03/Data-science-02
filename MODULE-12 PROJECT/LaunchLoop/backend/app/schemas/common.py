"""Common API envelope schemas."""
from typing import Any
from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorEnvelope(BaseModel):
    success: bool = False
    error: ErrorDetail


class SuccessEnvelope(BaseModel):
    success: bool = True
    data: Any
    message: str = "Request completed successfully"
