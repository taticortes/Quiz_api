# Schemas Pydantic para validar las operaciones sobre preguntas, incluye validaciones sencillas (3-5 opciones y rango de índice correcto).

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, field_validator, model_validator 


class QuestionBase(BaseModel):
    pregunta: str
    opciones: List[str]
    respuesta_correcta: int
    explicacion: Optional[str] = None
    categoria: str
    dificultad: str

   
    @field_validator('opciones', mode='after') 
    def validar_cantidad_opciones(cls, v: List[str]):
        #Validar que haya entre 3 y 5 opciones.
        if not (3 <= len(v) <= 5):
            raise ValueError('Debe tener entre 3 y 5 opciones.')
        return v

    
    def validar_indice_opcion(self):
        #Validar que el índice de la opción correcta esté dentro del rango.
        v = self.respuesta_correcta
        opciones = self.opciones
        
        # Esta validación ahora se ejecuta DESPUÉS de que el modelo se ha inicializado
        if not (0 <= v < len(opciones)):
            raise ValueError(
                f'El índice de la respuesta correcta ({v}) debe ser entre 0 y {len(opciones) - 1}.'
            )
        return self


class QuestionCreate(QuestionBase):
    #Schema para creación/actualización de preguntas.
    pass


class QuestionResponse(QuestionBase):
    id: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class QuestionFilter(BaseModel):
    categoria: Optional[str] = None
    dificultad: Optional[str] = None
    skip: int = 0
    limit: int = 10