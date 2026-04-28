from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from services.tallaje import tallar_trono_realista
from services.generar_datos import generar_hombres_de_trono
from models.hombre_trono import HombreDeTrono

router = APIRouter(prefix="/hombres-trono", tags=["Hombres de Trono"])


@router.post("/generar")
def generar(trono_id: int, db: Session = Depends(get_db)):
    return generar_hombres_de_trono(db, trono_id)


@router.post("/tallar")
def tallar(trono_id: int, db: Session = Depends(get_db)):
    return tallar_trono_realista(db, trono_id)


@router.get("/")
def listar(db: Session = Depends(get_db)):
    return db.query(HombreDeTrono).all()