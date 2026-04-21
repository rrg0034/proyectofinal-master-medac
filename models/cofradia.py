from sqlalchemy import Column, Integer, String, DateTime
# from app.models.base import Base
from models.base import Base

class Cofradia(Base):
    __tablename__ = "cofradias"

    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    fecha_fundacion = Column(DateTime)