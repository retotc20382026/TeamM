# Urban OS: motor algorítmico para una Smart City

## Reporte técnico final · Entrega final (Semana 5)

**Análisis y Diseño de Algoritmos Avanzados · Reto, Periodo 3 · Team M**

| Rol | Integrante | Responsabilidad |
|---|---|---|
| Lead Algorithm Engineer (Core 1) | Natalia | Módulo 2 (ruteo de emergencias) y Módulo 3 (infraestructura y evacuación) |
| Lead Algorithm Engineer (Core 2) | Jaquelin | Módulo 1 (tráfico y búsqueda) y Módulo 4 (logística operativa) |
| Integration Architect | Marco | API, integración, frontend y administración del repositorio |
| Data & QA Engineer | Zeus | Datos, pruebas y mediciones |

Repositorio: https://github.com/retotc20382026/TeamM

## 1. Resumen

Urban OS es un motor algorítmico que procesa datos urbanos y responde por una API REST (Python, Falcon y Waitress). Implementa desde cero cuatro de los cinco módulos del reto y los integra en un solo servidor. Cada petición devuelve la solución y el tiempo que tardó el algoritmo en milisegundos.

Se probó con la red vial real de la zona central de la Ciudad de México, descargada de OpenStreetMap: **57,173 cruces y 84,197 tramos de calle**. Todos los algoritmos responden en menos de dos segundos con ese tamaño; los detalles están en la sección 8.

## 2. Selección de módulos

El gobierno financia exactamente 4 de los 5 módulos. Se eligieron los módulos 1 a 4 y se dejó fuera el módulo 5 (Sectorización).

| Módulo | Estructuras y algoritmos | Complejidad temporal | Impacto técnico |
|---|---|---|---|
| 1. Tráfico y búsqueda | Trie con top-K por nodo, KMP | O(L) por consulta, O(n + m) | La consulta no depende del tamaño del catálogo; KMP lee el registro una sola vez |
| 2. Ruteo de emergencias | Dijkstra con Min-Heap, ruteo en DAG | O((V + E) log V), O(V + E) | Es el núcleo de navegación y debe responder en tiempo interactivo sobre un grafo grande |
| 3. Infraestructura y evacuación | Kruskal con Union-Find, Edmonds-Karp | O(E log E), O(V · E²) | Reduce el costo de la fibra óptica y detecta los cuellos de botella de una evacuación |
| 4. Logística operativa | Mochila 0/1 (DP), TSP con ramificación y poda | O(N · W), O((n − 1)!) en el peor caso | Muestra cómo atacar problemas NP-difíciles con programación dinámica y poda |

Los cuatro módulos cubren cuatro familias distintas de algoritmos (grafos, árboles y flujo, cadenas, programación dinámica y búsqueda con poda) y los dos de grafos comparten la misma red de calles. El módulo 5 se dejó fuera por el costo de implementación: el diagrama de Voronoi exacto requiere estructuras geométricas especializadas, y el ABB óptimo de Gilbert y Moore resuelve un problema de índices de búsqueda que aporta menos al flujo de emergencias que los otros cuatro módulos.

## 3. Arquitectura: Entradas, Procesos y Salidas

```mermaid
flowchart LR
  A["<b>Entrada</b><br/>nodos.csv · calles.csv<br/>calles_nombres.csv<br/>traffic_logs.txt<br/>suministros.csv · distancias_tsp.csv"] --> B["<b>Carga única</b><br/>cargar() de cada módulo<br/>grafos, Trie y tablas en RAM"]
  B --> C["<b>Proceso</b><br/>Dijkstra · DAG · Kruskal<br/>Edmonds-Karp · Trie · KMP<br/>Mochila · TSP"]
  C --> D["<b>Salida</b><br/>JSON con resultado<br/>y tiempo_ms"]
  D --> E["Frontend web<br/>formularios y mapa"]
```

Diagrama EPS detallado por módulo:

![Diagrama EPS de Urban OS](img/eps.png)

- **Ningún dato está quemado en el código.** Los archivos se leen al arrancar el servidor y se guardan en memoria, de modo que cada petición no vuelve a leer el disco.
- **Estructuras propias.** Min-Heap, cola FIFO, Union-Find, Trie, tabla `lps` de KMP, tabla de programación dinámica y grafo residual están programados sin librerías como `networkx` o `scipy`.
- **Errores.** Un parámetro faltante o inválido, o un nodo inexistente, responde 400. Si un módulo no pudo cargar sus datos, responde 503 y los demás siguen funcionando.

