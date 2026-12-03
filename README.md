# Urban OS

Motor algorítmico para una Smart City, hecho para la materia Análisis y Diseño de Algoritmos Avanzados. Es una API REST en Python con Falcon que lee datos urbanos desde archivos externos, ejecuta el algoritmo solicitado y devuelve el resultado en JSON junto con su tiempo de ejecución. Todas las estructuras y algoritmos están programados desde cero, sin librerías que los resuelvan.

Se implementan 4 de los 5 módulos del reto. Se dejó fuera el módulo 5 (Voronoi y ABB óptimo). La justificación y el análisis completo están en [docs/reporte.md](docs/reporte.md).

## Módulos

| Módulo | Función | Algoritmos | Complejidad temporal |
|---|---|---|---|
| 1. Tráfico y búsqueda | Autocompletar calles y detectar patrones | Trie, KMP | O(L), O(n + m) |
| 2. Ruteo de emergencias | Rutas óptimas | Dijkstra con min-heap, ruteo en DAG | O((V + E) log V), O(V + E) |
| 3. Infraestructura y evacuación | Fibra óptica y capacidad de evacuación | Kruskal con Union-Find, Edmonds-Karp | O(E log E), O(V E²) |
| 4. Logística operativa | Carga de camiones y recolección | Mochila 0/1, TSP con ramificación y poda | O(N W), O((n-1)!) en el peor caso |

## Requisitos

Python 3.12 o superior (la versión que usa el CI). Las dependencias son `falcon`, `waitress` y `pytest`.

## Instalación y ejecución

```
pip install -r requirements.txt
python -m app.app
```

El servidor queda en http://127.0.0.1:8000 y la interfaz web en la misma dirección. El comando se ejecuta desde la raíz del proyecto.

`data/` no se versiona (solo `sample_data.json`), así que antes del primer arranque hay que crear los datos con una de las opciones de la siguiente sección. Al arrancar se leen los archivos una sola vez. Si a un módulo le faltan datos, sus endpoints responden 503 y los demás siguen funcionando. `GET /api/health` muestra el estado de cada módulo.

## Datos

Todos los datos se leen de archivos externos en `data/`; no hay grafos ni coordenadas en el código.

| Archivo | Contenido | Módulo |
|---|---|---|
| `nodos.csv` | ID, Latitud, Longitud | 2 y 3 |
| `calles.csv` | Origen_ID, Destino_ID, Distancia_Metros, Es_Un_Sentido, Sentido, Capacidad | 2 y 3 |
| `calles_nombres.csv` | nombre, frecuencia | 1 |
| `traffic_logs.txt` | Registro de semáforos con los caracteres V, A, R y B | 1 |
| `suministros.csv` | id, peso, valor | 4 |
| `distancias_tsp.csv` | Matriz cuadrada, sin encabezados | 4 |
| `puntos_tsp.csv` | Nodos del mapa que usa el TSP (opcional, solo para dibujar la ruta) | 4 |

Cada petición se guarda en `data/resultados.csv` con su tiempo de ejecución.

Hay dos formas de obtener los datos:

**Ciudad sintética.** Genera una malla con calles de un sentido, el log de tráfico y los suministros. Es lo más rápido para probar.

```
python scripts/generar_datos.py
```

Opciones: `--lado` (tamaño de la malla), `--tsp` (puntos del agente viajero), `--log` (caracteres del registro), `--semilla` y `--salida`.

**Red vial real de OpenStreetMap.** Convierte la topología real de calles de la CDMX en los CSV anteriores.

1. Exporte los datos de las vías desde [Overpass Turbo](https://overpass-turbo.eu) como JSON y guárdelos como `data/export.json`.
2. Convierta el archivo:

```
python scripts/descargar_osm.py --crudo data/export.json
```

El script también puede descargar por su cuenta con `--zona demo` o `--zona grande`, o con `--bbox SUR OESTE NORTE ESTE`. El conversor no genera `traffic_logs.txt` ni `suministros.csv`; para tenerlos, ejecute primero `generar_datos.py` y después `descargar_osm.py`, que reemplaza solo los archivos del mapa.

## API

Todas las rutas son GET y responden `{"ok": true, "resultado": ..., "tiempo_ms": ...}`. Los errores responden `{"ok": false, "error": "..."}` con código 400 para parámetros inválidos y 503 para un módulo sin datos.

| Endpoint | Parámetros |
|---|---|
| `/api/m1/autocompletar` | `prefijo`, `k` (opcional, por defecto 5) |
| `/api/m1/patron` | `patron` |
| `/api/m2/dijkstra` | `origen`, `destino` |
| `/api/m2/dag` | `origen`, `modo` (`min` o `critico`), `destino` (opcional en `critico`) |
| `/api/m3/mst` | ninguno |
| `/api/m3/flujo` | `fuente`, `sumidero` |
| `/api/m4/mochila` | `capacidad` |
| `/api/m4/tsp` | ninguno |
| `/api/mapa` | ninguno (datos del mapa para la interfaz) |
| `/api/health` | ninguno |

Ejemplo: http://127.0.0.1:8000/api/m2/dijkstra?origen=1&destino=20

## Pruebas

```
python -m pytest
python scripts/estres.py
```

`pytest` ejecuta 69 pruebas unitarias y de la API con datos temporales, sin depender de `data/`. `estres.py` mide cada algoritmo con los datos de `data/` y escribe la tabla en `docs/resultados_estres.md`. GitHub Actions ejecuta `pytest` en cada Pull Request hacia `main`.

## Estructura

```
app/app.py       API y endpoints
app/modulos/     Implementación de los algoritmos
frontend/        Interfaz web con mapa interactivo
scripts/         Generación y conversión de datos, pruebas de estrés
data/            Datasets (solo se versiona la muestra)
tests/           Pruebas unitarias
docs/            Reporte técnico, resultados de estrés e imágenes
```

## Equipo

| Rol | Integrante | Responsabilidad |
|---|---|---|
| Lead Algorithm Engineer (Core 1) | Natalia | Módulos 2 y 3 |
| Lead Algorithm Engineer (Core 2) | Jaquelin | Módulos 1 y 4 |
| Integration Architect | Marco | API, integración, frontend y repositorio |
| Data & QA Engineer | Zeus | Datos, pruebas y mediciones |

## Flujo de trabajo

- No se hace push directo a `main`.
- Cada algoritmo se desarrolla en su rama `feature/...`.
- Todo cambio entra por Pull Request, aprobado por el Integration Architect.
- Los commits usan los prefijos `feat`, `fix`, `test`, `docs` y `chore`.
