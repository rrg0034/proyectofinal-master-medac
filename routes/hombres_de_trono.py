from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from services.tallaje import generar_hombres_de_trono, tallar_trono_realista
from models.hombre_trono import HombreDeTrono

router = APIRouter(prefix="/hombres-trono", tags=["Hombres de Trono"])


@router.post("/generar")
def generar(trono_id: int, cantidad: int, db: Session = Depends(get_db)):
    return generar_hombres_de_trono(db, trono_id, cantidad)


@router.post("/tallar")
def tallar(trono_id: int, db: Session = Depends(get_db)):
    return tallar_trono_realista(db, trono_id)


@router.get("/")
def listar(db: Session = Depends(get_db)):
    return db.query(HombreDeTrono).all()