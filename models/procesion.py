from sqlalchemy import Column, ForeignKey, Integer

from models.base import Base


class Procesion(Base):
    __tablename__ = "procesiones"

    id = Column(Integer, primary_key=True)
    anio = Column(Integer)
    cofradia_id = Column(Integer, ForeignKey("cofradias.id"))
