from collections import defaultdict
from statistics import mean, pstdev

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from models.hermano import Hermano
from models.hombre_trono import HombreDeTrono
from models.tallaje import ConfiguracionTallajeTrono, PuestoTrono, ResultadoTallaje, Varal
from models.trono import Trono


METODOS_TALLAJE = {
    "BARCO_PROGRESIVO",
    "FLEXION_CIMBRA",
    "CUNA_CABEZA_COLA",
    "CUNA_COLA_CABEZA",
    "PLANO",
    "PERSONALIZADO",
}


def obtener_o_crear_configuracion(db: Session, trono: Trono) -> ConfiguracionTallajeTrono:
    config = trono.configuracion_tallaje
    if config:
        return config

    config = ConfiguracionTallajeTrono(
        trono_id=trono.id,
        permitir_submarino=bool(trono.permitir_submarino),
    )
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


def guardar_configuracion(db: Session, trono_id: int, datos: dict) -> ConfiguracionTallajeTrono:
    trono = _get_trono(db, trono_id)
    config = obtener_o_crear_configuracion(db, trono)

    if "metodo_tallaje" in datos and datos["metodo_tallaje"] not in METODOS_TALLAJE:
        raise HTTPException(status_code=422, detail="Metodo de tallaje no soportado")

    for campo, valor in datos.items():
        if hasattr(config, campo) and valor is not None:
            setattr(config, campo, valor)

    db.commit()
    db.refresh(config)
    return config


def asegurar_estructura_trono(db: Session, trono_id: int) -> dict:
    trono = _get_trono(db, trono_id)
    if trono.puestos:
        return serializar_estructura(trono)

    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for indice in range(trono.varales):
        codigo = letras[indice]
        lado = "izquierda" if indice % 2 == 0 else "derecha"
        varal = Varal(
            trono_id=trono.id,
            codigo=codigo,
            lado=lado,
            orden_lateral=indice + 1,
        )
        db.add(varal)
        db.flush()

        for numero in range(1, trono.hombres_por_varal + 1):
            zona = _zona_por_numero(numero, trono.hombres_por_varal)
            puesto = PuestoTrono(
                trono_id=trono.id,
                varal_id=varal.id,
                codigo=f"{codigo}{numero}",
                numero=numero,
                zona=zona,
                lado=lado,
                altura_objetivo=_altura_objetivo(trono, None, zona, numero),
                es_exterior=numero in (1, trono.hombres_por_varal),
                es_submarino=False,
            )
            db.add(puesto)

    if trono.permitir_submarino and trono.puestos_submarino:
        for numero in range(1, trono.puestos_submarino + 1):
            db.add(
                PuestoTrono(
                    trono_id=trono.id,
                    codigo=f"S{numero}",
                    numero=numero,
                    zona="submarino",
                    lado="centro",
                    altura_objetivo=max(125.0, (trono.altura_referencia_hombro or 145.0) - 4),
                    es_exterior=False,
                    es_submarino=True,
                )
            )

    db.commit()
    db.refresh(trono)
    return serializar_estructura(trono)


