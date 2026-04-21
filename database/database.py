from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.base import Base
from models.cofradia import Cofradia
from models.hermano import Hermano
from models.trono import Trono
from models.procesion import Procesion
from models.participacion import Participacion
from models.hombre_trono import HombreDeTrono

DATABASE_URL = "sqlite:///./cofradias.db"

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()