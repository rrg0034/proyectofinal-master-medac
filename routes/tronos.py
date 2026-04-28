from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from models.trono import Trono

router = APIRouter(prefix="/tronos", tags=["Tronos"])


@router.post("/crear-trono")
def crear_trono(
    nombre: str,
    tipo: str,
    varales: int,
    hombres_por_varal: int,
    peso: int,
    cofradia_id: int,
    db: Session = Depends(get_db),
):
    trono = Trono(
        nombre=nombre,
        tipo=tipo,
        varales=varales,
        hombres_por_varal=hombres_por_varal,
        peso=peso,
        cofradia_id=cofradia_id,
    )

    db.add(trono)
    db.commit()
    db.refresh(trono)

    return {
        "id": trono.id,
        "nombre": trono.nombre,
        "tipo": trono.tipo,
        "varales": trono.varales,
        "hombres_por_varal": trono.hombres_por_varal,
        "capacidad_total": trono.varales * trono.hombres_por_varal,
        "peso": trono.peso,
    }

@router.get("/")
def listar(db: Session = Depends(get_db)):
    return db.query(Trono).all()