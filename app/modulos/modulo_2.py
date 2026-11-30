# Módulo 2: Ruteo de emergencias (Dijkstra, Floyd-Warshall, DAG)
# Responsable: Core 1 
# Datos: data/nodos.csv (ID, Latitud, Longitud)
#        data/calles.csv (Origen_ID, Destino_ID, Distancia, Sentido)
#
# FUNCION cargar(data_dir)
#   grafo = { id: [] } por cada nodo
#   POR CADA calle
#     costo = Distancia * factor_trafico (1.0 si no hay columna de tráfico)
#     agregar origen -> destino con costo
#     SI es doble sentido: agregar destino origen
#   (revisar en el CSV qué valores usa la columna Sentido)
#   regresar grafo
#
# FUNCION dijkstra(grafo, origen, destino) pesos no negativos
#   validar que ambos nodos existan
#   dist = infinito para todos, dist[origen] = 0, previo = {}
#   heap = [(0, origen)] usar heapq
#   MIENTRAS heap no vacío
#     d, u = sacar mínimo
#     SI d > dist[u]: continuar entrada obsoleta
#     SI u == destino: terminar
#     POR CADA (v, peso) en grafo[u]
#       SI d + peso < dist[v]: dist[v] = d + peso, previo[v] = u, meter al heap
#   SI dist[destino] es infinito: regresar sin ruta
#   regresar { ruta: reconstruir(previo, origen, destino), costo }
#   Tiempo: O((V + E) log V) Espacio: O(V + E)
#
# FUNCION reconstruir(previo, origen, destino)
#   retroceder desde destino usando previo hasta origen e invertir la lista
#
# FUNCION floyd_warshall(grafo, origen, destino)
#   SI V > 400: error (O(V^3) es inviable en grafos grandes)
#   D = matriz infinito, diagonal 0, siguiente = matriz vacía
#   llenar D con las aristas (si hay repetidas, la menor)
#   POR k, POR i, POR j
#     SI D[i][k] + D[k][j] < D[i][j]: actualizar D y siguiente[i][j] = siguiente[i][k]
#   reconstruir ruta con siguiente
#   guardar las matrices en caché para no recalcular
#   Tiempo: O(V^3)   Espacio: O(V^2)
#
# FUNCION orden_topologico(grafo) algoritmo de Kahn
#   entrada[v] = número de aristas que llegan a v
#   cola = nodos con entrada 0
#   MIENTRAS cola: sacar u, agregar a orden, restar 1 a sus vecinos, encolar los que lleguen a 0
#   SI len(orden) < V: error "el grafo tiene ciclos"
#
# FUNCION ruta_dag(grafo, origen, modo)
#   Usar un grafo solo de un sentido y sin ciclos (data/dag.csv con el mismo formato)
#   orden = orden_topologico(grafo)
#   dist[origen] = 0, resto = +inf si modo min, -inf si modo critico
#   POR CADA u en orden (saltar los no alcanzados)
#     relajar cada arista quedándose con el menor (min) o mayor (critico)
#   regresar costos alcanzables, camino al nodo final y orden topológico
#   Tiempo: O(V + E)   Espacio: O(V + E)
#
# PRUEBAS: origen == destino, destino inalcanzable, grafo con ciclo en DAG,
#          comparar Dijkstra contra Floyd en un subgrafo pequeño
