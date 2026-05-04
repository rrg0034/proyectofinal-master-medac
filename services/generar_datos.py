import argparse
import random
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from faker import Faker

from database.database import SessionLocal, engine, init_db
from models.base import Base
from models.cofradia import Cofradia
from models.hermano import Hermano
from models.hombre_trono import HombreDeTrono
from models.tallaje import ConfiguracionTallajeTrono
from models.trono import Trono
from services.tallaje import asegurar_estructura_trono, generar_tallaje

fake = Faker("es_ES")


def crear_hermanos(num=500, cofradia_id=1):
    db = SessionLocal()
    try:
        hermanos = [_crear_hermano(cofradia_id) for _ in range(num)]
        db.add_all(hermanos)
        db.commit()
        return {"mensaje": f"{num} hermanos creados", "cofradia_id": cofradia_id}
    finally:
        db.close()


def generar_hombres_de_trono(db, trono_id: int, cantidad: int | None = None):
    trono = db.query(Trono).filter(Trono.id == trono_id).first()
    if not trono:
        return {"error": "Trono no encontrado"}

    capacidad = trono.capacidad
    cantidad = cantidad or int(capacidad * 1.22)
    hermanos = db.query(Hermano).filter_by(cofradia_id=trono.cofradia_id, activo=True).all()
    if len(hermanos) < cantidad:
        nuevos = [_crear_hermano(trono.cofradia_id) for _ in range(cantidad - len(hermanos))]
        db.add_all(nuevos)
        db.commit()
        hermanos = db.query(Hermano).filter_by(cofradia_id=trono.cofradia_id, activo=True).all()

    random.shuffle(hermanos)
    hombres = []
    codigos_puesto = [p.codigo for p in trono.puestos] or []
    for hermano in hermanos[:cantidad]:
        altura_hombro = _altura_hombro_realista()
        antiguedad_trono = min(hermano.antiguedad, random.randint(0, max(1, hermano.antiguedad)))
        hombre = HombreDeTrono(
            hermano_id=hermano.id,
            trono_id=trono.id,
            altura_total=round(altura_hombro + random.uniform(35, 45), 1),
            altura_hombro=altura_hombro,
            apto=random.random() > 0.03,
            disponible=random.random() > 0.05,
            posicion=random.choices(
                ["cabeza", "centro", "cola", "submarino"],
                weights=[0.18, 0.54, 0.18, 0.10],
            )[0],
            antiguedad_trono=antiguedad_trono,
            experiencia=min(25, antiguedad_trono + random.randint(0, 4)),
            puesto_anterior_codigo=random.choice(codigos_puesto) if codigos_puesto and random.random() < 0.45 else None,
            observaciones=random.choice(["", "", "", "Bueno en cambios", "Revisar hombro derecho"]) or None,
        )
        hombres.append(hombre)

    db.add_all(hombres)
    db.commit()
    return {"mensaje": f"{len(hombres)} hombres de trono generados", "capacidad_trono": capacidad}


def cargar_demo(reset: bool = False):
    if reset:
        Base.metadata.drop_all(bind=engine)
    init_db()
    db = SessionLocal()
    try:
        if db.query(Cofradia).count() > 0 and not reset:
            return {"mensaje": "La base ya tiene datos. Usa --reset para regenerarla."}

        cofradias = [
            Cofradia(nombre="Archicofradia de la Esperanza", ciudad="Malaga", dia_salida="Jueves Santo"),
            Cofradia(nombre="Cofradia de la Pollinica", ciudad="Malaga", dia_salida="Domingo de Ramos"),
        ]
        db.add_all(cofradias)
        db.commit()

        tronos = [
            Trono(
                nombre="Nuestro Padre Jesus a su Entrada en Jerusalen",
                tipo="cristo",
                cofradia_id=cofradias[1].id,
                varales=4,
                hombres_por_varal=5,
                peso=950,
                altura_referencia_hombro=148.0,
            ),
            Trono(
                nombre="Maria Santisima del Amparo",
                tipo="virgen",
                cofradia_id=cofradias[1].id,
                varales=6,
                hombres_por_varal=8,
                peso=1850,
                altura_referencia_hombro=149.0,
            ),
            Trono(
                nombre="Santísimo Cristo de la Buena Muerte",
                tipo="cristo",
                cofradia_id=cofradias[0].id,
                varales=8,
                hombres_por_varal=18,
                puestos_submarino=24,
                peso=4200,
                altura_referencia_hombro=150.0,
                permitir_submarino=True,
            ),
        ]
        db.add_all(tronos)
        db.commit()

        for cofradia in cofradias:
            db.add_all([_crear_hermano(cofradia.id) for _ in range(260)])
        db.commit()

        for trono in tronos:
            asegurar_estructura_trono(db, trono.id)
            config = ConfiguracionTallajeTrono(
                trono_id=trono.id,
                metodo_tallaje="BARCO_PROGRESIVO",
                tolerancia_cm=2.6,
                altura_minima_hombro=142.0,
                altura_maxima_hombro=164.0,
                permitir_submarino=trono.permitir_submarino,
                priorizar_exteriores_por_antiguedad=True,
            )
            db.add(config)
            db.commit()
            generar_hombres_de_trono(db, trono.id, int(trono.capacidad * 1.25))
            generar_tallaje(db, trono.id)

        return {
            "mensaje": "Datos demo cargados",
            "cofradias": len(cofradias),
            "tronos": len(tronos),
            "hombres_trono": db.query(HombreDeTrono).count(),
        }
    finally:
        db.close()


def _crear_hermano(cofradia_id: int) -> Hermano:
    edad = random.randint(18, 68)
    return Hermano(
        nombre=fake.first_name_male(),
        apellidos=fake.last_name(),
        edad=edad,
        antiguedad=random.randint(0, max(1, edad - 16)),
        activo=random.random() > 0.02,
        cofradia_id=cofradia_id,
    )


def _altura_hombro_realista() -> float:
    return round(max(142.0, min(164.0, random.gauss(150.0, 4.8))), 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Carga datos demo para el tallaje malagueno.")
    parser.add_argument("--reset", action="store_true", help="Borra las tablas y regenera todos los datos.")
    args = parser.parse_args()
    print(cargar_demo(reset=args.reset))
