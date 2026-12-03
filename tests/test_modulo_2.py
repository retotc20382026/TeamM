import pytest
from app.modulos.modulo_2 import dijkstra, ruta_dag, orden_topologico, resolver
import app.modulos.modulo_2 as m2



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


def test_resolver_con_csv(tmp_path, monkeypatch):
    (tmp_path / "nodos.csv").write_text(
        "ID,Latitud,Longitud\n1,0,0\n2,0,0\n3,0,0\n", encoding="utf-8")
    (tmp_path / "calles.csv").write_text(
        "Origen_ID,Destino_ID,Distancia_Metros,Es_Un_Sentido\n"
        "1,2,100,False\n2,3,200,False\n1,3,500,True\n", encoding="utf-8")
    monkeypatch.setattr(m2, "DATA_DIR", str(tmp_path))

    r = m2.resolver({"algoritmo": "dijkstra", "origen": "1", "destino": "3"})
    assert r["ruta"] == ["1", "2", "3"]
    assert r["costo"] == 300.0
