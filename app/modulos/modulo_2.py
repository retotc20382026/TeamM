# Módulo 2: Ruteo de emergencias (Dijkstra, Floyd-Warshall, DAG)
# Responsable: Core 1 - Natalia
# Datos: data/nodos.csv (ID, Latitud, Longitud)
#        data/calles.csv (Origen_ID, Destino_ID, Distancia, Sentido)

import csv
import os

INF = float("inf")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")

#  MIN-HEAP (cola de prioridad)

class MinHeap:
    """
        push : O(log n) -> sube como máximo la altura del árbol (log n).
        pop  : O(log n) -> baja como máximo la altura del árbol (log n).
    """

    def __init__(self):
        self.a = []

    def __len__(self):
        return len(self.a)

    def push(self, item):
        a = self.a
        a.append(item)                        # se inserta al final
        i = len(a) - 1
        while i > 0:                          # sift-up: sube mientras sea menor que su padre
            padre = (i - 1) // 2
            if a[i] < a[padre]:
                a[i], a[padre] = a[padre], a[i]
                i = padre
            else:
                break

    def pop(self):
        a = self.a
        menor = a[0]                          # la raíz es el mínimo
        ultimo = a.pop()                      # se saca la última hoja
        if a:
            a[0] = ultimo                     # y se coloca en la raíz
            i, n = 0, len(a)
            while True:                       # sift-down: baja hacia el menor de sus hijos
                izq, der, m = 2 * i + 1, 2 * i + 2, i
                if izq < n and a[izq] < a[m]:
                    m = izq
                if der < n and a[der] < a[m]:
                    m = der
                if m == i:
                    break
                a[i], a[m] = a[m], a[i]
                i = m
        return menor

# COLA FIFO

class Cola:

    def __init__(self, iniciales=()):
        self.a = list(iniciales)
        self.cabeza = 0

    def __len__(self):
        return len(self.a) - self.cabeza

    def push(self, x):
        self.a.append(x)

    def pop(self):
        x = self.a[self.cabeza]
        self.cabeza += 1
        return x

# 1. CARGA DEL GRAFO

