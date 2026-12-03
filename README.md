# Urban OS

Motor algorítmico para una Smart City. Es una API REST en Python con Falcon que lee datos urbanos desde archivos externos, ejecuta el algoritmo solicitado y devuelve el resultado en JSON junto con su tiempo de ejecución.

## Módulos

| Módulo | Función | Algoritmos | Complejidad temporal |
|---|---|---|---|
| 1. Tráfico y búsqueda | Autocompletar calles y detectar patrones | Trie, KMP | O(L), O(n + m) |
| 2. Ruteo de emergencias | Rutas óptimas | Dijkstra, DAG | O((V + E) log V), O(V + E) |
| 3. Infraestructura y evacuación | Fibra óptica y capacidad de evacuación | Kruskal, Edmonds-Karp | O(E log E), O(V E²) |
| 4. Logística operativa | Carga de camiones y recolección | Mochila 0/1, TSP con poda | O(N W), O((n-1)!) en el peor caso |

## Estructura

```
app/app.py       API y endpoints
app/modulos/     Implementación de los algoritmos
frontend/        Interfaz web
data/            Datasets (solo se versiona la muestra)
tests/           Pruebas unitarias
```

## Instalación y ejecución

```
pip install -r requirements.txt
python -m app.app
```

Servidor local: http://127.0.0.1:8000

Al arrancar se leen los archivos de `data/` una sola vez. Si a un módulo le faltan datos, sus endpoints responden 503 y los demás siguen funcionando. `GET /api/health` muestra el estado de cada módulo.

## Datos esperados en `data/`

| Archivo | Módulo |
|---|---|
| `nodos.csv`, `calles.csv` | 2 y 3 |
| `calles_nombres.csv` (nombre, frecuencia) | 1 |
| `traffic_logs.txt` | 1 |
| `suministros.csv` (id, peso, valor) | 4 |
| `distancias_tsp.csv` (matriz cuadrada, sin encabezados) | 4 |

Cada petición se guarda en `data/resultados.csv` con su tiempo de ejecución.

## API

Todas son `GET` y responden `{"ok": true, "resultado": ..., "tiempo_ms": ...}`. Los errores responden `{"ok": false, "error": "..."}`.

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

Ejemplo: `http://127.0.0.1:8000/api/m2/dijkstra?origen=1&destino=20`

Pruebas: `python -m pytest`

## Flujo de trabajo

- No se hace push directo a `main`.
- Cada algoritmo se desarrolla en su rama `feature/...`.
- Todo cambio entra por Pull Request, aprobado por el Integration Architect.
- Commits con prefijos `feat`, `fix`, `test`, `docs` y `chore`.
