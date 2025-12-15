#Script para generar datos de prueba mínimos:Inserta 15 preguntas si no hay preguntas Simula 3 sesiones completadas con respuestas
import os
import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from time import sleep


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import Base, SessionLocal, engine
from app.models.question import Question
from app.models.quiz_session import QuizSession
from app.models.answer import Answer

QUESTIONS_DATA = [
    {
        "pregunta": "¿Qué ORM utiliza Python por defecto para la mayoría de proyectos de FastAPI y es el requerido en este examen?",
        "opciones": ["Django ORM", "SQLAlchemy", "Peewee", "Tortoise ORM"],
        "respuesta_correcta": 1,
        "explicacion": "SQLAlchemy es el ORM más popular y versátil en Python.",
        "categoria": "Python y FastAPI",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿Cuál es el código HTTP de respuesta para una creación exitosa (POST)?",
        "opciones": ["200 OK", "201 Created", "204 No Content", "400 Bad Request"],
        "respuesta_correcta": 1,
        "explicacion": "El código 201 (Created) se utiliza específicamente para indicar que se ha creado un nuevo recurso.",
        "categoria": "APIs REST",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿En qué archivo principal se debe inicializar la instancia de FastAPI y registrar los routers?",
        "opciones": ["app/__init__.py", "app/database.py", "app/main.py", "app/services/quiz_service.py"],
        "respuesta_correcta": 2,
        "explicacion": "El archivo 'app/main.py' es el punto de entrada principal.",
        "categoria": "Python y FastAPI",
        "dificultad": "medio"
    },
    {
        "pregunta": "¿Qué módulo de Pydantic se utiliza para la validación de datos de entrada y salida?",
        "opciones": ["SQLModel", "BaseModel", "DataValidator", "SchemaModel"],
        "respuesta_correcta": 1,
        "explicacion": "BaseModel de Pydantic es la clase base para definir los esquemas de datos.",
        "categoria": "Python y FastAPI",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿Qué campo de un modelo SQLAlchemy se debe usar para conectar dos tablas en una relación One-to-Many?",
        "opciones": ["Primary Key", "Relationship", "Index", "Foreign Key"],
        "respuesta_correcta": 3,
        "explicacion": "La Foreign Key establece el enlace referencial entre modelos.",
        "categoria": "Base de Datos",
        "dificultad": "medio"
    },
    {
        "pregunta": "¿Cómo se implementa el 'Soft Delete' para una pregunta en este proyecto?",
        "opciones": ["Eliminando el registro de la BD", "Estableciendo el campo 'is_active' a False", "Cambiando la categoría a 'eliminado'", "Usando la cláusula WHERE NOT EXISTS"],
        "respuesta_correcta": 1,
        "explicacion": "El soft delete consiste en marcar el registro como inactivo.",
        "categoria": "APIs REST",
        "dificultad": "medio"
    },
    {
        "pregunta": "¿Qué tipo de dato de SQLAlchemy es ideal para guardar la lista de opciones de una pregunta?",
        "opciones": ["String", "Integer", "JSON", "Boolean"],
        "respuesta_correcta": 2,
        "explicacion": "El tipo JSON permite almacenar estructuras de datos complejas de manera nativa.",
        "categoria": "Base de Datos",
        "dificultad": "difícil"
    },
    {
        "pregunta": "¿Qué módulo de Python se utiliza para la gestión de dependencias de bases de datos (`db: Session = Depends(get_db)`)?",
        "opciones": ["SQLAlchemy", "FastAPI's Depends", "Pydantic's BaseModel", "Uvicorn"],
        "respuesta_correcta": 1,
        "explicacion": "La función `Depends` es una característica de FastAPI para la inyección de dependencias.",
        "categoria": "Python y FastAPI",
        "dificultad": "medio"
    },
    {
        "pregunta": "¿Cuál es la función principal del servicio `quiz_service.py` en este proyecto?",
        "opciones": ["Definir los endpoints", "Manejar la conexión a la BD", "Contener la lógica de negocio (calcular puntuación, validar respuestas)", "Definir los modelos de datos"],
        "respuesta_correcta": 2,
        "explicacion": "Los servicios se utilizan para aislar la lógica de negocio compleja de los routers.",
        "categoria": "Estructura del Proyecto",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿Qué parámetro se utiliza en el método GET para implementar la paginación?",
        "opciones": ["offset y size", "start y end", "page y count", "skip y limit"],
        "respuesta_correcta": 3,
        "explicacion": "La convención común de FastAPI/SQLAlchemy utiliza 'skip' (offset) y 'limit' (número de registros).",
        "categoria": "APIs REST",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿Qué decorador de FastAPI se usa para definir una función como un endpoint que finaliza una sesión?",
        "opciones": ["@router.get", "@router.post", "@router.put", "@router.delete"],
        "respuesta_correcta": 2,
        "explicacion": "PUT se utiliza para actualizar un recurso completo, como cambiar el estado de una sesión a 'completado'.",
        "categoria": "Python y FastAPI",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿Qué pasa si un usuario intenta registrar una respuesta duplicada (misma sesión, misma pregunta)?",
        "opciones": ["Se actualiza la respuesta", "Se crea un nuevo registro", "Se lanza una excepción 400 Bad Request", "Se ignora la solicitud"],
        "respuesta_correcta": 2,
        "explicacion": "La lógica prohíbe respuestas duplicadas, resultando en un error 400.",
        "categoria": "Validación",
        "dificultad": "difícil"
    },
    {
        "pregunta": "¿Qué tipo de dato almacena el campo `tiempo_total_segundos` en `QuizSession`?",
        "opciones": ["Float", "String", "Integer", "DateTime"],
        "respuesta_correcta": 2,
        "explicacion": "Se almacena como un Integer para representar los segundos totales.",
        "categoria": "Base de Datos",
        "dificultad": "medio"
    },
    {
        "pregunta": "¿Qué módulo de Python se utiliza para crear y gestionar la configuración basada en el archivo .env?",
        "opciones": ["ConfigParser", "python-dotenv", "os.environ", "json"],
        "respuesta_correcta": 1,
        "explicacion": "La librería `python-dotenv` es la herramienta estándar.",
        "categoria": "Configuración",
        "dificultad": "fácil"
    },
    {
        "pregunta": "¿Cuál es la sintaxis correcta para acceder a un parámetro de ruta en un endpoint de FastAPI?",
        "opciones": ["/items?id={id}", "/items/[id]", "/items/{item_id}", "/items(item_id)"],
        "respuesta_correcta": 2,
        "explicacion": "Se usan llaves `{}` para definir parámetros de ruta.",
        "categoria": "Python y FastAPI",
        "dificultad": "fácil"
    }
]


