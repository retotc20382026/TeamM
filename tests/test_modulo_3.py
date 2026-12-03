iimport app.modulos.modulo_3 as m3
from app.modulos.modulo_3 import kruskal


def calle(u, v, d):
    return {"origen": u, "destino": v, "distancia": d}


def _csv_temporales(tmp_path, monkeypatch):
    (tmp_path / "nodos.csv").write_text(
        "ID,Latitud,Longitud\n1,0,0\n2,0,0\n3,0,0\n4,0,0\n", encoding="utf-8")
    (tmp_path / "calles.csv").write_text(
        "Origen_ID,Destino_ID,Distancia_Metros,Es_Un_Sentido\n"
        "1,2,100,False\n2,3,200,False\n1,3,500,False\n3,4,300,False\n",
        encoding="utf-8")
    monkeypatch.setattr(m3, "DATA_DIR", str(tmp_path))


def test_kruskal_pequeno():
    calles = [calle("A", "B", 1), calle("B", "C", 2), calle("A", "C", 5), calle("C", "D", 3)]
    r = kruskal(["A", "B", "C", "D"], calles)
    assert r["costo_total"] == 6 and r["conexo"] and len(r["aristas"]) == 3


def test_kruskal_no_conexo():
    assert kruskal(["A", "B", "C"], [calle("A", "B", 1)])["conexo"] is False


def test_dataset_kruskal(tmp_path, monkeypatch):
    _csv_temporales(tmp_path, monkeypatch)
    nodos, calles = m3.leer_calles()
    r = kruskal(nodos, calles)
    assert r["conexo"] and len(r["aristas"]) == 3 and r["costo_total"] == 600.0


def test_resolver(tmp_path, monkeypatch):
    _csv_temporales(tmp_path, monkeypatch)
    assert m3.resolver({"algoritmo": "kruskal"})["costo_total"] == 600.0
