#Schemas para las sesiones de quiz. Mantienen la información que se envía/recibe por la API sobre `QuizSession`.

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class QuizSessionBase(BaseModel):
    usuario_nombre: Optional[str] = None


class QuizSessionCreate(QuizSessionBase):
    #Schema para iniciar una nueva sesión (solo nombre opcional).
    pass


class QuizSessionResponse(QuizSessionBase):
    id: int
    fecha_inicio: datetime
    fecha_fin: Optional[datetime] = None
    puntuacion_total: int
    preguntas_respondidas: int
    preguntas_correctas: int
    estado: str
    tiempo_total_segundos: Optional[int] = None

    class Config:
        from_attributes = True
