from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.orm import relationship


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    pregunta = Column(String, nullable=False)
    # Lista de opciones (3-5) guardada en formato JSON
    opciones = Column(JSON, nullable=False)
    respuesta_correcta = Column(Integer, nullable=False)
    explicacion = Column(Text, nullable=True)
    categoria = Column(String, index=True)
    dificultad = Column(String, index=True)
    created_at = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)

    answers = relationship("Answer", back_populates="question")
