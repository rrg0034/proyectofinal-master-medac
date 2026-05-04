from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.database import get_db
from models.hermano import Hermano
from services import generar_datos

router = APIRouter(prefix="/hermanos", tags=["Hermanos"])


class HermanoCreate(BaseModel):
    nombre: str
    apellidos: str
    edad: int
    antiguedad: int = 0
    activo: bool = True
    cofradia_id: int


@router.post("/generar")
def generar(cantidad: int = 100, cofradia_id: int = 1):
    return generar_datos.crear_hermanos(cantidad, cofradia_id)


@router.get("")
@router.get("/")
def listar_hermanos(db: Session = Depends(get_db)):
    return db.query(Hermano).all()


@router.post("")
@router.post("/")
def crear_hermano(datos: HermanoCreate, db: Session = Depends(get_db)):
    hermano = Hermano(**datos.model_dump())
    db.add(hermano)
    db.commit()
    db.refresh(hermano)
    return hermano
