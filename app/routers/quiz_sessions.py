from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.quiz_session import QuizSession
from app.models.answer import Answer
from app.schemas.quiz_session import QuizSessionCreate, QuizSessionResponse
from app.schemas.answer import AnswerCreate, AnswerResponse
from app.services import quiz_service


router_sessions = APIRouter(prefix="/quiz-sessions", tags=["Quiz Sessions"])


@router_sessions.post("/", response_model=QuizSessionResponse, status_code=status.HTTP_201_CREATED)
def start_session(data: QuizSessionCreate, db: Session = Depends(get_db)):
    """Iniciar una nueva sesión de quiz (estado `en_progreso`)."""
    sesion = QuizSession(usuario_nombre=data.usuario_nombre)
    db.add(sesion)
    db.commit()
    db.refresh(sesion)
    return sesion


@router_sessions.get("/", response_model=List[QuizSessionResponse])
def list_sessions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Listar sesiones con paginación simple."""
    return db.query(QuizSession).offset(skip).limit(limit).all()


@router_sessions.get("/{session_id}", response_model=QuizSessionResponse)
def get_session(session_id: int, db: Session = Depends(get_db)):
    s = db.query(QuizSession).filter(QuizSession.id == session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    return s


@router_sessions.put("/{session_id}/complete", response_model=QuizSessionResponse)
def complete_session(session_id: int, db: Session = Depends(get_db)):
    """Finalizar sesión y calcular tiempo/puntuación usando el servicio."""
    return quiz_service.finalizar_sesion(db, session_id)


@router_sessions.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(session_id: int, db: Session = Depends(get_db)):
    s = db.query(QuizSession).filter(QuizSession.id == session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    db.delete(s)
    db.commit()
    return


router_answers = APIRouter(prefix="/answers", tags=["Answers"])


@router_answers.post("/", response_model=AnswerResponse, status_code=status.HTTP_201_CREATED)
def submit_answer(data: AnswerCreate, db: Session = Depends(get_db)):
    """Registrar una respuesta: delega validaciones al servicio."""
    return quiz_service.registrar_respuesta(db, data)


@router_answers.get("/session/{session_id}", response_model=List[AnswerResponse])
def get_answers_by_session(session_id: int, db: Session = Depends(get_db)):
    return db.query(Answer).filter(Answer.quiz_session_id == session_id).all()


@router_answers.get("/{answer_id}", response_model=AnswerResponse)
def get_answer_detail(answer_id: int, db: Session = Depends(get_db)):
    a = db.query(Answer).filter(Answer.id == answer_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Respuesta no encontrada")
    return a


@router_answers.put("/{answer_id}", response_model=AnswerResponse)
def update_answer(answer_id: int, data: AnswerCreate, db: Session = Depends(get_db)):
    #Permite corregir una respuesta (se actualiza el seleccionado).

    a = db.query(Answer).filter(Answer.id == answer_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Respuesta no encontrada")

    a.respuesta_seleccionada = data.respuesta_seleccionada
    db.commit()
    db.refresh(a)
    return a
