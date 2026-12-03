# Módulo 3: Infraestructura y Evacuación (Kruskal + Union-Find, Edmonds-Karp)
# Responsable: Core 1 - Natalia
# Datos: data/nodos.csv y data/calles.csv
import csv
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")

# Valores aceptados en la columna Sentido
DOBLE_SENTIDO = {"doble", "doble sentido", "bidireccional", "2", "ambos"}
UN_SENTIDO = {"un sentido", "unico", "único", "unidireccional", "1"}


# 1. Cargar nodos y calles desde el CSV
def leer_calles(data_dir=None):
    base = data_dir or DATA_DIR
    with open(os.path.join(base, "nodos.csv"), encoding="utf-8-sig", newline="") as f:
        nodos = [fila["ID"].strip() for fila in csv.DictReader(f)]

    calles = []
    with open(os.path.join(base, "calles.csv"), encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            calles.append({"origen": fila["Origen_ID"].strip(),
                           "destino": fila["Destino_ID"].strip(),
                           "distancia": float(fila["Distancia_Metros"]),
                           "sentido": (fila.get("Sentido") or "").strip().lower(),
                           "capacidad": int(fila["Capacidad"])})
    return nodos, calles


# Union-Find (Disjoint-Set) - Espacio O(V)
class UnionFind:
    def __init__(self, nodos):
        self.padre = {n: n for n in nodos}     # al inicio cada nodo es su propio grupo
        self.rango = {n: 0 for n in nodos}

    def find(self, x):
        while self.padre[x] != x:
            self.padre[x] = self.padre[self.padre[x]]   # compresión de caminos
            x = self.padre[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                        # ya estaban en el mismo grupo: sería ciclo
        if self.rango[ra] < self.rango[rb]:
            ra, rb = rb, ra
        self.padre[rb] = ra                     # el árbol más chico cuelga del más grande
        if self.rango[ra] == self.rango[rb]:
            self.rango[ra] += 1
        return True


# Kruskal
# Tiempo O(E log E) por ordenar, Espacio O(V + E)
def kruskal(nodos, calles):
    uf = UnionFind(nodos)
    elegidas, total = [], 0
    for c in sorted(calles, key=lambda c: c["distancia"]):   # de la más barata a la más cara
        if uf.union(c["origen"], c["destino"]):              # si no forma ciclo, se instala
            elegidas.append({k: c[k] for k in ("origen", "destino", "distancia")})
            total += c["distancia"]
    conexo = len(elegidas) == len(nodos) - 1                  # un árbol tiene V-1 aristas
    return {"aristas": elegidas, "costo_total": total, "conexo": conexo}


# Grafo residual: residual[u][v] = autos/hora que todavía caben de u a v
# Espacio O(V + E)
def construir_residual(nodos, calles):
    residual = {n: {} for n in nodos}
    originales = {}                             # capacidad real, para el corte mínimo

    def agregar(u, v, cap):
        residual[u][v] = residual[u].get(v, 0) + cap     # suma calles paralelas
        residual[v].setdefault(u, 0)                     # arista inversa
        originales[(u, v)] = originales.get((u, v), 0) + cap

    for c in calles:
        u, v, s = c["origen"], c["destino"], c["sentido"]
        if s not in DOBLE_SENTIDO | UN_SENTIDO:
            raise ValueError(f"valor de Sentido no reconocido: '{s}'")
        agregar(u, v, c["capacidad"])
        if s in DOBLE_SENTIDO:
            agregar(v, u, c["capacidad"])
    return residual, originales


# BFS: camino aumentante con menos aristas. Devuelve {nodo: padre} de lo alcanzado
def bfs(residual, fuente, sumidero):
    padre = {fuente: None}
    cola = [fuente]
    inicio = 0                          # posición del siguiente nodo por atender
    while inicio < len(cola):
        u = cola[inicio]
        inicio += 1
        for v, cap in residual[u].items():
            if cap > 0 and v not in padre:
                padre[v] = u
                if v == sumidero:
                    return padre
                cola.append(v)
    return padre


# Edmonds-Karp (Ford-Fulkerson usando BFS)
# Tiempo O(V * E^2), Espacio O(V + E)
def edmonds_karp(nodos, calles, fuente, sumidero):
    residual, originales = construir_residual(nodos, calles)
    if fuente not in residual or sumidero not in residual:
        raise ValueError("fuente o sumidero no existen en nodos.csv")
    if fuente == sumidero:
        raise ValueError("fuente y sumidero deben ser distintos")

    flujo_max, caminos = 0, 0
    while True:
        padre = bfs(residual, fuente, sumidero)
        if sumidero not in padre:
            break                               # ya no quedan caminos aumentantes

        # cuello de botella del camino
        cuello, v = float("inf"), sumidero
        while v != fuente:
            cuello = min(cuello, residual[padre[v]][v])
            v = padre[v]

        # actualizar capacidades residuales
        v = sumidero
        while v != fuente:
            u = padre[v]
            residual[u][v] -= cuello
            residual[v][u] += cuello
            v = u

        flujo_max += cuello
        caminos += 1

    # Corte mínimo: calles que salen de lo alcanzable hacia lo no alcanzable
    cuellos = [{"origen": u, "destino": v, "capacidad": cap}
               for (u, v), cap in originales.items()
               if u in padre and v not in padre]
    return {"flujo_maximo": flujo_max,
            "caminos_aumentantes": caminos,
            "cuellos_de_botella": cuellos}


# Punto de entrada para la API
def cargar_datos(data_dir):
    nodos, calles = leer_calles(data_dir)
    return {"nodos": nodos, "calles": calles}


def resolver(datos, cargados=None):
    """{"algoritmo": "kruskal"}
       {"algoritmo": "edmonds_karp", "fuente": "1", "sumidero": "50"}"""
    algoritmo = datos.get("algoritmo", "kruskal")
    if algoritmo not in ("kruskal", "edmonds_karp"):
        raise ValueError("algoritmo debe ser 'kruskal' o 'edmonds_karp'")
    if algoritmo == "edmonds_karp" and not (datos.get("fuente") and datos.get("sumidero")):
        raise ValueError("edmonds_karp requiere 'fuente' y 'sumidero'")
    if cargados:
        nodos, calles = cargados["nodos"], cargados["calles"]
    else:
        nodos, calles = leer_calles()
    if algoritmo == "kruskal":
        return kruskal(nodos, calles)
    return edmonds_karp(nodos, calles, str(datos["fuente"]).strip(), str(datos["sumidero"]).strip())