def create_all_tables_if_not_exist():
    #Asegura que todas las tablas existan antes de insertar datos.
    print("-> Creando tablas si no existen...")
    Base.metadata.create_all(bind=engine)

def insert_questions(db: Session):
    #Inserta las 15 preguntas de prueba si no hay preguntas ya cargadas.
    if db.query(Question).count() == 0:
        print("-> Insertando 15 preguntas de prueba...")
        questions_to_insert = [Question(**data) for data in QUESTIONS_DATA]
        db.add_all(questions_to_insert)
        db.commit()
        return db.query(Question).all()
    else:
        print("-> Ya existen preguntas, omitiendo inserción.")
        return db.query(Question).all()

def simulate_sessions(db: Session, questions: list):
    #Simula 3 sesiones completadas para generar datos de estadística.
    print("-> Simulando 3 sesiones de quiz completadas...")
    
   
    q1_start = datetime.now()
    session1 = QuizSession(usuario_nombre="Alumno_A", estado="en_progreso", fecha_inicio=q1_start)
    db.add(session1)
    db.flush() # Obtener el ID de sesión
    
    correct_count_s1 = 0
    
    # Responder 5 preguntas (4 correctas, 1 incorrecta)
    for i in range(5):
        q = questions[i]
        respuesta_usuario = q.respuesta_correcta if i < 4 else (q.respuesta_correcta + 1) % len(q.opciones) # 4/5 correctas
        es_correcta = (respuesta_usuario == q.respuesta_correcta)
        
        db.add(Answer(
            quiz_session_id=session1.id,
            question_id=q.id,
            respuesta_seleccionada=respuesta_usuario,
            es_correcta=es_correcta,
            tiempo_respuesta_segundos=8 + i 
        ))
        if es_correcta: correct_count_s1 += 1

    session1.preguntas_respondidas = 5
    session1.preguntas_correctas = correct_count_s1
    session1.puntuacion_total = correct_count_s1
    session1.fecha_fin = q1_start + timedelta(seconds=60)
    session1.tiempo_total_segundos = 60
    session1.estado = "completado"
    
    
   
    q2_start = datetime.now()
    session2 = QuizSession(usuario_nombre="Alumno_B", estado="en_progreso", fecha_inicio=q2_start)
    db.add(session2)
    db.flush()
    
    correct_count_s2 = 0
    
    # Responder 5 preguntas (1 correcta, 4 incorrectas)
    for i in range(5, 10):
        q = questions[i]
        respuesta_usuario = q.respuesta_correcta if i == 5 else (q.respuesta_correcta + 1) % len(q.opciones) # 1/5 correcta
        es_correcta = (respuesta_usuario == q.respuesta_correcta)
        
        db.add(Answer(
            quiz_session_id=session2.id,
            question_id=q.id,
            respuesta_seleccionada=respuesta_usuario,
            es_correcta=es_correcta,
            tiempo_respuesta_segundos=12 + i 
        ))
        if es_correcta: correct_count_s2 += 1

    session2.preguntas_respondidas = 5
    session2.preguntas_correctas = correct_count_s2
    session2.puntuacion_total = correct_count_s2
    session2.fecha_fin = q2_start + timedelta(seconds=120)
    session2.tiempo_total_segundos = 120
    session2.estado = "completado"
    
    
    
    q3_start = datetime.now()
    session3 = QuizSession(usuario_nombre="Alumno_C", estado="en_progreso", fecha_inicio=q3_start)
    db.add(session3)
    db.flush()

    correct_count_s3 = 0
    
    # Responder 5 preguntas (2 correctas, 3 incorrectas)
    for i in range(10, 15):
        q = questions[i]
        is_correct_sim = i % 2 == 0  
        respuesta_usuario = q.respuesta_correcta if is_correct_sim else (q.respuesta_correcta + 1) % len(q.opciones)
        es_correcta = (respuesta_usuario == q.respuesta_correcta)
        
        db.add(Answer(
            quiz_session_id=session3.id,
            question_id=q.id,
            respuesta_seleccionada=respuesta_usuario,
            es_correcta=es_correcta,
            tiempo_respuesta_segundos=10 + i 
        ))
        if es_correcta: correct_count_s3 += 1

    session3.preguntas_respondidas = 5
    session3.preguntas_correctas = correct_count_s3
    session3.puntuacion_total = correct_count_s3
    session3.fecha_fin = q3_start + timedelta(seconds=90)
    session3.tiempo_total_segundos = 90
    session3.estado = "completado"
    
    db.commit()
    print("-> 3 sesiones completadas con respuestas registradas.")


def main():
    #Función principal para generar los datos de prueba."""
    create_all_tables_if_not_exist()
    
    db = SessionLocal()
    try:
        # 1. Insertar preguntas
        all_questions = insert_questions(db)
        
        if all_questions:
            # 2. Simular sesiones y respuestas
            simulate_sessions(db, all_questions)
            
        print("\n🎉 ¡Datos de prueba cargados con éxito!")
        print(f"El archivo de base de datos 'quiz.db' está listo para su entrega.")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Ocurrió un error al cargar los datos: {e}")
        
    finally:
        db.close()

if __name__ == "__main__":
    main()