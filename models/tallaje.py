from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from models.base import Base


class Varal(Base):
    __tablename__ = "varales"

    id = Column(Integer, primary_key=True)
    trono_id = Column(Integer, ForeignKey("tronos.id"), nullable=False)
    codigo = Column(String, nullable=False)
    lado = Column(String, nullable=False)
    orden_lateral = Column(Integer, nullable=False)

    trono = relationship("Trono", back_populates="varales_detalle")
    puestos = relationship("PuestoTrono", back_populates="varal", cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("trono_id", "codigo", name="uq_varal_trono_codigo"),)


class PuestoTrono(Base):
    __tablename__ = "puestos_trono"

    id = Column(Integer, primary_key=True)
    trono_id = Column(Integer, ForeignKey("tronos.id"), nullable=False)
    varal_id = Column(Integer, ForeignKey("varales.id"), nullable=True)
    codigo = Column(String, nullable=False)
    numero = Column(Integer, nullable=False)
    zona = Column(String, nullable=False, default="centro")
    lado = Column(String, nullable=False, default="centro")
    altura_objetivo = Column(Float, nullable=False)
    es_exterior = Column(Boolean, default=False)
    es_submarino = Column(Boolean, default=False)

    trono = relationship("Trono", back_populates="puestos")
    varal = relationship("Varal", back_populates="puestos")
    resultados = relationship("ResultadoTallaje", back_populates="puesto")

    __table_args__ = (UniqueConstraint("trono_id", "codigo", name="uq_puesto_trono_codigo"),)


class ConfiguracionTallajeTrono(Base):
    __tablename__ = "configuraciones_tallaje_trono"

    id = Column(Integer, primary_key=True)
    trono_id = Column(Integer, ForeignKey("tronos.id"), nullable=False, unique=True)

    metodo_tallaje = Column(String, default="BARCO_PROGRESIVO")
    peso_altura_hombro = Column(Float, default=0.55)
    peso_antiguedad_trono = Column(Float, default=0.12)
    peso_antiguedad_hermandad = Column(Float, default=0.08)
    peso_experiencia = Column(Float, default=0.10)
    peso_historico_puesto = Column(Float, default=0.08)
    peso_equilibrio_lateral = Column(Float, default=0.04)
    peso_flexion_varal = Column(Float, default=0.03)
    mantener_puesto_anterior = Column(Boolean, default=True)
    priorizar_exteriores_por_antiguedad = Column(Boolean, default=True)
    tolerancia_cm = Column(Float, default=2.5)
    altura_minima_hombro = Column(Float, default=142.0)
    altura_maxima_hombro = Column(Float, default=164.0)
    edad_minima = Column(Integer, default=18)
    edad_maxima = Column(Integer, default=70)
    permitir_submarino = Column(Boolean, default=False)
    forzar_revision_capataz = Column(Boolean, default=True)

    trono = relationship("Trono", back_populates="configuracion_tallaje")


class ResultadoTallaje(Base):
    __tablename__ = "resultados_tallaje"

    id = Column(Integer, primary_key=True)
    trono_id = Column(Integer, ForeignKey("tronos.id"), nullable=False)
    puesto_id = Column(Integer, ForeignKey("puestos_trono.id"), nullable=False)
    hombre_trono_id = Column(Integer, ForeignKey("hombres_trono.id"), nullable=True)
    puntuacion = Column(Float, default=0.0)
    diferencia_altura = Column(Float, nullable=True)
    calidad = Column(String, default="vacio")
    revision_recomendada = Column(Boolean, default=False)
    motivo_revision = Column(Text, nullable=True)

    trono = relationship("Trono", back_populates="resultados_tallaje")
    puesto = relationship("PuestoTrono", back_populates="resultados")
    hombre_trono = relationship("HombreDeTrono", back_populates="resultados")

    __table_args__ = (UniqueConstraint("trono_id", "puesto_id", name="uq_resultado_trono_puesto"),)
