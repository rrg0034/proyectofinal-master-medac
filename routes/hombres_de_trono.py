from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.database import get_db
from models.hombre_trono import HombreDeTrono
from services.generar_datos import generar_hombres_de_trono

router = APIRouter(prefix="/hombres-trono", tags=["Hombres de Trono"])


class HombreTronoCreate(BaseModel):
    hermano_id: int
    trono_id: int
    altura_hombro: float
    altura_total: float | None = None
    apto: bool = True
    disponible: bool = True
    posicion: str = "centro"
    antiguedad_trono: int = 0
    experiencia: int = 0
    puesto_anterior_codigo: str | None = None
    observaciones: str | None = None


@router.post("/generar")
def generar(trono_id: int, cantidad: int | None = None, db: Session = Depends(get_db)):
    return generar_hombres_de_trono(db, trono_id, cantidad)


@router.get("")
@router.get("/")
def listar(db: Session = Depends(get_db)):
    return db.query(HombreDeTrono).all()


@router.post("")
@router.post("/")
def crear(datos: HombreTronoCreate, db: Session = Depends(get_db)):
    hombre = HombreDeTrono(**datos.model_dump())
    db.add(hombre)
    db.commit()
    db.refresh(hombre)
    return hombre
