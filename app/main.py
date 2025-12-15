#Punto de entrada de la API. Aquí se crea la instancia de FastAPI,se aseguran las tablas en la base de datos al inicio y se registran los routers para preguntas, sesiones, respuestas y estadísticas.
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.models import question, quiz_session, answer

from app.routers import questions
from app.routers import quiz_sessions
from app.routers import statistics


@asynccontextmanager
async def lifespan(app: FastAPI):
    
    Base.metadata.create_all(bind=engine)
    print("Base de datos y tablas creadas (si no existían).")
    yield


app = FastAPI(
    title="API REST para Quiz Interactivo",
    version="1.0.0",
    description="Backend para la gestión de preguntas, sesiones de quiz y estadísticas.",
    lifespan=lifespan,
)

app.include_router(questions.router)
app.include_router(quiz_sessions.router_sessions)
app.include_router(quiz_sessions.router_answers)
app.include_router(statistics.router)


@app.get("/")
def root():
    return {"message": "API funcionando. Visita /docs para la documentación"}
