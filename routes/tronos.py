from html import escape

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.database import get_db
from models.trono import Trono
from services.tallaje import (
    asegurar_estructura_trono,
    generar_tallaje,
    guardar_configuracion,
    obtener_tallaje,
    reasignar_puesto,
)

router = APIRouter(prefix="/tronos", tags=["Tronos"])


class TronoCreate(BaseModel):
    nombre: str
    tipo: str = "cristo"
    varales: int
    hombres_por_varal: int
    peso: int = 0
    cofradia_id: int
    puestos_submarino: int = 0
    altura_referencia_hombro: float = 150.0
    permitir_submarino: bool = False


class ConfiguracionTallajeIn(BaseModel):
    metodo_tallaje: str | None = None
    peso_altura_hombro: float | None = None
    peso_antiguedad_trono: float | None = None
    peso_antiguedad_hermandad: float | None = None
    peso_experiencia: float | None = None
    peso_historico_puesto: float | None = None
    peso_equilibrio_lateral: float | None = None
    peso_flexion_varal: float | None = None
    mantener_puesto_anterior: bool | None = None
    priorizar_exteriores_por_antiguedad: bool | None = None
    tolerancia_cm: float | None = None
    altura_minima_hombro: float | None = None
    altura_maxima_hombro: float | None = None
    edad_minima: int | None = None
    edad_maxima: int | None = None
    permitir_submarino: bool | None = None
    forzar_revision_capataz: bool | None = None


class ReasignarIn(BaseModel):
    puesto_codigo: str
    hombre_trono_id: int | None = None


@router.post("/crear-trono")
def crear_trono_legacy(datos: TronoCreate, db: Session = Depends(get_db)):
    return crear_trono(datos, db)


@router.get("")
@router.get("/")
def listar(db: Session = Depends(get_db)):
    return db.query(Trono).all()


@router.post("")
@router.post("/")
def crear_trono(datos: TronoCreate, db: Session = Depends(get_db)):
    trono = Trono(**datos.model_dump())
    db.add(trono)
    db.commit()
    db.refresh(trono)
    asegurar_estructura_trono(db, trono.id)
    return trono


@router.get("/{trono_id}")
def obtener(trono_id: int, db: Session = Depends(get_db)):
    trono = db.query(Trono).filter(Trono.id == trono_id).first()
    if not trono:
        return {"error": "Trono no encontrado"}
    return trono


@router.get("/{trono_id}/estructura")
def estructura(trono_id: int, db: Session = Depends(get_db)):
    return asegurar_estructura_trono(db, trono_id)


@router.post("/{trono_id}/configuracion-tallaje")
def configurar(trono_id: int, datos: ConfiguracionTallajeIn, db: Session = Depends(get_db)):
    return guardar_configuracion(db, trono_id, datos.model_dump(exclude_unset=True))


@router.post("/{trono_id}/generar-tallaje")
def generar(trono_id: int, db: Session = Depends(get_db)):
    return generar_tallaje(db, trono_id)


@router.get("/{trono_id}/tallaje")
def tallaje(trono_id: int, db: Session = Depends(get_db)):
    return obtener_tallaje(db, trono_id)


@router.patch("/{trono_id}/tallaje/reasignar")
def reasignar(trono_id: int, datos: ReasignarIn, db: Session = Depends(get_db)):
    return reasignar_puesto(db, trono_id, datos.puesto_codigo, datos.hombre_trono_id)


@router.get("/{trono_id}/mapa", response_class=HTMLResponse)
def mapa(trono_id: int, db: Session = Depends(get_db)):
    data = obtener_tallaje(db, trono_id)
    if not data["resultados"]:
        data = generar_tallaje(db, trono_id)
    return HTMLResponse(_render_mapa(data))


# def _render_mapa(data: dict) -> str:
#     trono = data["trono"]
#     varales = {}
#     submarino = []
#     for resultado in data["resultados"]:
#         puesto = resultado["puesto"]
#         if puesto["es_submarino"]:
#             submarino.append(resultado)
#         else:
#             varal = puesto["codigo"][0]
#             varales.setdefault(varal, []).append(resultado)

#     puestos_por_varal = max([len(puestos) for puestos in varales.values()] or [1])
#     varales_html = "".join(_render_varal(codigo, puestos) for codigo, puestos in sorted(varales.items()))
#     submarino_html = _render_submarino(submarino)
#     conflictos_progresion = len(data["metricas"].get("conflictos_progresion_varal", []))

