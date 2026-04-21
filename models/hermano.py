from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from models.base import Base

class Hermano(Base):
    __tablename__ = "hermanos"

    id = Column(Integer, primary_key=True)
    nombre = Column(String)
    apellidos = Column(String)
    edad = Column(Integer)
    antiguedad = Column(Integer)

    activo = Column(Boolean, default=True)

    cofradia_id = Column(Integer, ForeignKey("cofradias.id"))