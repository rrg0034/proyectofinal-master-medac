# Tallaje de hombres de trono para Semana Santa de Malaga

Aplicacion FastAPI orientada al tallaje automatico de hombres de trono en la Semana Santa de Malaga. Gestiona cofradias, hermanos, tronos, varales, puestos, configuracion de tallaje, resultados revisables y un mapa HTML del trono con los nombres asignados.

El dominio esta pensado para tronos malaguenos: varales con puestos `A1`, `A2`, `B1`, soporte de submarino, prioridad de altura de hombro, antiguedad, experiencia, puesto historico y revision posterior por capataz.

## Estructura

- `main.py`: aplicacion FastAPI y registro de rutas.
- `database/database.py`: conexion SQLite y sesiones SQLAlchemy.
- `models/`: modelos ORM.
- `routes/`: endpoints REST.
- `services/tallaje.py`: motor de tallaje automatico y mapa.
- `services/generar_datos.py`: carga de datos demo.
- `services/verificacion_basica.py`: comprobacion automatizada de API, tallaje y mapa.
- `cofradias.db`: base SQLite local.

## Instalacion

```powershell
cd "C:\Users\ramon\Desktop\TFG - Master\proyectofinal-master"
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si no quieres usar el `venv` incluido:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Regenerar base de datos y demo

Este comando borra las tablas actuales y crea datos de prueba coherentes:

```powershell
.\venv\Scripts\python.exe services\generar_datos.py --reset
```

Incluye:

- 2 cofradias malaguenas.
- 3 tronos: pequeno, mediano y grande.
- Varales y puestos realistas.
- Hombres de trono con altura de hombro, antiguedad y experiencia.
- Un trono grande con submarino.
- Tallaje automatico ya generado.

## Arrancar FastAPI

```powershell
.\venv\Scripts\python.exe -m uvicorn main:app --reload
```

API local:

- `http://127.0.0.1:8000`
- Documentacion Swagger: `http://127.0.0.1:8000/docs`

## Endpoints principales

```text
GET    /cofradias
POST   /cofradias
GET    /hermanos
POST   /hermanos
GET    /hombres-trono
POST   /hombres-trono
GET    /tronos
POST   /tronos
GET    /tronos/{id}
GET    /tronos/{id}/estructura
POST   /tronos/{id}/configuracion-tallaje
POST   /tronos/{id}/generar-tallaje
GET    /tronos/{id}/tallaje
PATCH  /tronos/{id}/tallaje/reasignar
GET    /tronos/{id}/mapa
```

## Ejemplos

Crear trono:

```json
POST /tronos
{
  "nombre": "Maria Santisima del Mayor Dolor",
  "tipo": "virgen",
  "varales": 6,
  "hombres_por_varal": 10,
  "peso": 2100,
  "cofradia_id": 1,
  "puestos_submarino": 8,
  "altura_referencia_hombro": 150.0,
  "permitir_submarino": true
}
```

Configurar tallaje:

```json
POST /tronos/3/configuracion-tallaje
{
  "metodo_tallaje": "BARCO_PROGRESIVO",
  "tolerancia_cm": 2.5,
  "altura_minima_hombro": 142.0,
  "altura_maxima_hombro": 164.0,
  "mantener_puesto_anterior": true,
  "priorizar_exteriores_por_antiguedad": true,
  "permitir_submarino": true
}
```

Reasignar manualmente un puesto:

```json
PATCH /tronos/3/tallaje/reasignar
{
  "puesto_codigo": "A1",
  "hombre_trono_id": 12
}
```

Ver mapa del trono:

```text
http://127.0.0.1:8000/tronos/3/mapa
```

## Verificacion

```powershell
.\venv\Scripts\python.exe services\verificacion_basica.py
```

Debe devolver:

```text
Verificacion OK: API, tallaje y mapa funcionan.
```

## Criterio del motor de tallaje

El motor calcula una puntuacion por candidato y puesto usando:

- Ajuste a altura objetivo de hombro.
- Progresion por varal en modo `BARCO_PROGRESIVO`: los puestos avanzan desde cabeza a cola con objetivos descendentes.
- Antiguedad en el trono.
- Antiguedad en la hermandad.
- Experiencia.
- Continuidad con puesto anterior.
- Equilibrio lateral.
- Adecuacion a zona: cabeza, centro, cola o submarino.

Devuelve metricas de calidad:

- Ajuste medio de altura.
- Desviacion por varal.
- Equilibrio lateral.
- Puestos conflictivos.
- Conflictos de progresion por varal.
- Porcentaje de revision recomendada.
- Puestos vacios y asignados.
