
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from services import generar_datos
from database.database import get_db
from models.hermano import Hermano

router = APIRouter(prefix="/hermanos", tags=["Hermanos"])


@router.post("/generar")
def generar():
    return generar_datos.crear_hermanos(100)


@router.get("/")
def listar_hermanos(db: Session = Depends(get_db)):
    hermanos = db.query(Hermano).all()

    return [
        {
            "id": h.id,
            "nombre": h.nombre,
            "apellidos": h.apellidos,
            "edad": h.edad,
            "antiguedad": h.antiguedad,
            "activo": h.activo,
        }
        for h in hermanos
    ]