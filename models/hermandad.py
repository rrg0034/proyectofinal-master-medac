from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from models.base import Base

class Hermandad(Base):
    __tablename__ = "hermandades"

    id = Column(Integer, primary_key=True)
    nombre = Column(String)
    sede = Column(String)