def generar_tallaje(db: Session, trono_id: int) -> dict:
    trono = _get_trono(db, trono_id)
    config = obtener_o_crear_configuracion(db, trono)
    asegurar_estructura_trono(db, trono.id)
    db.refresh(trono)

    candidatos = _candidatos_validos(db, trono, config)
    puestos = sorted(trono.puestos, key=lambda p: (p.es_submarino, p.varal.codigo if p.varal else "Z", p.numero))
    for puesto in puestos:
        puesto.altura_objetivo = _altura_objetivo(trono, config, puesto.zona, puesto.numero)
    asignados = set()
    resultados = []
    alturas_por_lado = defaultdict(list)
    ultima_altura_por_varal = {}

    db.query(ResultadoTallaje).filter(ResultadoTallaje.trono_id == trono.id).delete()

    for puesto in puestos:
        mejor, mejor_score, rompe_progresion = _elegir_candidato(
            candidatos,
            asignados,
            puesto,
            config,
            alturas_por_lado,
            ultima_altura_por_varal,
        )

        if mejor:
            asignados.add(mejor.id)
            alturas_por_lado[puesto.lado].append(mejor.altura_hombro)
            if puesto.varal:
                ultima_altura_por_varal[puesto.varal.codigo] = mejor.altura_hombro
            diferencia = abs((mejor.altura_hombro or 0) - puesto.altura_objetivo)
            revision, motivo = _revision_puesto(mejor, puesto, config, diferencia)
            if rompe_progresion:
                revision = True
                motivo = _unir_motivo(motivo, "Rompe la progresion de altura del varal")
            resultado = ResultadoTallaje(
                trono_id=trono.id,
                puesto_id=puesto.id,
                hombre_trono_id=mejor.id,
                puntuacion=round(mejor_score, 4),
                diferencia_altura=round(diferencia, 2),
                calidad=_calidad(diferencia, config.tolerancia_cm),
                revision_recomendada=revision,
                motivo_revision=motivo,
            )
        else:
            resultado = ResultadoTallaje(
                trono_id=trono.id,
                puesto_id=puesto.id,
                calidad="vacio",
                revision_recomendada=True,
                motivo_revision="Sin candidato disponible",
            )
        db.add(resultado)
        resultados.append(resultado)

    db.commit()
    return obtener_tallaje(db, trono.id)


def obtener_tallaje(db: Session, trono_id: int) -> dict:
    trono = _get_trono(db, trono_id)
    resultados = (
        db.query(ResultadoTallaje)
        .options(
            joinedload(ResultadoTallaje.puesto).joinedload(PuestoTrono.varal),
            joinedload(ResultadoTallaje.hombre_trono).joinedload(HombreDeTrono.hermano),
        )
        .filter(ResultadoTallaje.trono_id == trono.id)
        .all()
    )

    return {
        "trono": _serializar_trono(trono),
        "resultados": [_serializar_resultado(r) for r in resultados],
        "metricas": calcular_metricas(resultados),
    }


def reasignar_puesto(db: Session, trono_id: int, puesto_codigo: str, hombre_trono_id: int | None) -> dict:
    trono = _get_trono(db, trono_id)
    puesto = db.query(PuestoTrono).filter_by(trono_id=trono.id, codigo=puesto_codigo).first()
    if not puesto:
        raise HTTPException(status_code=404, detail="Puesto no encontrado")

    resultado = db.query(ResultadoTallaje).filter_by(trono_id=trono.id, puesto_id=puesto.id).first()
    if not resultado:
        resultado = ResultadoTallaje(trono_id=trono.id, puesto_id=puesto.id)
        db.add(resultado)

    if hombre_trono_id is None:
        resultado.hombre_trono_id = None
        resultado.calidad = "vacio"
        resultado.revision_recomendada = True
        resultado.motivo_revision = "Puesto vacio por revision manual"
    else:
        hombre = db.query(HombreDeTrono).filter_by(id=hombre_trono_id, trono_id=trono.id).first()
        if not hombre:
            raise HTTPException(status_code=404, detail="Hombre de trono no encontrado para este trono")
        duplicado = (
            db.query(ResultadoTallaje)
            .filter(
                ResultadoTallaje.trono_id == trono.id,
                ResultadoTallaje.hombre_trono_id == hombre.id,
                ResultadoTallaje.puesto_id != puesto.id,
            )
            .first()
        )
        if duplicado:
            duplicado.hombre_trono_id = None
            duplicado.calidad = "vacio"
            duplicado.revision_recomendada = True
            duplicado.motivo_revision = f"Reasignado manualmente a {puesto.codigo}"

        diferencia = abs(hombre.altura_hombro - puesto.altura_objetivo)
        resultado.hombre_trono_id = hombre.id
        resultado.puntuacion = _puntuar(hombre, puesto, obtener_o_crear_configuracion(db, trono), defaultdict(list))
        resultado.diferencia_altura = round(diferencia, 2)
        resultado.calidad = _calidad(diferencia, trono.configuracion_tallaje.tolerancia_cm)
        resultado.revision_recomendada, resultado.motivo_revision = _revision_puesto(
            hombre, puesto, trono.configuracion_tallaje, diferencia
        )

    db.commit()
    return obtener_tallaje(db, trono.id)


