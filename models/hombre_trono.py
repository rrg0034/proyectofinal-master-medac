from sqlalchemy import Column, Integer, Float, Boolean, String, ForeignKey
from models.base import Base

class HombreDeTrono(Base):
    __tablename__ = "hombres_trono"

    id = Column(Integer, primary_key=True)

    trono_id = Column(Integer, ForeignKey("tronos.id"))
    # participacion_id = Column(Integer, ForeignKey("participaciones.id"))

    altura_hombro = Column(Float)
    talla = Column(Integer, nullable=True)

    apto = Column(Boolean, default=True)

    # cabeza, centro, cola, submarino
    posicion = Column(String)

    varal = Column(Integer)
    puesto = Column(Integer)

    antiguedad = Column(Integer)
    experiencia = Column(Integer)
    edad = Column(Integer)