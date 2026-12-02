# Módulo 4: Logística operativa (Mochila 0/1 + TSP con ramificación y poda)
# Responsable: Core 2
# Datos: data/suministros.csv (id, peso, valor)
#        data/distancias_tsp.csv (matriz cuadrada de 10 a 15 nodos, sin encabezados)
#
# FUNCION cargar(data_dir)
#   suministros = lista con peso y valor enteros no negativos
#   matriz = leer distancias y validar que sea cuadrada y de tamaño <= 15
#   regresar { suministros, matriz }
#
# FUNCION mochila(suministros, W)
#   validar W >= 0 y limitarlo (ej. N * W <= 10 millones) para no agotar memoria
#   dp = matriz (N+1) x (W+1) en ceros
#   PARA i de 1 a N
#     PARA w de 0 a W
#       dp[i][w] = dp[i-1][w]
#       SI peso_i <= w: dp[i][w] = max(dp[i][w], dp[i-1][w - peso_i] + valor_i)
#   reconstruir: w = W
#     PARA i de N a 1
#       SI dp[i][w] != dp[i-1][w]: elegir objeto i, w -= peso_i
#   regresar { valor_maximo: dp[N][W], peso_usado, elegidos }
#   Tiempo: O(N * W)   Espacio: O(N * W)
#
# FUNCION tsp(matriz)
#   n = tamaño, inicio = 0
#   minimo[i] = arista más barata que sale de i (sin diagonal)
#   mejor_costo, mejor_ruta = heurística del vecino más cercano (cota inicial)
#   podadas = 0, exploradas = 0
#
#   FUNCION explorar(actual, ruta, costo, visitados)
#     exploradas++
#     SI ruta tiene n nodos
#       total = costo + matriz[actual][inicio]
#       SI total < mejor_costo: guardar mejor_costo y copia de la ruta
#       regresar
#     POR CADA siguiente no visitado (ordenado por cercanía)
#       nuevo = costo + matriz[actual][siguiente]
#       cota = nuevo + minimo[siguiente] + suma de minimo de los demás no visitados
#       SI cota >= mejor_costo: podadas++, continuar
#       marcar, explorar, desmarcar            (backtracking)
#
#   explorar(inicio, [inicio], 0, {inicio})
#   regresar { ruta: mejor_ruta + [inicio], costo: mejor_costo, podadas, exploradas }
#   podadas cuenta ramas cortadas (cada una evita todo su subárbol)
#   Tiempo: peor caso O((n-1)!) (por n en la cota)   Espacio: O(n)
#
# PRUEBAS: capacidad 0, ningún objeto cabe, TSP de 4 nodos resuelto a mano,
#          medir tiempos con n = 10, 12 y 15
