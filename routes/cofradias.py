from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.database import get_db
from models.cofradia import Cofradia

router = APIRouter(prefix="/cofradias", tags=["Cofradias"])


class CofradiaCreate(BaseModel):
    nombre: str
    ciudad: str = "Malaga"
    dia_salida: str | None = None
    fecha_fundacion: datetime | None = None


@router.get("")
@router.get("/")
def listar_cofradias(db: Session = Depends(get_db)):
    return db.query(Cofradia).all()


@router.post("")
@router.post("/")
def crear_cofradia(datos: CofradiaCreate, db: Session = Depends(get_db)):
    cofradia = Cofradia(**datos.model_dump())
    db.add(cofradia)
    db.commit()
    db.refresh(cofradia)
    return cofradia
