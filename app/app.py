# Punto de entrada de la API (Falcon). Responsable: Integration Architect.
# Ejecutar desde mi_proyecto/:  python -m app.app
# Aquí no van algoritmos: solo recibir peticiones, validar, llamar módulos y responder JSON.
#
# IMPORTAR: falcon, waitress, time, pathlib y los 4 módulos
#
# CONSTANTES
#   DATA_DIR     = mi_proyecto/data
#   FRONTEND_DIR = mi_proyecto/frontend
#
# ARRANQUE (cargar datos una sola vez, no en cada petición)
#   datos_m1 = modulo_1.cargar(DATA_DIR)
#   datos_m2 = modulo_2.cargar(DATA_DIR)
#   datos_m3 = modulo_3.cargar(DATA_DIR)
#   datos_m4 = modulo_4.cargar(DATA_DIR)
#
# FUNCION medir(funcion, argumentos)
#   inicio = time.perf_counter()
#   resultado = funcion(argumentos)
#   tiempo_ms = (time.perf_counter() - inicio) * 1000
#   guardar algoritmo, parámetros y tiempo_ms en data/resultados.csv (evidencia para QA)
#   regresar { "ok": true, "resultado": resultado, "tiempo_ms": tiempo_ms }
#
# ERRORES (mismo formato en todos los endpoints)
#   parámetro faltante o inválido -> 400 { "ok": false, "error": mensaje }
#   nodo inexistente              -> 404
#   los módulos lanzan ValueError o KeyError y aquí se traducen
#
# ENDPOINTS (una clase por recurso con on_get)
#   GET /api/health
#   GET /api/m1/autocompletar?prefijo=Zarago&k=5
#   GET /api/m1/patron?patron=RRVAR
#   GET /api/m2/dijkstra?origen=1&destino=20
#   GET /api/m2/floyd?origen=1&destino=20
#   GET /api/m2/dag?origen=1&modo=min          (modo: min | critico)
#   GET /api/m3/mst
#   GET /api/m3/flujo?fuente=1&sumidero=20
#   GET /api/m4/mochila?capacidad=100
#   GET /api/m4/tsp
#
# CREAR APP
#   app = falcon.App()
#   registrar cada ruta con app.add_route
#   servir FRONTEND_DIR/static en /static con app.add_static_route
#   servir index.html en /
#
# MAIN
#   waitress.serve(app, host="127.0.0.1", port=8000)
