from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from models.hermandad import Hermandad

router = APIRouter(prefix="/hermandades", tags=["Hermandad"])

@router.post("/crear")
def crear_hermandad(nombre: str, db: Session = Depends(get_db)):
    hermandad = Hermandad(nombre=nombre)
    db.add(hermandad)
    db.commit()
    db.refresh(hermandad)

    return hermandad

@router.get("/")
def listar(db: Session = Depends(get_db)):
    return db.query(Hermandad).all()