### Estructura del repositorio

```
app/app.py            API: rutas, medición de tiempos y manejo de errores
app/modulos/          modulo_1.py a modulo_4.py (algoritmos)
frontend/             index.html y static/ (interfaz con mapa)
scripts/              generar_datos.py, descargar_osm.py, estres.py
tests/                pruebas unitarias y de la API
docs/                 este reporte y sus imágenes
data/                 datasets (fuera del repositorio, solo sample_data.json)
.github/workflows/    integración continua
```

### Endpoints

Todos son `GET` y responden `{"ok": true, "resultado": ..., "tiempo_ms": ...}`.

| Endpoint | Parámetros |
|---|---|
| `/api/m1/autocompletar` | `prefijo`, `k` (opcional) |
| `/api/m1/patron` | `patron` |
| `/api/m2/dijkstra` | `origen`, `destino` |
| `/api/m2/dag` | `origen`, `modo` (`min` o `critico`), `destino` (opcional en `critico`) |
| `/api/m3/mst` | ninguno |
| `/api/m3/flujo` | `fuente`, `sumidero` |
| `/api/m4/mochila` | `capacidad` |
| `/api/m4/tsp` | ninguno |
| `/api/mapa` | ninguno (datos para dibujar el mapa) |
| `/api/health` | ninguno (estado de cada módulo) |

## 4. Datos

### 4.1 Red vial real (OpenStreetMap)

| Concepto | Valor |
|---|---|
| Fuente | OpenStreetMap, consulta con Overpass API (Overpass Turbo) |
| Fecha de los datos | 3 de diciembre de 2026 (marca de tiempo 06:28 UTC) |
| Zona | Centro de la Ciudad de México y municipios conurbados, aprox. 19.32 a 19.49 N y 99.23 a 99.03 O (unos 410 km²) |
| Descarga | 124,541 nodos y 36,963 vías |
| Cruces tras la conversión | 57,173 |
| Tramos de calle | 84,197 (42,432 de un solo sentido) |
| Aristas dirigidas en el grafo | 125,962 |
| Longitud total de calles | 6,718 km |
| Nombres de calle distintos | 10,878 |

![Descarga en Overpass Turbo](img/overpass_descarga.png)

