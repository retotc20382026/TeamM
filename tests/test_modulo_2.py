import pytest
from app.modulos.modulo_2 import dijkstra, ruta_dag, orden_topologico, resolver



def test_dijkstra_camino_corto():
    g = {"A": [("B", 1), ("C", 4)], "B": [("C", 2)], "C": []}
    r = dijkstra(g, "A", "C")
    assert r["ruta"] == ["A", "B", "C"]
    assert r["costo"] == 3


def test_dijkstra_inalcanzable():
    g = {"A": [], "B": []}
    assert dijkstra(g, "A", "B") == {"ruta": [], "costo": None}


def test_dag_critico():
    g = {"1": [("2", 3), ("3", 2)], "2": [("4", 4)], "3": [("4", 6)], "4": []}
    r = ruta_dag(g, "1", "critico")
    assert r["ruta"] == ["1", "3", "4"]
    assert r["costo"] == 8


def test_ciclo_lanza_error():
    with pytest.raises(ValueError):
        orden_topologico({"A": [("B", 1)], "B": [("A", 1)]})


def test_resolver_con_csv():  # requiere nodos.csv y calles.csv en data/
    r = resolver({"algoritmo": "dijkstra", "origen": "1", "destino": "9"})
    assert r["ruta"] == ["1", "2", "4", "14", "9"]
    assert r["costo"] == 2800.0
