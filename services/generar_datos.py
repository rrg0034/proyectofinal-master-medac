from faker import Faker
import random
from database.database import SessionLocal
from models.hermano import Hermano
from models.hombre_trono import HombreDeTrono
from models.trono import Trono

fake = Faker("es_ES")

def crear_hermanos(num=500, cofradia_id=1):
    db = SessionLocal()

    hermanos = []

    for _ in range(num):
        hermano = Hermano(
            nombre=fake.first_name(),
            apellidos=fake.last_name(),
            edad=random.randint(18, 70),
            antiguedad=random.randint(0, 40),
            
            activo=True,
            cofradia_id=cofradia_id
        )
        hermanos.append(hermano)

    db.add_all(hermanos)
    db.commit()
    db.close()

    print(f"{num} se han creado los hermanos correctamente")

############################## HOMBRES DE TRONO

def generar_altura_realista():
    return max(140, min(185, int(random.gauss(165, 8))))

def generar_hombres_de_trono(db, trono_id: int, cantidad: int = None):

    trono = db.query(Trono).get(trono_id)

    if not trono:
        return {"error": "Trono no encontrado"}

    capacidad = trono.varales * trono.hombres_por_varal

    if not cantidad:
        cantidad = capacidad

    hombres = []

    for _ in range(cantidad):

        altura = generar_altura_realista()
        edad = random.randint(18, 60)
        antiguedad = random.randint(0, edad - 18)
        experiencia = random.randint(0, antiguedad)

        posicion_preferida = random.choice([
            "cabeza",
            "cola",
            "submarino",
            "centro"
        ])

        hdt = HombreDeTrono(
            trono_id=trono_id,
            altura_hombro=altura,
            edad=edad,
            antiguedad=antiguedad,
            experiencia=experiencia,
            posicion=posicion_preferida,
            apto=True,
        )

        hombres.append(hdt)

    db.add_all(hombres)
    db.commit()

    return {
        "mensaje": f"{cantidad} hombres de trono generados",
        "capacidad_trono": capacidad
    }
