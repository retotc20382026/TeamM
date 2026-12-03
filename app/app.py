#responsable Marco

import csv
import json
import threading
import time
from datetime import datetime
from pathlib import Path

import falcon
import waitress

from app.modulos import modulo_1, modulo_2, modulo_3, modulo_4

RAIZ = Path(__file__).resolve().parent.parent
DATA_DIR = RAIZ / "data"
FRONTEND_DIR = RAIZ / "frontend"

def cargar_mapa(data_dir):
    nodos = {}
    with open(data_dir / "nodos.csv", newline="", encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            nodos[fila["ID"].strip()] = [float(fila["Latitud"]), float(fila["Longitud"])]
    calles = []
    with open(data_dir / "calles.csv", newline="", encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            un_sentido = fila["Es_Un_Sentido"].strip().lower() == "true"
            calles.append([fila["Origen_ID"].strip(), fila["Destino_ID"].strip(), un_sentido])
    tsp = []
    archivo = data_dir / "puntos_tsp.csv"
    if archivo.exists():
        tsp = archivo.read_text(encoding="utf-8").split()
    return {"nodos": nodos, "calles": calles, "tsp": tsp}


CARGADORES = {
    "m1": modulo_1.cargar,
    "m2": modulo_2.cargar_datos,
    "m3": modulo_3.cargar_datos,
    "m4": modulo_4.cargar,
    "mapa": cargar_mapa,
}


class Estado:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.datos = {}
        self.errores = {}
        self.lock = threading.Lock()
        self.registro = self.data_dir / "resultados.csv"
        for clave, cargar in CARGADORES.items():
            inicio = time.perf_counter()
            try:
                self.datos[clave] = cargar(self.data_dir)
                ms = (time.perf_counter() - inicio) * 1000
                print(f"[{clave}] datos cargados en {ms:.1f} ms")
            except Exception as e:
                self.errores[clave] = f"{type(e).__name__}: {e}"
                print(f"[{clave}] sin datos: {self.errores[clave]}")

    def obtener(self, clave):
        if clave in self.errores:
            raise falcon.HTTPServiceUnavailable(
                description=f"el modulo {clave} no pudo cargar sus datos ({self.errores[clave]})")
        return self.datos[clave]

    def registrar(self, endpoint, params, ms):
        try:
            nuevo = not self.registro.exists()
            with self.lock, open(self.registro, "a", newline="", encoding="utf-8") as f:
                escritor = csv.writer(f)
                if nuevo:
                    escritor.writerow(["fecha", "endpoint", "parametros", "tiempo_ms"])
                escritor.writerow([datetime.now().isoformat(timespec="seconds"), endpoint,
                                   json.dumps(params, ensure_ascii=False), round(ms, 3)])
        except OSError:
            pass


class Endpoint:
    def __init__(self, estado, ruta, modulo, funcion):
        self.estado = estado
        self.ruta = ruta
        self.modulo = modulo
        self.funcion = funcion

    def on_get(self, req, resp):
        datos = self.estado.obtener(self.modulo)
        inicio = time.perf_counter()
        resultado = self.funcion(datos, req)
        ms = (time.perf_counter() - inicio) * 1000
        self.estado.registrar(self.ruta, dict(req.params), ms)
        resp.media = {"ok": True, "resultado": resultado, "tiempo_ms": round(ms, 3)}


class Health:
    def __init__(self, estado):
        self.estado = estado

    def on_get(self, req, resp):
        resp.media = {"ok": True,
                      "modulos": {k: ("ok" if k in self.estado.datos else self.estado.errores[k])
                                  for k in CARGADORES}}


class Mapa:
    def __init__(self, estado):
        self.estado = estado

    def on_get(self, req, resp):
        resp.media = {"ok": True, "resultado": self.estado.obtener("mapa")}


class Index:
    def on_get(self, req, resp):
        archivo = FRONTEND_DIR / "index.html"
        if not archivo.exists():
            raise falcon.HTTPNotFound(description="falta frontend/index.html")
        resp.content_type = falcon.MEDIA_HTML
        resp.text = archivo.read_text(encoding="utf-8")


def m1_autocompletar(d, req):
    prefijo = req.get_param("prefijo", required=True)
    k = req.get_param_as_int("k", default=5)
    return {"prefijo": prefijo, "calles": d["trie"].autocompletar(prefijo, k)}


def m1_patron(d, req):
    patron = req.get_param("patron", required=True)
    return modulo_1.buscar_kmp(d["log"], patron)


def m2_dijkstra(d, req):
    return modulo_2.resolver({"algoritmo": "dijkstra",
                              "origen": req.get_param("origen", required=True),
                              "destino": req.get_param("destino", required=True)}, d)


def m2_dag(d, req):
    return modulo_2.resolver({"algoritmo": "dag",
                              "origen": req.get_param("origen", required=True),
                              "destino": req.get_param("destino"),
                              "modo": req.get_param("modo", default="min")}, d)


def m3_mst(d, req):
    return modulo_3.resolver({"algoritmo": "kruskal"}, d)


def m3_flujo(d, req):
    return modulo_3.resolver({"algoritmo": "edmonds_karp",
                              "fuente": req.get_param("fuente", required=True),
                              "sumidero": req.get_param("sumidero", required=True)}, d)


def m4_mochila(d, req):
    capacidad = req.get_param_as_int("capacidad", required=True, min_value=0)
    return modulo_4.mochila(d["suministros"], capacidad)


def m4_tsp(d, req):
    return modulo_4.tsp(d["matriz"])


RUTAS = [
    ("/api/m1/autocompletar", "m1", m1_autocompletar),
    ("/api/m1/patron", "m1", m1_patron),
    ("/api/m2/dijkstra", "m2", m2_dijkstra),
    ("/api/m2/dag", "m2", m2_dag),
    ("/api/m3/mst", "m3", m3_mst),
    ("/api/m3/flujo", "m3", m3_flujo),
    ("/api/m4/mochila", "m4", m4_mochila),
    ("/api/m4/tsp", "m4", m4_tsp),
]


def error_valor(req, resp, ex, params):
    resp.status = falcon.HTTP_400
    resp.media = {"ok": False, "error": str(ex)}


def error_http(req, resp, ex, params):
    resp.status = ex.status
    resp.media = {"ok": False, "error": ex.description or ex.title}


def crear_app(data_dir=DATA_DIR):
    estado = Estado(data_dir)
    app = falcon.App()
    app.add_error_handler(ValueError, error_valor)
    app.add_error_handler(falcon.HTTPError, error_http)

    app.add_route("/", Index())
    app.add_route("/api/health", Health(estado))
    app.add_route("/api/mapa", Mapa(estado))
    for ruta, modulo, funcion in RUTAS:
        app.add_route(ruta, Endpoint(estado, ruta, modulo, funcion))
    app.add_static_route("/static", str(FRONTEND_DIR / "static"))
    return app


def main():
    app = crear_app()
    print("Urban OS en http://127.0.0.1:8000")
    waitress.serve(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()