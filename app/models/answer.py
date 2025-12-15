from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.orm import relationship


class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, index=True)
    # Foreign keys hacia sesión y pregunta
    quiz_session_id = Column(Integer, ForeignKey("quiz_sessions.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))

    # Respuesta elegida por el usuario y si fue correcta
    respuesta_seleccionada = Column(Integer, nullable=False)
    es_correcta = Column(Boolean)
    tiempo_respuesta_segundos = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=func.now())

    # Relaciones ORM para poder navegar desde la respuesta
    session = relationship("QuizSession", back_populates="answers")
    question = relationship("Question", back_populates="answers")
