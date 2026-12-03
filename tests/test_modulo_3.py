import pytest
from app.modulos.modulo_3 import kruskal, leer_calles, resolver


def calle(u, v, d):
    return {"origen": u, "destino": v, "distancia": d}


def test_kruskal_pequeno():
    calles = [calle("A", "B", 1), calle("B", "C", 2), calle("A", "C", 5), calle("C", "D", 3)]
    r = kruskal(["A", "B", "C", "D"], calles)
    assert r["costo_total"] == 6 and r["conexo"] and len(r["aristas"]) == 3

def test_kruskal_no_conexo():
    assert kruskal(["A", "B", "C"], [calle("A", "B", 1)])["conexo"] is False

def test_dataset_kruskal():
    nodos, calles = leer_calles()
    r = kruskal(nodos, calles)
    assert r["conexo"] and len(r["aristas"]) == 14 and r["costo_total"] == 11550.0

def test_resolver():
    assert resolver({"algoritmo": "kruskal"})["costo_total"] == 11550.0
