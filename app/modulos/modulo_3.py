# Módulo 3:   Evacuación (Kruskal + Union-Find (Disjoint-Set))
# Responsable: Core 1
# Datos: data/nodos.csv y data/calles.csv
import csv
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")



# 1. Cargar nodos y calles desde el CSV 

def leer_calles():
    with open(os.path.join(DATA_DIR, "nodos.csv"), encoding="utf-8-sig", newline="") as f:
        nodos = [fila["ID"].strip() for fila in csv.DictReader(f)]

    calles = []
    with open(os.path.join(DATA_DIR, "calles.csv"), encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            calles.append({"origen": fila["Origen_ID"].strip(),
                           "destino": fila["Destino_ID"].strip(),
                           "distancia": float(fila["Distancia_Metros"])})
    return nodos, calles



#  Union-Find (Disjoint-Set)  -Espacio O(V)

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



#  Kruskal  
#Tiempo O(E log E) por ordenar, Espacio O(V + E)
 
def kruskal(nodos, calles):
    uf = UnionFind(nodos)
    elegidas, total = [], 0
    for c in sorted(calles, key=lambda c: c["distancia"]):   # de la más barata a la más cara
        if uf.union(c["origen"], c["destino"]):              # si no forma ciclo, se instala
            elegidas.append(c)
            total += c["distancia"]
    conexo = len(elegidas) == len(nodos) - 1                  # un árbol tiene V-1 aristas
    return {"aristas": elegidas, "costo_total": total, "conexo": conexo}



#  Punto de entrada para la API
def resolver(datos):
    """{"algoritmo": "kruskal"}"""
    if datos.get("algoritmo", "kruskal") != "kruskal":
        raise ValueError("algoritmo debe ser 'kruskal'")
    nodos, calles = leer_calles()
    return kruskal(nodos, calles)