#     return f"""
# <!doctype html>
# <html lang="es">
# <head>
#   <meta charset="utf-8">
#   <meta name="viewport" content="width=device-width, initial-scale=1">
#   <title>Mapa de tallaje - {escape(trono['nombre'])}</title>
#   <style>
#     :root {{ --puestos: {puestos_por_varal}; }}
#     * {{ box-sizing: border-box; }}
#     body {{ margin: 0; font-family: Arial, sans-serif; background: #f4efe7; color: #1f2933; }}
#     header {{ padding: 18px 26px; background: #65131a; color: white; }}
#     h1 {{ margin: 0; font-size: 24px; }}
#     main {{ padding: 18px; max-width: 1500px; margin: 0 auto; }}
#     .metricas {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }}
#     .metrica {{ background: #fffdf8; border: 1px solid #d8cbb9; border-radius: 6px; padding: 8px 10px; font-size: 14px; }}
#     .planta {{ position: relative; overflow-x: auto; background: #fdf9f2; border: 2px solid #7d6747; border-radius: 8px; padding: 28px 22px; }}
#     .sentido {{ display: grid; grid-template-columns: 90px 1fr 70px; align-items: center; min-width: calc(110px * var(--puestos) + 120px); margin-bottom: 12px; color: #65131a; font-weight: 700; }}
#     .flecha {{ height: 2px; background: #65131a; position: relative; }}
#     .flecha::after {{ content: ""; position: absolute; right: -1px; top: -5px; border-left: 10px solid #65131a; border-top: 6px solid transparent; border-bottom: 6px solid transparent; }}
#     .cajillo {{ position: absolute; left: 82px; right: 26px; top: 118px; bottom: 76px; border: 4px solid #8a6a3f; background: linear-gradient(90deg, rgba(138,106,63,.12), rgba(255,255,255,.62), rgba(138,106,63,.12)); border-radius: 10px; pointer-events: none; }}
#     .cajillo span {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); color: rgba(101,19,26,.28); font-size: 34px; font-weight: 800; letter-spacing: 2px; }}
#     .varales {{ position: relative; display: grid; gap: 13px; min-width: calc(110px * var(--puestos) + 120px); }}
#     .varal {{ display: grid; grid-template-columns: 58px 1fr; align-items: center; gap: 10px; }}
#     .varal-label {{ background: #65131a; color: white; border-radius: 5px; padding: 8px 0; text-align: center; font-weight: 700; }}
#     .linea-varal {{ position: relative; display: grid; grid-template-columns: repeat(var(--puestos), minmax(96px, 1fr)); gap: 7px; padding: 8px 0; }}
#     .linea-varal::before {{ content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 6px; transform: translateY(-50%); background: #5f5140; border-radius: 999px; }}
#     .puesto {{ position: relative; z-index: 1; min-height: 74px; border-radius: 6px; padding: 7px; border: 1px solid rgba(0,0,0,.2); cursor: help; box-shadow: 0 1px 2px rgba(0,0,0,.12); }}
#     .codigo {{ font-weight: 800; font-size: 15px; }}
#     .nombre {{ font-size: 12px; margin-top: 4px; line-height: 1.15; min-height: 27px; }}
#     .detalle {{ font-size: 11px; margin-top: 4px; opacity: .82; }}
#     .buena {{ background: #d7f0dc; }}
#     .revisar {{ background: #ffefad; }}
#     .conflictiva {{ background: #ffc9c0; }}
#     .vacio {{ background: #e3e6e9; }}
#     .submarino {{ position: relative; min-width: calc(110px * var(--puestos) + 120px); margin-top: 18px; padding-left: 68px; }}
#     .submarino h2 {{ margin: 0 0 8px; color: #65131a; font-size: 15px; }}
#     .submarino-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(96px, 1fr)); gap: 7px; padding: 10px; border: 2px dashed #7d6747; border-radius: 8px; background: rgba(125,103,71,.08); }}
#     @media (max-width: 780px) {{
#       header {{ padding: 14px 16px; }}
#       main {{ padding: 10px; }}
#       .puesto {{ min-height: 68px; }}
#     }}
#   </style>
# </head>
# <body>
#   <header><h1>{escape(trono['nombre'])}</h1><div>Croquis superior de tallaje automatico para trono malagueno</div></header>
#   <main>
#     <div class="metricas">
#       <div class="metrica">Asignados: {data['metricas']['asignados']}</div>
#       <div class="metrica">Vacios: {data['metricas']['puestos_vacios']}</div>
#       <div class="metrica">Revision: {data['metricas']['porcentaje_revision_recomendada']}%</div>
#       <div class="metrica">Equilibrio lateral: {data['metricas']['equilibrio_lateral']} cm</div>
#       <div class="metrica">Progresion: {conflictos_progresion} conflictos</div>
#     </div>
#     <section class="planta">
#       <div class="sentido"><span>Cabeza</span><span class="flecha"></span><span>Cola</span></div>
#       <div class="cajillo"><span>CAJILLO</span></div>
#       <div class="varales">{varales_html}</div>
#       {submarino_html}
#     </section>
#   </main>
# </body>
# </html>
# """
def _render_mapa(data: dict) -> str:
    trono = data["trono"]

    varales = {}

    for resultado in data["resultados"]:
        puesto = resultado["puesto"]
        varal = puesto["codigo"][0]
        varales.setdefault(varal, []).append(resultado)

    max_cols = max([len(v) for v in varales.values()] or [1])

    filas = []
    for codigo, resultados in sorted(varales.items()):
        ordenados = sorted(resultados, key=lambda r: int(r["puesto"]["codigo"][1:]))
        fila = "".join(_render_puesto(r) for r in ordenados)
        filas.append(f"<div class='fila'><div class='label'>{codigo}</div>{fila}</div>")

    return f"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