def serializar_estructura(trono: Trono) -> dict:
    return {
        "trono": _serializar_trono(trono),
        "varales": [
            {
                "id": varal.id,
                "codigo": varal.codigo,
                "lado": varal.lado,
                "puestos": [
                    {
                        "id": puesto.id,
                        "codigo": puesto.codigo,
                        "zona": puesto.zona,
                        "altura_objetivo": puesto.altura_objetivo,
                        "es_exterior": puesto.es_exterior,
                    }
                    for puesto in sorted(varal.puestos, key=lambda p: p.numero)
                ],
            }
            for varal in sorted(trono.varales_detalle, key=lambda v: v.orden_lateral)
        ],
        "submarino": [
            {
                "id": puesto.id,
                "codigo": puesto.codigo,
                "zona": puesto.zona,
                "altura_objetivo": puesto.altura_objetivo,
            }
            for puesto in sorted([p for p in trono.puestos if p.es_submarino], key=lambda p: p.numero)
        ],
    }


def calcular_metricas(resultados: list[ResultadoTallaje]) -> dict:
    asignados = [r for r in resultados if r.hombre_trono_id]
    diferencias = [r.diferencia_altura for r in asignados if r.diferencia_altura is not None]
    por_varal = defaultdict(list)
    por_lado = defaultdict(list)

    for resultado in asignados:
        puesto = resultado.puesto
        por_varal[puesto.varal.codigo if puesto.varal else "submarino"].append(resultado.hombre_trono.altura_hombro)
        por_lado[puesto.lado].append(resultado.hombre_trono.altura_hombro)

    medias_lado = [mean(v) for v in por_lado.values() if v]
    equilibrio_lateral = round(max(medias_lado) - min(medias_lado), 2) if len(medias_lado) > 1 else 0.0
    conflictivos = [r.puesto.codigo for r in resultados if r.revision_recomendada]
    progresion = _conflictos_progresion(resultados)

    return {
        "ajuste_medio_altura": round(mean(diferencias), 2) if diferencias else None,
        "desviacion_por_varal": {
            codigo: round(pstdev(alturas), 2) if len(alturas) > 1 else 0.0
            for codigo, alturas in por_varal.items()
        },
        "equilibrio_lateral": equilibrio_lateral,
        "puestos_conflictivos": conflictivos,
        "conflictos_progresion_varal": progresion,
        "porcentaje_revision_recomendada": round((len(conflictivos) / len(resultados)) * 100, 2) if resultados else 0.0,
        "puestos_vacios": len([r for r in resultados if not r.hombre_trono_id]),
        "asignados": len(asignados),
    }


def _get_trono(db: Session, trono_id: int) -> Trono:
    trono = (
        db.query(Trono)
        .options(
            joinedload(Trono.varales_detalle).joinedload(Varal.puestos),
            joinedload(Trono.puestos).joinedload(PuestoTrono.varal),
            joinedload(Trono.configuracion_tallaje),
        )
        .filter(Trono.id == trono_id)
        .first()
    )
    if not trono:
        raise HTTPException(status_code=404, detail="Trono no encontrado")
    return trono


def _candidatos_validos(db: Session, trono: Trono, config: ConfiguracionTallajeTrono) -> list[HombreDeTrono]:
    return (
        db.query(HombreDeTrono)
        .options(joinedload(HombreDeTrono.hermano))
        .filter(
            HombreDeTrono.trono_id == trono.id,
            HombreDeTrono.apto.is_(True),
            HombreDeTrono.disponible.is_(True),
            HombreDeTrono.altura_hombro >= config.altura_minima_hombro,
            HombreDeTrono.altura_hombro <= config.altura_maxima_hombro,
        )
        .join(HombreDeTrono.hermano)
        .filter(
            HombreDeTrono.hermano.has(activo=True),
            HombreDeTrono.hermano.has(Hermano.edad >= config.edad_minima),
            HombreDeTrono.hermano.has(Hermano.edad <= config.edad_maxima),
        )
        .all()
    )


