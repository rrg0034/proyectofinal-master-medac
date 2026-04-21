from sqlalchemy import Column, Integer, DateTime, ForeignKey
from models.base import Base

class Procesion(Base):
    __tablename__ = "procesiones"

    id = Column(Integer, primary_key=True)
    año = Column(Integer)

    cofradia_id = Column(Integer, ForeignKey("cofradias.id"))