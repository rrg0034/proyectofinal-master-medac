from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.base import Base
from models.cofradia import Cofradia
from models.hermano import Hermano
from models.trono import Trono
from models.procesion import Procesion
from models.participacion import Participacion
from models.hombre_trono import HombreDeTrono
from models.tallaje import ConfiguracionTallajeTrono, PuestoTrono, ResultadoTallaje, Varal

DATABASE_URL = "sqlite:///./cofradias.db"

engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
