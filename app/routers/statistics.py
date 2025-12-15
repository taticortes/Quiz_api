from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Dict, Any, List
from app.database import get_db

from app.models.question import Question as QuestionModel
from app.models.quiz_session import QuizSession as SessionModel
from app.models.answer import Answer as AnswerModel


router = APIRouter(prefix="/statistics", tags=["Statistics"])

StatsResponse = Dict[str, Any]


@router.get("/global", response_model=StatsResponse)
def global_statistics(db: Session = Depends(get_db)):
    #Estadísticas generales del sistema, devuelve totales y categorías más difíciles.
    
    total_active_questions = db.query(QuestionModel).filter(QuestionModel.is_active == True).count()
    total_completed_sessions = db.query(SessionModel).filter(SessionModel.estado == "completado").count()

    total_correct = db.query(func.sum(SessionModel.preguntas_correctas)).scalar() or 0
    total_answered = db.query(func.sum(SessionModel.preguntas_respondidas)).scalar() or 0

    avg_success_rate = (total_correct / total_answered) * 100 if total_answered > 0 else 0

    error_stats = (
        db.query(
            QuestionModel.categoria,
            func.avg(case((AnswerModel.es_correcta == False, 1), else_=0)).label("error_rate"),
        )
        .join(AnswerModel)
        .group_by(QuestionModel.categoria)
        .order_by(func.avg(case((AnswerModel.es_correcta == False, 1), else_=0)).desc())
        .limit(3)
        .all()
    )

    return {
        "total_active_questions": total_active_questions,
        "total_completed_sessions": total_completed_sessions,
        "average_success_rate": round(avg_success_rate, 2),
        "most_difficult_categories": [
            {"categoria": cat, "error_rate": round(rate, 2)} for cat, rate in error_stats
        ],
    }


@router.get("/session/{session_id}", response_model=StatsResponse)
def session_statistics(session_id: int, db: Session = Depends(get_db)):
    #Estadísticas detalladas para una sesión específica.
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada.")

    answers_detail = (
        db.query(AnswerModel, QuestionModel.pregunta, QuestionModel.respuesta_correcta)
        .filter(AnswerModel.quiz_session_id == session_id)
        .join(QuestionModel)
        .all()
    )

    acierto_rate = (
        session.preguntas_correctas / session.preguntas_respondidas * 100
        if session.preguntas_respondidas > 0
        else 0
    )
    avg_time = (
        db.query(func.avg(AnswerModel.tiempo_respuesta_segundos))
        .filter(AnswerModel.quiz_session_id == session_id)
        .scalar()
    )

    return {
        "session_id": session.id,
        "final_score": session.puntuacion_total,
        "success_percentage": round(acierto_rate, 2),
        "avg_time_per_question_seconds": round(avg_time, 2) if avg_time else None,
        "detailed_answers": [
            {
                "question": q.pregunta,
                "user_selected": a.respuesta_seleccionada,
                "correct_index": correct_index,
                "is_correct": a.es_correcta,
                "time_taken": a.tiempo_respuesta_segundos,
            }
            for a, q, correct_index in answers_detail
        ],
    }


@router.get("/questions/difficult", response_model=List[StatsResponse])
def difficult_questions_statistics(db: Session = Depends(get_db), limit: int = 10):
    #Preguntas con mayor cantidad de respuestas incorrectas.
    question_stats = (
        db.query(
            QuestionModel.id,
            QuestionModel.pregunta,
            func.count(AnswerModel.id).label("total_answered"),
            func.sum(case((AnswerModel.es_correcta == False, 1), else_=0)).label("incorrect_count"),
        )
        .join(AnswerModel)
        .group_by(QuestionModel.id, QuestionModel.pregunta)
        .having(func.count(AnswerModel.id) > 0)
        .order_by(func.sum(case((AnswerModel.es_correcta == False, 1), else_=0)).desc())
        .limit(limit)
        .all()
    )

    result = []
    for id, pregunta, total_answered, incorrect_count in question_stats:
        error_rate = (incorrect_count / total_answered) * 100 if total_answered > 0 else 0
        result.append(
            {
                "question_id": id,
                "pregunta": pregunta,
                "total_answered": total_answered,
                "incorrect_count": incorrect_count,
                "error_rate_percent": round(error_rate, 2),
            }
        )

    return result


@router.get("/categories", response_model=List[StatsResponse])
def category_performance(db: Session = Depends(get_db)):
    #Rendimiento promedio por categoría y cantidad de preguntas.
    category_stats = (
        db.query(
            QuestionModel.categoria,
            func.count(QuestionModel.id).label("total_questions"),
            func.avg(case((AnswerModel.es_correcta == True, 1), else_=0)).label("avg_correct_rate"),
        )
        .join(AnswerModel, isouter=True)
        .group_by(QuestionModel.categoria)
        .all()
    )

    result = []
    for categoria, total_questions, avg_correct_rate in category_stats:
        result.append(
            {
                "categoria": categoria,
                "total_questions": total_questions,
                "average_performance_percent": round(avg_correct_rate * 100, 2)
                if avg_correct_rate is not None
                else 0,
            }
        )

    return result
