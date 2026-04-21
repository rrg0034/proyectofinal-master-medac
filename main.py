from fastapi import FastAPI
from database.database import init_db
from routes import hermanos, hombres_de_trono

app = FastAPI()

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"msg": "API funcionando"}

app.include_router(hermanos.router)
app.include_router(hombres_de_trono.router)