def _zona_por_numero(numero: int, total: int) -> str:
    if numero <= max(1, round(total * 0.18)):
        return "cabeza"
    if numero > total - max(1, round(total * 0.18)):
        return "cola"
    return "centro"


def _altura_objetivo(trono: Trono, config: ConfiguracionTallajeTrono | None, zona: str, numero: int) -> float:
    base = trono.altura_referencia_hombro or 150.0
    metodo = (config.metodo_tallaje if config else "BARCO_PROGRESIVO") if config else "BARCO_PROGRESIVO"
    if zona == "submarino":
        return round(max(142.0, min(156.0, base - 3.0)), 1)
    if metodo == "BARCO_PROGRESIVO":
        total = max(trono.hombres_por_varal or numero, numero)
        paso = 0.65 if total >= 12 else 0.9
        cabeza = base + min(4.5, total * 0.35)
        objetivo = cabeza - ((numero - 1) * paso)
        return round(max(142.0, min(162.0, objetivo)), 1)
    if metodo == "PLANO":
        return round(base, 1)
    if metodo == "CUNA_CABEZA_COLA":
        return round(base + (4 if zona == "cabeza" else -3 if zona == "cola" else 0), 1)
    if metodo == "CUNA_COLA_CABEZA":
        return round(base + (-3 if zona == "cabeza" else 4 if zona == "cola" else 0), 1)
    if metodo == "PERSONALIZADO":
        return round(base, 1)
    return round(base + (3 if zona in {"cabeza", "cola"} else 0) - (1.5 if numero % 2 == 0 else 0), 1)


def _elegir_candidato(candidatos, asignados, puesto, config, alturas_por_lado, ultima_altura_por_varal):
    limite_anterior = None
    if puesto.varal and puesto.numero > 1:
        limite_anterior = ultima_altura_por_varal.get(puesto.varal.codigo)

    mejor = None
    mejor_score = -1.0
    for candidato in candidatos:
        if candidato.id in asignados:
            continue
        if limite_anterior is not None and candidato.altura_hombro > limite_anterior + 0.2:
            continue
        score = _puntuar(candidato, puesto, config, alturas_por_lado)
        if score > mejor_score:
            mejor = candidato
            mejor_score = score

    if mejor:
        return mejor, mejor_score, False

    for candidato in candidatos:
        if candidato.id in asignados:
            continue
        score = _puntuar(candidato, puesto, config, alturas_por_lado) * 0.75
        if score > mejor_score:
            mejor = candidato
            mejor_score = score

    return mejor, mejor_score, bool(mejor and limite_anterior is not None and mejor.altura_hombro > limite_anterior + 0.2)


def _puntuar(hombre: HombreDeTrono, puesto: PuestoTrono, config: ConfiguracionTallajeTrono, alturas_por_lado) -> float:
    diferencia = abs(hombre.altura_hombro - puesto.altura_objetivo)
    ajuste_altura = max(0.0, 1 - (diferencia / max(config.tolerancia_cm * 3, 1)))
    antig_trono = min((hombre.antiguedad_trono or 0) / 25, 1)
    antig_hermandad = min((hombre.hermano.antiguedad or 0) / 40, 1)
    experiencia = min((hombre.experiencia or 0) / 25, 1)
    historico = 1.0 if config.mantener_puesto_anterior and hombre.puesto_anterior_codigo == puesto.codigo else 0.0
    exterior = 1.0 if puesto.es_exterior and config.priorizar_exteriores_por_antiguedad else 0.0
    zona = 1.0 if hombre.posicion == puesto.zona else 0.6 if hombre.posicion == "centro" else 0.3

    equilibrio = 1.0
    if alturas_por_lado.get(puesto.lado):
        media_lado = mean(alturas_por_lado[puesto.lado])
        equilibrio = max(0.0, 1 - abs(media_lado - hombre.altura_hombro) / 12)

    return round(
        ajuste_altura * config.peso_altura_hombro
        + antig_trono * config.peso_antiguedad_trono
        + antig_hermandad * config.peso_antiguedad_hermandad
        + experiencia * config.peso_experiencia
        + historico * config.peso_historico_puesto
        + equilibrio * config.peso_equilibrio_lateral
        + zona * config.peso_flexion_varal
        + exterior * 0.03,
        4,
    )


