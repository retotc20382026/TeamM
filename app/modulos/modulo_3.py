# Módulo 3: Infraestructura y evacuación (Kruskal + Edmonds-Karp)
# Responsable: Core 1
# Datos: data/nodos.csv y data/calles.csv
# OJO: el reto no menciona capacidad en calles.csv. Agregar columna Capacidad (autos/hora)
#      o definir una regla y documentarla en el reporte.
#
# FUNCION cargar(data_dir)
#   aristas_mst = lista (distancia, u, v) tratando el grafo como NO dirigido, sin duplicados
#   capacidad = diccionario de diccionarios respetando el Sentido
#     si hay aristas paralelas, sumar capacidades
#   regresar { nodos, aristas_mst, capacidad }
#
# CLASE UnionFind
#   padre[x] = x, rango[x] = 0
#   encontrar(x): subir hasta la raíz comprimiendo el camino (iterativo)
#   unir(a, b):
#     ra, rb = raíces
#     SI ra == rb: regresar falso
#     colgar el de menor rango bajo el de mayor, regresar verdadero
#
# FUNCION kruskal(nodos, aristas)
#   ordenar aristas por distancia
#   POR CADA (d, u, v)
#     SI unir(u, v): agregar arista, total += d
#     SI ya hay V - 1 aristas: terminar
#   conexo = (aristas elegidas == V - 1)
#   regresar { aristas, presupuesto_total: total, conexo }
#   Tiempo: O(E log E)   Espacio: O(V + E)
#
# FUNCION bfs(residual, fuente, sumidero)
#   cola desde fuente, padre = {}
#   visitar solo vecinos con residual > 0
#   regresar padre si se llega al sumidero, si no nada
#
# FUNCION flujo_maximo(capacidad, fuente, sumidero)
#   validar que existan y que fuente != sumidero
#   residual = COPIA de capacidad (no modificar los datos cargados)
#   agregar arista inversa con 0 solo si no existe
#   total = 0
#   MIENTRAS bfs encuentre camino
#     cuello = mínimo residual a lo largo del camino
#     POR CADA arista (u, v) del camino
#       residual[u][v] -= cuello
#       residual[v][u] += cuello
#     total += cuello
#   alcanzables = nodos visitables desde fuente en el residual final
#   cuellos = aristas originales que van de alcanzables a no alcanzables   (corte mínimo)
#   regresar { flujo_maximo: total, cuellos_de_botella: cuellos }
#   Tiempo: O(V * E^2)   Espacio: O(V + E)
#
# PRUEBAS: grafo desconectado, sumidero inalcanzable (flujo 0),
#          suma de capacidades del corte == flujo máximo
