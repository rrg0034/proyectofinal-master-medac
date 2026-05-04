from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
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
    peso = Column(Integer)
    puestos_submarino = Column(Integer, default=0)
    altura_referencia_hombro = Column(Float, default=150.0)
    permitir_submarino = Column(Boolean, default=False)

    cofradia = relationship("Cofradia", back_populates="tronos")
    varales_detalle = relationship("Varal", back_populates="trono", cascade="all, delete-orphan")
    puestos = relationship("PuestoTrono", back_populates="trono", cascade="all, delete-orphan")
    configuracion_tallaje = relationship(
        "ConfiguracionTallajeTrono",
        back_populates="trono",
        uselist=False,
        cascade="all, delete-orphan",
    )
    hombres_trono = relationship("HombreDeTrono", back_populates="trono")
    resultados_tallaje = relationship("ResultadoTallaje", back_populates="trono", cascade="all, delete-orphan")

    @property
    def capacidad(self):
        return (self.varales or 0) * (self.hombres_por_varal or 0) + (self.puestos_submarino or 0)
