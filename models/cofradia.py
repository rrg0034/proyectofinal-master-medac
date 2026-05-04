from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from models.base import Base

class Cofradia(Base):
    __tablename__ = "cofradias"

    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    fecha_fundacion = Column(DateTime)
    ciudad = Column(String, default="Malaga")
    dia_salida = Column(String, nullable=True)

    hermanos = relationship("Hermano", back_populates="cofradia")
    tronos = relationship("Trono", back_populates="cofradia")
