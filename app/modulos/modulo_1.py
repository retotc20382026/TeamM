# Módulo 1: Análisis de tráfico y búsqueda (Trie + KMP)
# Responsable: Core 2 - Jacqui
# Datos: data/traffic_logs.txt y data/calles_nombres.csv (nombre, frecuencia)
# calles.csv del reto no trae nombres, el catálogo sale de OpenStreetMap
#
# Para app.py:
#   datos = cargar(DATA_DIR)  ->  {"trie": ..., "log": ...}
#   datos["trie"].autocompletar(prefijo, k)
#   buscar_kmp(datos["log"], patron)
# Si algo viene mal se lanza ValueError (app.py lo regresa como 400)

import csv
import unicodedata
from pathlib import Path

K_MAX = 10          # cuantas calles guarda cada nodo del trie
MAX_INDICES = 100   # cuantos indices regresa KMP como maximo


def normalizar(texto):
    # pasa a minusculas y quita acentos, asi "Álvaro" y "alvaro" son lo mismo
    texto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def cargar(data_dir):
    data_dir = Path(data_dir)

    trie = Trie()
    with open(data_dir / "calles_nombres.csv", newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            nombre = (fila.get("nombre") or "").strip()
            if nombre:
                trie.insertar(nombre, int(fila.get("frecuencia") or 0))

    # el log se deja como una sola cadena sin espacios ni saltos de linea
    # TODO: revisar con Zeus el formato real de traffic_logs.txt
    with open(data_dir / "traffic_logs.txt", encoding="utf-8") as f:
        log = "".join(f.read().split())

    return {"trie": trie, "log": log}


# ---------- Trie ----------

class NodoTrie:
    def __init__(self):
        self.hijos = {}  # letra -> NodoTrie
        self.top = []    # mejores K_MAX calles que pasan por aqui, como (frecuencia, nombre)


class Trie:
    # insertar: O(L * K log K)
    # autocompletar: O(L + k), con K fijo queda O(L)
    # espacio: O(total de caracteres * K)

    def __init__(self):
        self.raiz = NodoTrie()

    def insertar(self, nombre, frecuencia):
        # suponemos que cada calle viene una sola vez en el catalogo
        if frecuencia < 0:
            raise ValueError("la frecuencia no puede ser negativa")
        nodo = self.raiz
        for letra in normalizar(nombre):
            if letra not in nodo.hijos:
                nodo.hijos[letra] = NodoTrie()
            nodo = nodo.hijos[letra]
            nodo.top.append((frecuencia, nombre))
            # primero las mas buscadas, si empatan por orden alfabetico
            nodo.top.sort(key=lambda t: (-t[0], t[1]))
            nodo.top = nodo.top[:K_MAX]

    def autocompletar(self, prefijo, k=5):
        if not isinstance(k, int) or k < 1 or k > K_MAX:
            raise ValueError(f"k tiene que estar entre 1 y {K_MAX}")
        prefijo = normalizar(prefijo or "")
        if prefijo == "":
            raise ValueError("falta el prefijo")

        nodo = self.raiz
        for letra in prefijo:
            if letra not in nodo.hijos:
                return []
            nodo = nodo.hijos[letra]
        return [nombre for _, nombre in nodo.top[:k]]


# ---------- KMP ----------

def construir_lps(patron):
    # lps[i] = prefijo propio mas largo que tambien es sufijo de patron[0..i]
    m = len(patron)
    lps = [0] * m
    largo = 0
    i = 1
    while i < m:
        if patron[i] == patron[largo]:
            largo += 1
            lps[i] = largo
            i += 1
        elif largo > 0:
            largo = lps[largo - 1]
        else:
            lps[i] = 0
            i += 1
    return lps


def buscar_kmp(texto, patron):
    # tiempo O(n + m)
    # espacio O(m), solo se guardan los primeros MAX_INDICES indices
    if not patron:
        raise ValueError("el patron esta vacio")

    n, m = len(texto), len(patron)
    lps = construir_lps(patron)
    indices = []
    total = 0
    i = j = 0
    while i < n:
        if texto[i] == patron[j]:
            i += 1
            j += 1
            if j == m:
                total += 1
                if len(indices) < MAX_INDICES:
                    indices.append(i - m)
                j = lps[j - 1]  # asi tambien cuenta las que se traslapan
        elif j > 0:
            j = lps[j - 1]
        else:
            i += 1

    primer = indices[0] if indices else -1
    return {"primer_indice": primer, "total": total, "indices": indices}
