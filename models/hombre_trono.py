from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from models.base import Base

class HombreDeTrono(Base):
    __tablename__ = "hombres_trono"

    id = Column(Integer, primary_key=True)

    hermano_id = Column(Integer, ForeignKey("hermanos.id"), nullable=False)
    trono_id = Column(Integer, ForeignKey("tronos.id"))

    altura_total = Column(Float, nullable=True)
    altura_hombro = Column(Float, nullable=False)
    talla = Column(Integer, nullable=True)

    apto = Column(Boolean, default=True)
    disponible = Column(Boolean, default=True)

    posicion = Column(String, default="centro")
    observaciones = Column(Text, nullable=True)

    puesto_anterior_codigo = Column(String, nullable=True)

    antiguedad_trono = Column(Integer, default=0)
    experiencia = Column(Integer, default=0)

    hermano = relationship("Hermano", back_populates="hombres_trono")
    trono = relationship("Trono", back_populates="hombres_trono")
    resultados = relationship("ResultadoTallaje", back_populates="hombre_trono")