Datos © colaboradores de OpenStreetMap, disponibles bajo la licencia ODbL (https://www.openstreetmap.org/copyright).

Se descargaron únicamente las vías conducibles (autopistas, avenidas, calles secundarias y residenciales, y sus enlaces) con esta consulta:

```
[out:json][timeout:300];
way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$"]({{bbox}});
out body;
>;
out skel qt;
```

### 4.2 Conversión a las estructuras del motor

El script `scripts/descargar_osm.py` convierte la respuesta de Overpass a los archivos que lee el motor:

1. **Cruces.** Un nodo es un cruce si lo comparten dos o más vías o si es el extremo de una vía. Los nodos intermedios solo aportan distancia.
2. **Tramos.** Cada tramo une dos cruces consecutivos de una vía. Su distancia es la suma de las distancias haversine entre los nodos que recorre.
3. **Sentido.** Se respeta la etiqueta `oneway` (incluido el sentido inverso). Las glorietas y las autopistas son de un solo sentido por defecto.
4. **Capacidad (autos por hora).** Se estima según el tipo de vía:

| Tipo de vía | Capacidad |
|---|---|
| motorway | 4,000 |
| trunk | 3,000 |
| primary | 2,400 |
| secondary | 1,800 |
| tertiary | 1,200 |
| unclassified | 800 |
| residential | 600 |
| living_street | 300 |
| enlaces (`*_link`) | 800 a 1,500 |

5. **Conectividad.** Se conserva solo la mayor componente fuertemente conexa (algoritmo de Kosaraju iterativo). Así cualquier par de cruces tiene ruta en los dos sentidos. Se descartaron 782 cruces.
6. **Identificadores.** Los cruces se renumeran de 1 a N.

Los archivos resultantes son `nodos.csv`, `calles.csv`, `calles_nombres.csv` (con la frecuencia de cada nombre, igual al número de tramos), `distancias_tsp.csv` y `puntos_tsp.csv`. Cada cruce y cada calle se lee de estos archivos; no hay nada escrito en el código.

### 4.3 Datos sintéticos

| Archivo | Origen |
|---|---|
| `traffic_logs.txt` | Cadena de caracteres V (verde), A (ámbar), R (rojo) y B (bloqueo) generada con una cadena de Markov, con el patrón `RRVAR` insertado a propósito |
| `suministros.csv` | 20 suministros de rescate con peso y prioridad inventados |
| `distancias_tsp.csv` | 12 cruces de la red real; la distancia es la haversine multiplicada por 1.2 |

Para comprobar el escalamiento también se generó una ciudad sintética de 102,400 cruces con `scripts/generar_datos.py --lado 320`.

## 5. Algoritmos y estructuras

### 5.1 Módulo 1: tráfico y búsqueda

**Trie con top-K por nodo.** Cada nodo guarda las K = 10 calles más buscadas que pasan por él, ordenadas por frecuencia. Buscar un prefijo es recorrer sus letras y leer la lista del último nodo, sin explorar el subárbol. El texto se normaliza (minúsculas y sin acentos).

**KMP.** La tabla `lps` guarda, para cada posición del patrón, el prefijo propio más largo que también es sufijo. El índice del texto nunca retrocede, y las coincidencias traslapadas también se cuentan. Devuelve el primer índice, el total y los primeros 100 índices.

![Autocompletar](img/ui_autocompletar.png)

![Búsqueda de patrón](img/ui_patron.png)

### 5.2 Módulo 2: ruteo de emergencias

**Dijkstra con Min-Heap propio.** El heap guarda pares (costo, nodo). Las entradas obsoletas se descartan al sacarlas (`d > dist[u]`) y la búsqueda se detiene al llegar al destino. Respeta las calles de un solo sentido.

**Ruteo en DAG.** Se ordena el grafo con el algoritmo de Kahn y se relajan las aristas en una sola pasada. Soporta el modo mínimo y el camino crítico (el más largo). Si el grafo tuviera ciclos, lo detecta y lo avisa.

![Dijkstra sobre la red real](img/ui_dijkstra.png)

![Ruteo en DAG](img/ui_dag.png)

### 5.3 Módulo 3: infraestructura y evacuación

**Kruskal con Union-Find.** Ordena las calles de la más barata a la más cara y descarta las que cerrarían un ciclo. Union-Find usa compresión de caminos y unión por rango. Informa si el grafo resultante es conexo (V − 1 aristas).

**Edmonds-Karp.** Busca caminos aumentantes con BFS sobre el grafo residual, que se construye respetando el sentido y suma las calles paralelas. Al terminar devuelve el flujo máximo, el número de caminos y los cuellos de botella (el corte mínimo: las calles que salen de la zona alcanzable hacia la no alcanzable).

![Kruskal: red de fibra óptica](img/ui_kruskal.png)

![Edmonds-Karp: cuellos de botella](img/ui_flujo.png)

### 5.4 Módulo 4: logística operativa

**Mochila 0/1.** Se llena la tabla de programación dinámica y se recorre al revés para recuperar los suministros elegidos. Valida que la tabla no supere 10 millones de celdas para no agotar la memoria.

**TSP con ramificación y poda.** Se parte de la solución del vecino más cercano como cota superior. En cada paso se calcula una cota inferior (costo acumulado más la arista mínima de salida de cada nodo pendiente) y se descarta la rama si no puede mejorar la mejor solución. Se reporta cuántas ramas se podaron. Se limita a 15 nodos.

![Mochila 0/1](img/ui_mochila.png)

![TSP con poda sobre la red real](img/ui_tsp.png)

## 6. Análisis asintótico

V es el número de cruces, E el de calles, L el largo del prefijo, K = 10 (calles guardadas por nodo), n y m los largos del texto y del patrón, N el número de suministros y W la capacidad.

| Algoritmo | Tiempo | Espacio | Estructura principal |
|---|---|---|---|
| Carga de un grafo | O(V + E) | O(V + E) | Listas de adyacencia |
| Dijkstra | O((V + E) log V) | O(V + E) | Min-Heap |
| Ruteo en DAG | O(V + E) | O(V + E) | Cola FIFO y orden topológico |
| Kruskal | O(E log E) | O(V + E) | Union-Find |
| Edmonds-Karp | O(V · E²) | O(V + E) | Grafo residual |
| Trie, inserción | O(L · K log K) | O(caracteres · K) | Trie con top-K |
| Trie, consulta | O(L + k), es decir O(L) con K fijo | O(k) | Trie con top-K |
| KMP | O(n + m) | O(m) | Tabla `lps` |
| Mochila 0/1 | O(N · W) | O(N · W) | Matriz de programación dinámica |
| TSP con poda | O((n − 1)!) en el peor caso | O(n²) por la matriz y los vecinos ordenados; la recursión usa O(n) | Backtracking con cota |

**Notas de justificación**

- **Dijkstra.** Con un Min-Heap con entradas obsoletas el heap llega a tener a lo sumo E entradas, y log E = O(log V), de modo que se mantiene O((V + E) log V).
- **Union-Find.** Con compresión de caminos y unión por rango cada operación cuesta O(α(V)), prácticamente constante. El costo de Kruskal lo domina el ordenamiento.
- **Edmonds-Karp.** Al elegir siempre el camino con menos aristas (BFS), el número de caminos aumentantes es O(V · E) y cada BFS cuesta O(E).
- **Trie.** La inserción ordena la lista de K elementos en cada letra del nombre. La consulta solo recorre L nodos y lee k elementos ya ordenados.
- **Mochila.** Se guarda la tabla completa porque hace falta recorrerla al revés para saber qué suministros se eligieron.
- **TSP.** La poda no cambia el peor caso, pero reduce el trabajo de forma drástica en la práctica (sección 8).

## 7. Instrucciones de ejecución

Requiere Python 3 y Git (se probó con Python 3.13 y 3.15). En Windows se usa `python -m pip` si `pip` no está en el PATH.

```
git clone https://github.com/retotc20382026/TeamM.git
cd TeamM
python -m pip install -r requirements.txt
```

**Datos.** Hay dos opciones. La primera genera una ciudad sintética:

```
python scripts/generar_datos.py
```

La segunda usa la red real de OpenStreetMap. Se puede descargar directamente o con un archivo exportado desde Overpass Turbo:

```
python scripts/descargar_osm.py --zona demo --crudo data/osm_demo.json
python scripts/descargar_osm.py --crudo data/export.json
```

**Servidor y frontend.**

```
python -m app.app
```

Luego se abre http://127.0.0.1:8000/ en el navegador. En `http://127.0.0.1:8000/api/health` se ve el estado de cada módulo. Ejemplo de petición:

```
http://127.0.0.1:8000/api/m2/dijkstra?origen=1&destino=20
```

**Pruebas y mediciones.**

```
python -m pytest
python scripts/estres.py
```

`estres.py` guarda la tabla de la sección 8 en `docs/resultados_estres.md`. Cada petición a la API se guarda además en `data/resultados.csv` con su tiempo.

## 8. Pruebas y resultados de estrés

### 8.1 Pruebas automáticas

El repositorio tiene 69 pruebas con `pytest`:

- Pruebas unitarias de cada algoritmo, con casos límite (destino inalcanzable, capacidad cero, ningún suministro cabe, ciclo en el DAG, coincidencias traslapadas, matrices inválidas) y comparaciones contra fuerza bruta en KMP, mochila y TSP.
- Pruebas de la API (parámetros faltantes, nodos inexistentes, módulos sin datos y registro de tiempos).
- Pruebas de la conversión desde OpenStreetMap.

GitHub Actions ejecuta `pytest` en cada Pull Request hacia `main`.

### 8.2 Red vial real

Entorno de medición: Windows 10, Python 3.15.2, Intel64 Family 6 Model 158 Stepping 13, GenuineIntel

| Algoritmo | Prueba | Tiempo | Detalle |
|---|---|---|---|
| Carga módulo 1 | Trie con catálogo de calles + log de tráfico | 274.3 ms |  |
| Carga módulo 2 | Grafo dirigido + grafo para DAG | 575.8 ms |  |
| Carga módulo 3 | Nodos y calles con capacidad | 328.9 ms |  |
| Carga módulo 4 | Suministros y matriz TSP | 0.4 ms |  |
| Trie | 1,000 consultas · catálogo de 10,878 calles | 2.2 µs por consulta | 0 consultas sin coincidencias |
| KMP | Registro de 1,000,000 caracteres | 61.1 ms (mediana de 5, máx. 93.7 ms) | 1,172 coincidencias |
| KMP | Registro de 10,000,000 caracteres | 514.5 ms (mediana de 3, máx. 517.4 ms) | 7,196 coincidencias |
| Dijkstra | 10 pares aleatorios · 57,173 cruces · 125,962 aristas dirigidas | 74.8 ms (mediana de 10, máx. 130.0 ms) |  |
| DAG (camino crítico) | 57,173 cruces · 125,962 aristas dirigidas | 79.5 ms (mediana de 5, máx. 86.2 ms) |  |
| DAG (mínimo) | 57,173 cruces · 125,962 aristas dirigidas | 77.0 ms (mediana de 5, máx. 83.1 ms) |  |
| Kruskal | 57,173 nodos · 84,197 calles | 139.6 ms (mediana de 5, máx. 224.5 ms) | 57,172 tramos, 3,003 km, conexo: True |
| Edmonds-Karp | 5 pares aleatorios · 57,173 cruces · 125,962 aristas dirigidas | 191.1 ms (mediana de 5, máx. 282.9 ms) | flujos de 1,200, 1,200, 600, 1,800, 300 autos/h |
| Mochila 0/1 | 1,000 suministros · capacidad 9,000 | 1,155.3 ms (mediana de 3, máx. 1,166.0 ms) | valor 175,075 |
| Mochila 0/1 | 20 suministros del archivo · capacidad 100 | 0.2 ms (mediana de 20, máx. 0.2 ms) | valor 793 |
| TSP con poda | 10 puntos de la ciudad | 4.3 ms | 21,080 podadas, 8,700 exploradas, 70.8 % podado |
| TSP con poda | 12 puntos de la ciudad | 42.3 ms | 225,703 podadas, 76,942 exploradas, 74.6 % podado |
| TSP con poda | 15 puntos de la ciudad | 225.9 ms | 1,498,309 podadas, 305,206 exploradas, 83.1 % podado |

### 8.3 Escalamiento a 102,400 cruces (ciudad sintética)

Esta tabla se midió en un equipo distinto al de la sección 8.2, así que sus tiempos no son comparables con los de la red real. La fila del Trie usa un catálogo de solo 76 nombres.

Entorno de medición: Linux 6.18.44-fc-v1157, Python 3.13.18, x86_64, memoria máxima 447 MB

| Algoritmo | Prueba | Tiempo | Detalle |
|---|---|---|---|
| Carga módulo 1 | Trie con catálogo de calles + log de tráfico | 3.1 ms |  |
| Carga módulo 2 | Grafo dirigido + grafo para DAG | 850.4 ms |  |
| Carga módulo 3 | Nodos y calles con capacidad | 336.9 ms |  |
| Carga módulo 4 | Suministros y matriz TSP | 0.2 ms |  |
| Trie | 1,000 consultas · catálogo de 76 calles | 1.1 µs por consulta | 0 consultas sin coincidencias |
| KMP | Registro de 1,000,000 caracteres | 67.2 ms (mediana de 5, máx. 69.1 ms) | 1,187 coincidencias |
| KMP | Registro de 10,000,000 caracteres | 632.1 ms (mediana de 3, máx. 648.5 ms) | 7,247 coincidencias |
| Dijkstra | 10 pares aleatorios · 102,400 cruces · 306,878 aristas dirigidas | 85.5 ms (mediana de 10, máx. 304.1 ms) |  |
| DAG (camino crítico) | 102,400 cruces · 306,878 aristas dirigidas | 276.7 ms (mediana de 5, máx. 280.6 ms) |  |
| DAG (mínimo) | 102,400 cruces · 306,878 aristas dirigidas | 266.8 ms (mediana de 5, máx. 272.0 ms) |  |
| Kruskal | 102,400 nodos · 204,160 calles | 507.7 ms (mediana de 5, máx. 529.4 ms) | 102,399 tramos, 105,781 km, conexo: True |
| Edmonds-Karp | 5 pares aleatorios · 102,400 cruces · 306,878 aristas dirigidas | 1,891.2 ms (mediana de 5, máx. 3,101.2 ms) | flujos de 5,000, 1,150, 5,050, 2,000, 5,050 autos/h |
| Mochila 0/1 | 1,000 suministros · capacidad 9,000 | 975.9 ms (mediana de 3, máx. 976.4 ms) | valor 176,198 |
| Mochila 0/1 | 20 suministros del archivo · capacidad 100 | 0.1 ms (mediana de 20, máx. 0.2 ms) | valor 793 |
| TSP con poda | 10 puntos de la ciudad | 5.6 ms | 28,231 podadas, 12,605 exploradas, 69.1 % podado |
| TSP con poda | 12 puntos de la ciudad | 55.4 ms | 329,270 podadas, 114,739 exploradas, 74.2 % podado |
| TSP con poda | 15 puntos de la ciudad | 775.3 ms | 5,768,225 podadas, 1,299,028 exploradas, 81.6 % podado |

### 8.4 Interpretación

- **KMP es lineal.** Con 10 veces más texto (de 1 a 10 millones de caracteres) el tiempo pasa de 61 ms a 515 ms, un factor cercano a 10 como predice O(n + m).
- **Trie.** Una consulta tarda unos 2 µs con 10,878 nombres. En la ciudad sintética de 8.3, con solo 76 nombres y en otro equipo, tardó 1.1 µs: el tiempo es del mismo orden y no crece con el tamaño del catálogo (O(L)).
- **Grafos.** En el equipo donde se midió la ciudad sintética, pasar de 57 mil a 102 mil cruces (de 84 mil a 204 mil calles) multiplicó el tiempo de Kruskal (de 140 ms a 508 ms) y del DAG (de 89 ms a 277 ms) por cerca de 3, de acuerdo con O(E log E) y O(V + E). Dijkstra casi no cambió porque se detiene al llegar al destino.
- **Edmonds-Karp** es el que más crece (de 0.17 s con la red real a 1.9 s con la sintética en ese mismo equipo), coherente con su cota O(V · E²), aunque en la práctica queda muy por debajo del peor caso.
- **Mochila.** Con 1,000 suministros y W = 9,000 se llenan 9 millones de celdas en cerca de 1.2 s, proporcional a N · W.
- **TSP.** El tiempo crece rápido con el número de puntos (de 4 ms con 10 puntos a 226 ms con 15 en la red real), pero sigue siendo muy inferior a recorrer las (n − 1)! rutas: con 15 puntos habría que revisar más de 87 mil millones. De las ramas que se evalúan, entre el 70 % y el 83 % se descartan antes de expandirse, y cada una evita recorrer todo su subárbol. El tiempo depende de la instancia: en el equipo de la sección 8.3, otros 15 puntos de la ciudad sintética tardaron 0.8 s contra 0.18 s de los de la red real.

## 9. Limitaciones y trabajo futuro

- **Datos sintéticos.** El registro de tráfico, los suministros y la capacidad de las calles son sintéticos o estimados; solo la topología y los nombres de las calles son reales. La capacidad se deduce del tipo de vía, no de aforos medidos.
- **Distancias del TSP.** Son líneas rectas multiplicadas por 1.2, no distancias reales por calle. Una mejora natural es calcularlas con Dijkstra entre los puntos.
- **DAG.** El grafo del módulo de DAG se construye orientando cada calle del identificador menor al mayor, lo que garantiza que no haya ciclos. Es una aproximación; en un caso real representaría calles de un solo sentido sin ciclos o dependencias de obras.
- **Edmonds-Karp.** Su cota O(V · E²) lo hace el algoritmo menos escalable; con redes mucho mayores convendría un algoritmo como Dinic.
- **Mapa.** Es un dibujo propio de las calles sobre un lienzo, sin mapa base, y se vuelve lento con cientos de miles de aristas.
- **Módulo 5.** Quedó fuera del alcance; Voronoi y el ABB óptimo serían la ampliación natural.

## 10. Conclusiones

Cada algoritmo evita trabajo innecesario: Dijkstra se detiene al llegar al destino, el DAG se resuelve en una sola pasada, Kruskal descarta ciclos con Union-Find, el Trie guarda las respuestas ya ordenadas, KMP nunca relee el texto, la mochila reutiliza su tabla y el TSP poda las rutas que no pueden ganar. Las mediciones sobre la red vial real de la Ciudad de México y sobre una ciudad sintética de más de 100 mil cruces confirman el comportamiento asintótico esperado.

## 11. Referencias

- OpenStreetMap contributors. Datos disponibles bajo la licencia ODbL. https://www.openstreetmap.org/copyright
- Overpass API y Overpass Turbo. https://overpass-turbo.eu
- Cormen, T. H., Leiserson, C. E., Rivest, R. L. y Stein, C. *Introduction to Algorithms*. MIT Press.
- Knuth, D. E., Morris, J. H. y Pratt, V. R. (1977). Fast pattern matching in strings. *SIAM Journal on Computing*.
- Edmonds, J. y Karp, R. M. (1972). Theoretical improvements in algorithmic efficiency for network flow problems. *Journal of the ACM*.
