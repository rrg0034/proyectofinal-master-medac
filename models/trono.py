from sqlalchemy import Column, Integer, String, ForeignKey
from models.base import Base

class Trono(Base):
    __tablename__ = "tronos"

    id = Column(Integer, primary_key=True)
    nombre = Column(String)

    # cristo/virgen
    tipo = Column(String)

    cofradia_id = Column(Integer, ForeignKey("cofradias.id"))

    varales = Column(Integer)
    hombres_por_varal = Column(Integer)
    # capacidad = Column(Integer)
    peso = Column(Integer)