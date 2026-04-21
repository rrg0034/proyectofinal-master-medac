from sqlalchemy import Column, Integer, String, ForeignKey
from models.base import Base

class Participacion(Base):
    __tablename__ = "participaciones"

    id = Column(Integer, primary_key=True)

    hermano_id = Column(Integer, ForeignKey("hermanos.id"))
    procesion_id = Column(Integer, ForeignKey("procesiones.id"))
    trono_id = Column(Integer, ForeignKey("tronos.id"), nullable=True)

    rol = Column(String)