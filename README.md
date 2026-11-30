# Urban OS

Motor algorítmico para una Smart City. Es una API REST en Python con Falcon que lee datos urbanos desde archivos externos, ejecuta el algoritmo solicitado y devuelve el resultado en JSON junto con su tiempo de ejecución.

## Módulos

| Módulo | Función | Algoritmos | Complejidad temporal |
|---|---|---|---|
| 1. Tráfico y búsqueda | Autocompletar calles y detectar patrones | Trie, KMP | O(L), O(n + m) |
| 2. Ruteo de emergencias | Rutas óptimas | Dijkstra, Floyd-Warshall, DAG | O((V + E) log V), O(V³), O(V + E) |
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

Servidor local: http://127.0.0.1:8000 (disponible al implementar `app.py`).

Pruebas: `python -m pytest`

## Flujo de trabajo

- No se hace push directo a `main`.
- Cada algoritmo se desarrolla en su rama `feature/...`.
- Todo cambio entra por Pull Request, aprobado por el Integration Architect.
- Commits con prefijos `feat`, `fix`, `test`, `docs` y `chore`.