#Lógica: registrar respuestas y finalizar sesiones.
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime

from app.models.quiz_session import QuizSession
from app.models.answer import Answer
from app.models.question import Question
from app.schemas.answer import AnswerCreate


def registrar_respuesta(db: Session, answer_data: AnswerCreate):
     #Registrar y validar una respuesta enviada por el usuario.

    #Verifica que la sesión exista y esté en progreso.
    # Verifica que la pregunta exista y esté activa.
    # Evita respuestas duplicadas en la misma sesión.
    # Calcula si la respuesta es correcta y actualiza la sesión.
    
    session = db.query(QuizSession).filter(QuizSession.id == answer_data.quiz_session_id).first()
    question = db.query(Question).filter(Question.id == answer_data.question_id).first()

    if not session or session.estado != "en_progreso":
        raise HTTPException(status_code=400, detail="Sesión de quiz inválida o no activa.")
    if not question or not question.is_active:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada o inactiva.")

    existing_answer = (
        db.query(Answer)
        .filter(
            Answer.quiz_session_id == answer_data.quiz_session_id,
            Answer.question_id == answer_data.question_id,
        )
        .first()
    )

    if existing_answer:
        raise HTTPException(status_code=400, detail="Esta pregunta ya fue respondida en esta sesión.")

    if not (0 <= answer_data.respuesta_seleccionada < len(question.opciones)):
        raise HTTPException(status_code=400, detail="Índice de respuesta seleccionada fuera de rango.")

    es_correcta = (answer_data.respuesta_seleccionada == question.respuesta_correcta)

    db_answer = Answer(**answer_data.model_dump(), es_correcta=es_correcta)
    db.add(db_answer)

    # Actualizar contador en la sesión
    session.preguntas_respondidas += 1
    if es_correcta:
        session.preguntas_correctas += 1
        session.puntuacion_total += 1  # 1 punto por respuesta correcta 

    db.commit()
    db.refresh(db_answer)
    return db_answer


def finalizar_sesion(db: Session, session_id: int):
    #Finalizar una sesión: marcar fecha de fin, calcular tiempo y cambiar estado.
    session = db.query(QuizSession).filter(QuizSession.id == session_id).first()

    if not session or session.estado == "completado":
        raise HTTPException(status_code=404, detail="Sesión no encontrada o ya completada.")

    session.fecha_fin = datetime.now()
    session.estado = "completado"

    time_diff = session.fecha_fin - session.fecha_inicio
    session.tiempo_total_segundos = int(time_diff.total_seconds())

    db.commit()
    db.refresh(session)
    return session
