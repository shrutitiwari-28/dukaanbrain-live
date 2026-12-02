from pydantic import BaseModel


class InterpretRequest(BaseModel):
    transcript: str
    language: str = "en-IN"


class AskRequest(BaseModel):
    question: str
