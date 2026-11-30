# Módulo 1: Análisis de tráfico y búsqueda (Trie + KMP)
# Responsable: Core 2 
# Datos: data/traffic_logs.txt y data/calles_nombres.csv (nombre, frecuencia)
# OJO: calles.csv del reto no trae nombres; el catálogo se obtiene de OpenStreetMap.
#
# FUNCION cargar(data_dir)
#   trie = Trie vacío
#   POR CADA fila de calles_nombres.csv: trie.insertar(nombre, frecuencia)
#   log = leer traffic_logs.txt completo, quitando espacios y saltos de línea
#   (confirmar el formato real del archivo antes de limpiarlo)
#   regresar { trie, log }
#
# CLASE NodoTrie
#   hijos = diccionario letra -> NodoTrie
#   top   = lista de las mejores K_MAX calles (frecuencia, nombre) bajo este nodo
#
# CLASE Trie
#   insertar(nombre, frecuencia)
#     nodo = raíz
#     POR CADA letra en normalizar(nombre) (minúsculas y sin acentos)
#       nodo = hijo de la letra (crearlo si no existe)
#       agregar (frecuencia, nombre) a nodo.top, ordenar y recortar a K_MAX
#     (se asume que cada nombre aparece una sola vez en el catálogo)
#
#   autocompletar(prefijo, k)
#     validar 1 <= k <= K_MAX
#     nodo = raíz
#     POR CADA letra en normalizar(prefijo)
#       SI no existe el hijo: regresar lista vacía
#       nodo = hijo
#     regresar nombres de los primeros k en nodo.top
#
#   Tiempo: insertar O(L * K log K), buscar O(L + k). Con K constante: O(L)
#   Espacio: O(caracteres totales * K)
#
# FUNCION construir_lps(patron) lps[i] = prefijo propio más largo que también es sufijo
#   lps = ceros, largo = 0, i = 1
#   MIENTRAS i < m
#     SI patron[i] == patron[largo]: largo++, lps[i] = largo, i++
#     SINO SI largo > 0: largo = lps[largo - 1]
#     SINO: lps[i] = 0, i++
#
# FUNCION buscar_kmp(texto, patron)
#   SI patron vacío: error
#   i = 0, j = 0, indices = []
#   MIENTRAS i < n
#     SI texto[i] == patron[j]: i++, j++
#       SI j == m: agregar i - m a indices, j = lps[j - 1]
#     SINO SI j > 0: j = lps[j - 1]
#     SINO: i++
#   regresar { primer_indice (o -1), total, primeros 100 índices }
#   Tiempo: O(n + m)   Espacio: O(m) más las coincidencias
#
# PRUEBAS: prefijo inexistente, patrón al inicio y al final, coincidencias traslapadas