body {{ font-family: Arial; background:#f4efe7; }}

.grid {{
  display: flex;
  flex-direction: column;
  gap: 6px;
}}

.fila {{
  display: grid;
  grid-template-columns: 60px repeat({max_cols}, 1fr);
  gap: 4px;
}}

.label {{
  background:#65131a;
  color:white;
  display:flex;
  align-items:center;
  justify-content:center;
  font-weight:bold;
}}

.puesto {{
  background:white;
  border:1px solid #ccc;
  min-height:70px;
  display:flex;
  flex-direction:column;
  justify-content:center;
  align-items:center;
  cursor:pointer;
  position: relative;
}}

/* 🔥 SUBMARINO VISUAL */
.puesto.submarino {{
  background: repeating-linear-gradient(
    45deg,
    #dbeafe,
    #dbeafe 6px,
    #bfdbfe 6px,
    #bfdbfe 12px
  );
  border: 2px dashed #1e3a8a;
}}

/* 🔥 ocultar pero mantener hueco */
.puesto.submarino.oculto {{
  visibility: hidden;
}}

.codigo-mini {{
  position:absolute;
  bottom:2px;
  right:4px;
  font-size:10px;
  opacity:0.7;
}}

.altura {{
  font-size:22px;
  font-weight:bold;
}}

.iniciales {{
  font-size:12px;
}}

button {{
  margin-bottom:10px;
}}
</style>

<script>
function toggleSub() {{
  document.querySelectorAll(".submarino").forEach(el => {{
    el.classList.toggle("oculto");
  }});
}}

function verDetalle(texto) {{
  alert(texto);
}}
</script>

</head>

<body>

<h1>{escape(trono['nombre'])}</h1>

<button onclick="toggleSub()">Mostrar / ocultar submarino</button>

<div class="grid">
  {''.join(filas)}
</div>

</body>
</html>
"""

def _render_varal(codigo: str, resultados: list[dict]) -> str:
    ordenados = sorted(resultados, key=lambda r: int(r["puesto"]["codigo"][1:]))
    puestos = "".join(_render_puesto(resultado) for resultado in ordenados)
    return (
        f"<section class='varal'>"
        f"<div class='varal-label'>{escape(codigo)}</div>"
        f"<div class='linea-varal'>{puestos}</div>"
        f"</section>"
    )


def _render_submarino(resultados: list[dict]) -> str:
    if not resultados:
        return ""
    ordenados = sorted(resultados, key=lambda r: int(r["puesto"]["codigo"][1:]))
    puestos = "".join(_render_puesto(resultado) for resultado in ordenados)
    return f"<section class='submarino'><h2>Submarino</h2><div class='submarino-grid'>{puestos}</div></section>"


# def _render_puesto(resultado: dict) -> str:
#     puesto = resultado["puesto"]
#     hombre = resultado["hombre_trono"]
#     calidad = resultado["calidad"]
#     nombre = hombre["nombre"] if hombre else "Sin asignar"
#     altura = hombre["altura_hombro"] if hombre else "-"
#     objetivo = puesto["altura_objetivo"]
#     title = (
#         f"{puesto['codigo']} | {puesto['zona']} | objetivo {objetivo} cm | "
#         f"altura {altura} cm | {resultado.get('motivo_revision') or 'sin incidencias'}"
#     )
#     return (
#         f"<article class='puesto {escape(calidad)}' title='{escape(title)}'>"
#         f"<div class='codigo'>{escape(puesto['codigo'])}</div>"
#         f"<div class='nombre'>{escape(nombre)}</div>"
#         f"<div class='detalle'>{escape(puesto['zona'])} | {escape(str(altura))} cm</div>"
#         f"<div class='detalle'>obj. {escape(str(objetivo))} cm</div>"
#         "</article>"
#     )

def _render_puesto(resultado: dict) -> str:
    puesto = resultado["puesto"]
    hombre = resultado["hombre_trono"]

    altura = hombre["altura_hombro"] if hombre else "-"
    nombre = hombre["nombre"] if hombre else "Vacío"

    iniciales = ""
    if hombre:
        partes = nombre.split()
        iniciales = "".join(p[0] for p in partes[:2]).upper()

    es_sub = puesto.get("es_submarino", False)

    clases = "puesto"
    if es_sub:
        clases += " submarino"

    detalle = (
        f"{puesto['codigo']}\\n"
        f"{nombre}\\n"
        f"Altura: {altura}\\n"
        f"Zona: {puesto['zona']}\\n"
        f"{'SUBMARINO' if es_sub else ''}"
    )

    return f"""
    <div class="{clases}" onclick="verDetalle('{escape(detalle)}')">
        <div class="altura">{escape(str(altura))}</div>
        <div class="iniciales">{escape(iniciales)}</div>
        <div class="codigo-mini">{escape(puesto['codigo'])}</div>
    </div>
    """