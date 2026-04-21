from sqlalchemy import Column, Integer, Float, Boolean, String, ForeignKey
from models.base import Base

class HombreDeTrono(Base):
    __tablename__ = "hombres_trono"

    id = Column(Integer, primary_key=True)

    participacion_id = Column(Integer, ForeignKey("participaciones.id"))

    altura_hombro = Column(Float)
    talla = Column(Integer, nullable=True)

    apto = Column(Boolean, default=True)

    # cabeza, centro, cola, submarino
    posicion = Column(String)

    varal = Column(Integer)
    puesto = Column(Integer)