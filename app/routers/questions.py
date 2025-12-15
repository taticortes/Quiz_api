from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.question import Question as QuestionModel
from app.schemas.question import (
    QuestionCreate,
    QuestionResponse,
    QuestionFilter,
)
from sqlalchemy import func


router = APIRouter(prefix="/questions", tags=["Questions"])


@router.post("/", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
def create_question(question: QuestionCreate, db: Session = Depends(get_db)):
    db_question = QuestionModel(**question.model_dump())
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question


@router.get("/", response_model=List[QuestionResponse])
def list_questions(
    db: Session = Depends(get_db),
    categoria: Optional[str] = Query(None),
    dificultad: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
):

    query = db.query(QuestionModel).filter(QuestionModel.is_active == True)

    if categoria:
        query = query.filter(QuestionModel.categoria == categoria)
    if dificultad:
        query = query.filter(QuestionModel.dificultad == dificultad)

    questions = query.offset(skip).limit(limit).all()
    return questions


@router.get("/{question_id}", response_model=QuestionResponse)
def get_question(question_id: int, db: Session = Depends(get_db)):
    #Obtener una pregunta por su ID (si está activa).
    question = (
        db.query(QuestionModel)
        .filter(QuestionModel.id == question_id, QuestionModel.is_active == True)
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada.")
    return question


@router.get("/random/", response_model=List[QuestionResponse])
def get_random_questions(limit: int = Query(5, ge=1, le=50), db: Session = Depends(get_db)):
       #Devolver preguntas aleatorias
    questions = (
        db.query(QuestionModel)
        .filter(QuestionModel.is_active == True)
        .order_by(func.random())
        .limit(limit)
        .all()
    )
    return questions


@router.put("/{question_id}", response_model=QuestionResponse)
def update_question(question_id: int, updated_data: QuestionCreate, db: Session = Depends(get_db)):
    #Actualizar una pregunta existente.

    question = (
        db.query(QuestionModel)
        .filter(QuestionModel.id == question_id, QuestionModel.is_active == True)
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada.")

    for key, value in updated_data.model_dump().items():
        setattr(question, key, value)

    db.commit()
    db.refresh(question)
    return question


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(question_id: int, db: Session = Depends(get_db)):
    #Soft delete: marcar la pregunta como inactiva
    question = (
        db.query(QuestionModel)
        .filter(QuestionModel.id == question_id, QuestionModel.is_active == True)
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada.")

    question.is_active = False
    db.commit()
    return


@router.post("/bulk/", response_model=List[QuestionResponse], status_code=status.HTTP_201_CREATED)
def create_bulk_questions(questions: List[QuestionCreate], db: Session = Depends(get_db)):
    # Crear múltiples preguntas en una sola llamada.
    new_questions = [QuestionModel(**q.model_dump()) for q in questions]
    try:
        db.add_all(new_questions)
        db.commit()
        # Refrescar para que SQLAlchemy cargue IDs y timestamps
        for q in new_questions:
            db.refresh(q)
        return new_questions
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al insertar preguntas en bloque.")