def cargar(archivo="calles.csv", forzar_un_sentido=False, data_dir=None):
    """

        Tiempo : O(V + E), se lee cada nodo una vez y cada arista una vez.
        Espacio: O(V + E) , lista de adyacencia.
  
    """
    grafo = {}
    with open(os.path.join(data_dir or DATA_DIR, "nodos.csv"), encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            grafo[fila["ID"].strip()] = []

    with open(os.path.join(data_dir or DATA_DIR, archivo), encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            u = fila["Origen_ID"].strip()
            v = fila["Destino_ID"].strip()
            costo = float(fila["Distancia_Metros"])
            grafo[u].append((v, costo))
            es_un_sentido = fila["Es_Un_Sentido"].strip().lower() == "true"
            if not es_un_sentido and not forzar_un_sentido:
                grafo[v].append((u, costo))          # doble sentido: agrega la vuelta
    return grafo

def cargar_dag(archivo="calles.csv", data_dir=None):
    
    grafo = {}
    with open(os.path.join(data_dir or DATA_DIR, "nodos.csv"), encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            grafo[fila["ID"].strip()] = []

    mejor = {}                                   # (menor, mayor) -> distancia mínima
    with open(os.path.join(data_dir or DATA_DIR, archivo), encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            u = fila["Origen_ID"].strip()
            v = fila["Destino_ID"].strip()
            costo = float(fila["Distancia_Metros"])
            a, b = (u, v) if int(u) < int(v) else (v, u)
            if (a, b) not in mejor or costo < mejor[(a, b)]:
                mejor[(a, b)] = costo
    for (a, b), costo in mejor.items():
        grafo[a].append((b, costo))
    return grafo


def validar(grafo, *nodos):
    """Verifica que los nodos existan en el grafo. Tiempo O(1) por nodo, Espacio O(1)."""
    for n in nodos:
        if n not in grafo:
            raise ValueError(f"nodo inexistente: {n}")

# 2. DIJKSTRA CON MIN-HEAP

def dijkstra(grafo, origen, destino):
    """
    Complejidad:
        Tiempo : O((V + E) log V)
        Espacio: O(V + E)
        Solo es correcto con pesos no negativos (distancias y tiempos).
    """
    validar(grafo, origen, destino)
    dist = {n: INF for n in grafo}      # mejor costo conocido a cada nodo
    dist[origen] = 0
    previo = {}                         # de qué nodo se llegó a cada nodo (para reconstruir)
    heap = MinHeap()
    heap.push((0, origen))

    while len(heap):
        d, u = heap.pop()               # nodo pendiente con menor costo
        if d > dist[u]:                 # entrada vieja: ya se encontró un costo mejor
            continue
        if u == destino:                # el destino ya es definitivo, no hace falta seguir
            break
        for v, peso in grafo[u]:
            if d + peso < dist[v]:      # relajación: ¿pasar por u mejora el costo a v?
                dist[v] = d + peso
                previo[v] = u
                heap.push((dist[v], v))

    if dist[destino] == INF:
        return {"ruta": [], "costo": None}      # destino inalcanzable
    return {"ruta": reconstruir(previo, origen, destino), "costo": dist[destino]}

def reconstruir(previo, origen, destino):
    """
    Tiempo O(V) en el peor caso, Espacio O(V).
    """
    ruta = [destino]
    while ruta[-1] != origen:
        ruta.append(previo[ruta[-1]])
    ruta.reverse()
    return ruta

# 3. RUTEO EN DAG
def orden_topologico(grafo):
    """
    Algoritmo de Kahn.
    Complejidad:
        Tiempo : O(V + E), cada nodo entra y sale una vez; cada arista se recorre una vez.
        Espacio: O(V) para grados, cola y lista de orden (más el grafo O(V + E)).
    """
    entrada = {n: 0 for n in grafo}     # cuántas aristas llegan a cada nodo
    for u in grafo:
        for v, _ in grafo[u]:
            entrada[v] += 1

    cola = Cola(n for n in grafo if entrada[n] == 0)    # nodos sin dependencias
    orden = []
    while len(cola):
        u = cola.pop()
        orden.append(u)
        for v, _ in grafo[u]:
            entrada[v] -= 1
            if entrada[v] == 0:
                cola.push(v)

    if len(orden) < len(grafo):         # sobraron nodos: hay un ciclo
        raise ValueError("el grafo tiene ciclos")
    return orden


def ruta_dag(grafo, origen, modo="min", destino=None):
    validar(grafo, origen)
    if modo not in ("min", "critico"):
        raise ValueError("modo debe ser 'min' o 'critico'")
    orden = orden_topologico(grafo)

    inicio = INF if modo == "min" else -INF     # valor "sin alcanzar" según el modo
    dist = {n: inicio for n in grafo}
    dist[origen] = 0
    previo = {}

    for u in orden:                     # en orden topológico: una sola pasada
        if dist[u] == inicio:           # nodo al que no se llega desde el origen
            continue
        for v, peso in grafo[u]:
            nuevo = dist[u] + peso
            if (modo == "min" and nuevo < dist[v]) or (modo == "critico" and nuevo > dist[v]):
                dist[v] = nuevo
                previo[v] = u

    costos = {n: d for n, d in dist.items() if d != inicio}     # solo nodos alcanzables
    if destino is None:
        if modo == "min":
            raise ValueError("en modo 'min' se requiere destino")
        destino = max(costos, key=costos.get)   # el nodo más lejano = fin del camino crítico
    validar(grafo, destino)
    if destino not in costos:
        return {"orden_topologico": orden, "ruta": [], "costo": None}
    return {"orden_topologico": orden, "ruta": reconstruir(previo, origen, destino),
            "costo": costos[destino]}

# 4. PUNTO DE ENTRADA PARA LA API

def cargar_datos(data_dir):
    return {"grafo": cargar("calles.csv", data_dir=data_dir),
            "dag": cargar_dag("calles.csv", data_dir=data_dir)}


def resolver(datos, cargados=None):
    alg = datos["algoritmo"]
    origen = str(datos["origen"])
    destino = datos.get("destino")
    destino = None if destino is None else str(destino)

    if alg == "dijkstra":
        grafo = cargados["grafo"] if cargados else cargar("calles.csv")
        return dijkstra(grafo, origen, destino)
    if alg == "dag":
        grafo = cargados["dag"] if cargados else cargar_dag("calles.csv")
        return ruta_dag(grafo, origen, datos.get("modo", "min"), destino)
    raise ValueError("algoritmo debe ser 'dijkstra' o 'dag'")