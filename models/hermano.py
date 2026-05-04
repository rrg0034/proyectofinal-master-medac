from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from models.base import Base

class Hermano(Base):
    __tablename__ = "hermanos"

    id = Column(Integer, primary_key=True)
    nombre = Column(String)
    apellidos = Column(String)
    edad = Column(Integer)
    antiguedad = Column(Integer, default=0)

    activo = Column(Boolean, default=True)

    cofradia_id = Column(Integer, ForeignKey("cofradias.id"))
    cofradia = relationship("Cofradia", back_populates="hermanos")
    hombres_trono = relationship("HombreDeTrono", back_populates="hermano")
