from faker import Faker
import random
from database.database import SessionLocal
from models.hermano import Hermano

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