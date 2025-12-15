#Schemas para las respuestas enviadas por los usuarios, incluye el esquema de creación y el de respuesta.
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AnswerBase(BaseModel):
    quiz_session_id: int
    question_id: int
    respuesta_seleccionada: int
    tiempo_respuesta_segundos: Optional[int] = None


class AnswerCreate(AnswerBase):
    """Schema para crear una respuesta (request body)."""
    pass


class AnswerResponse(AnswerBase):
    id: int
    es_correcta: bool
    created_at: datetime

    class Config:
        from_attributes = True
