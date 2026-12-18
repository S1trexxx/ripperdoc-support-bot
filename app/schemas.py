from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, field_validator

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Логин пациента")
    password: str = Field(..., min_length=6, max_length=100, description="Код доступа")

    @field_validator("username", "password")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Поле не может состоять только из пробелов")
        return v.strip()

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class SessionResponse(BaseModel):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    session_id: int = Field(..., gt=0, description="ID активной диагностической сессии")
    text: str = Field(..., min_length=1, max_length=1000, description="Запрос к системе")

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Сообщение не может быть пустым")
        return v.strip()

class MessageResponse(BaseModel):
    id: int
    sender: str
    text: str
    created_at: datetime

    class Config:
        from_attributes = True

class ChatTurnResponse(BaseModel):
    user_message: MessageResponse
    bot_message: MessageResponse

class HistoryResponse(BaseModel):
    session_id: int
    messages: List[MessageResponse]
