from models.trono import Trono
from models.hombre_trono import HombreDeTrono

import random
from models.hermano import Hermano

def generar_hombres_de_trono(db, trono_id, cantidad):
    hermanos = db.query(Hermano).filter(Hermano.activo == True).all()

    seleccionados = random.sample(hermanos, cantidad)

    hombres = []

    for h in seleccionados:
        nuevo = HombreDeTrono(
            hermano_id=h.id,
            trono_id=trono_id,
            altura_hombro=round(random.uniform(120, 150), 1),
            apto=True
        )
        db.add(nuevo)
        hombres.append(nuevo)

    db.commit()
    return hombres

def tallar_trono_realista(db, trono_id):

    trono = db.query(Trono).filter(Trono.id == trono_id).first()

    varales = trono.varales
    capacidad = trono.capacidad

    todos = db.query(HombreDeTrono).filter(HombreDeTrono.apto == True).all()

    todos = sorted(
        todos,
        key=lambda x: (
            x.hermano.activo == False,
            -x.hermano.antiguedad,
            -x.altura_hombro
        )
    )

    cabeza = [h for h in todos if 160 <= h.altura_hombro <= 170][:varales*2]
    centro = [h for h in todos if 150 <= h.altura_hombro < 160][:varales*2]

    seleccionados = cabeza + centro
    seleccionados += todos[len(seleccionados):capacidad]

    espera = [h for h in todos if h not in seleccionados]

    return {
        "seleccionados": seleccionados,
        "espera": espera
    }

def calcular_puntuacion(h):
    return (
        h.altura * 0.4 +
        h.antiguedad * 0.2 +
        h.experiencia * 0.2
    )

# def tallaje_trono_realista(trono_id):
#     """
#     Tallaje realista de trono tipo barco
#     """
#     trono = Trono.objects.get(id=trono_id)
#     varales = trono.varales
#     capacidad = trono.capacidad

#     # 1) Filtrar hombres de trono aptos
#     todos = HombreDeTrono.objects.filter(apto=True)

#     # 2) Orden por prioridad: hermanos activos primero, antiguedad, altura
#     todos = sorted(
#         todos,
#         key=lambda x: (
#             x.hermano.activo == False,
#             -x.hermano.antiguedad,
#             -x.altura_hombro
#         )
#     )

#     # 3) Separar por tipo de posición
#     cabeza = [h for h in todos if 160 <= h.altura_hombro <= 164][:varales*2]  # 2 cabezas por varal aprox
#     centro = [h for h in todos if 151 <= h.altura_hombro <= 154][:varales*2]
#     submarino = [h for h in todos if h not in cabeza + centro]

#     seleccionados = cabeza + centro + submarino[:capacidad - len(cabeza) - len(centro)]
#     espera = [h for h in todos if h not in seleccionados]

#     # 4) Distribución por varales
#     distribucion = {f"Varal {i+1}": [] for i in range(varales)}
#     base = len(seleccionados) // varales
#     extra = len(seleccionados) % varales

#     idx = 0
#     for i in range(varales):
#         count = base + (1 if extra > 0 else 0)
#         extra -= (1 if extra > 0 else 0)
#         for _ in range(count):
#             if idx < len(seleccionados):
#                 distribucion[f"Varal {i+1}"].append(seleccionados[idx])
#                 idx += 1

#     # 5) Orden interno de varal (de delante a atrás, cabeza->centro->submarino)
#     for varal, lista in distribucion.items():
#         lista.sort(key=lambda x: (
#             {'cabeza': 0, 'centro': 1, 'submarino': 2}[x.posicion],
#             -x.altura_hombro
#         ))

#     # 6) Preparar resultado legible
#     resultado = {
#         "trono": str(trono),
#         "seleccionados": [(h.hermano.nombre, h.altura_hombro, h.posicion) for h in seleccionados],
#         "distribucion": {
#             k: [(h.hermano.nombre, h.altura_hombro, h.posicion) for h in v]
#             for k, v in distribucion.items()
#         },
#         "espera": [(h.hermano.nombre, h.altura_hombro, h.posicion) for h in espera]
#     }

#     return resultado