def _revision_puesto(hombre: HombreDeTrono, puesto: PuestoTrono, config: ConfiguracionTallajeTrono, diferencia: float) -> tuple[bool, str | None]:
    motivos = []
    if diferencia > config.tolerancia_cm:
        motivos.append(f"Diferencia de altura {round(diferencia, 1)} cm")
    if puesto.es_submarino and not config.permitir_submarino:
        motivos.append("Submarino no permitido por configuracion")
    if puesto.zona in {"cabeza", "cola"} and hombre.experiencia < 2:
        motivos.append("Poca experiencia para cabeza/cola")
    if config.forzar_revision_capataz and motivos:
        return True, "; ".join(motivos)
    return bool(motivos), "; ".join(motivos) if motivos else None


def _conflictos_progresion(resultados: list[ResultadoTallaje]) -> list[str]:
    conflictos = []
    por_varal = defaultdict(list)
    for resultado in resultados:
        if resultado.puesto.varal and resultado.hombre_trono:
            por_varal[resultado.puesto.varal.codigo].append(resultado)

    for codigo, items in por_varal.items():
        ordenados = sorted(items, key=lambda r: r.puesto.numero)
        for anterior, actual in zip(ordenados, ordenados[1:]):
            if actual.hombre_trono.altura_hombro > anterior.hombre_trono.altura_hombro + 0.2:
                conflictos.append(f"{codigo}{actual.puesto.numero}")
    return conflictos


def _unir_motivo(actual: str | None, nuevo: str) -> str:
    return f"{actual}; {nuevo}" if actual else nuevo


def _calidad(diferencia: float, tolerancia: float) -> str:
    if diferencia <= tolerancia:
        return "buena"
    if diferencia <= tolerancia * 2:
        return "revisar"
    return "conflictiva"


def _serializar_trono(trono: Trono) -> dict:
    return {
        "id": trono.id,
        "nombre": trono.nombre,
        "tipo": trono.tipo,
        "cofradia_id": trono.cofradia_id,
        "varales": trono.varales,
        "hombres_por_varal": trono.hombres_por_varal,
        "puestos_submarino": trono.puestos_submarino,
        "capacidad": trono.capacidad,
        "peso": trono.peso,
        "permitir_submarino": trono.permitir_submarino,
    }


def _serializar_resultado(resultado: ResultadoTallaje) -> dict:
    hombre = resultado.hombre_trono
    hermano = hombre.hermano if hombre else None
    return {
        "puesto": {
            "id": resultado.puesto.id,
            "codigo": resultado.puesto.codigo,
            "zona": resultado.puesto.zona,
            "lado": resultado.puesto.lado,
            "altura_objetivo": resultado.puesto.altura_objetivo,
            "es_submarino": resultado.puesto.es_submarino,
            "es_exterior": resultado.puesto.es_exterior,
        },
        "hombre_trono": None
        if not hombre
        else {
            "id": hombre.id,
            "hermano_id": hermano.id,
            "nombre": f"{hermano.nombre} {hermano.apellidos}",
            "altura_hombro": hombre.altura_hombro,
            "antiguedad_trono": hombre.antiguedad_trono,
            "antiguedad_hermandad": hermano.antiguedad,
            "experiencia": hombre.experiencia,
        },
        "puntuacion": resultado.puntuacion,
        "diferencia_altura": resultado.diferencia_altura,
        "calidad": resultado.calidad,
        "revision_recomendada": resultado.revision_recomendada,
        "motivo_revision": resultado.motivo_revision,
    }
