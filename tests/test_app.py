#responsable Marco

import pytest
from falcon import testing

from app.app import crear_app


@pytest.fixture
def datos(tmp_path):
    (tmp_path / "nodos.csv").write_text(
        "ID,Latitud,Longitud\n1,0,0\n2,0,0\n3,0,0\n4,0,0\n", encoding="utf-8")
    (tmp_path / "calles.csv").write_text(
        "Origen_ID,Destino_ID,Distancia_Metros,Es_Un_Sentido,Sentido,Capacidad\n"
        "1,2,100,False,2,10\n2,3,200,False,2,15\n1,3,500,True,1,5\n3,4,50,True,1,10\n",
        encoding="utf-8")
    (tmp_path / "calles_nombres.csv").write_text(
        "nombre,frecuencia\nZaragoza,50\nZapata,10\nJuarez,30\n", encoding="utf-8")
    (tmp_path / "traffic_logs.txt").write_text("VVRRVARBB\nRRVAR\n", encoding="utf-8")
    (tmp_path / "suministros.csv").write_text(
        "id,peso,valor\nagua,1,1\nbotiquin,3,4\ncomida,4,5\nmantas,5,7\n", encoding="utf-8")
    (tmp_path / "distancias_tsp.csv").write_text(
        "0,2,9,10\n1,0,6,4\n15,7,0,8\n6,3,12,0\n", encoding="utf-8")
    return tmp_path


@pytest.fixture
def cliente(datos):
    return testing.TestClient(crear_app(datos))


def test_health(cliente):
    r = cliente.simulate_get("/api/health")
    assert r.status_code == 200
    assert set(r.json["modulos"].values()) == {"ok"}


def test_autocompletar(cliente):
    r = cliente.simulate_get("/api/m1/autocompletar", params={"prefijo": "za", "k": 2})
    assert r.json["ok"]
    assert r.json["resultado"]["calles"] == ["Zaragoza", "Zapata"]
    assert "tiempo_ms" in r.json


def test_parametro_faltante_es_400(cliente):
    r = cliente.simulate_get("/api/m1/autocompletar")
    assert r.status_code == 400
    assert r.json["ok"] is False


def test_k_invalido_es_400(cliente):
    r = cliente.simulate_get("/api/m1/autocompletar", params={"prefijo": "za", "k": 99})
    assert r.status_code == 400


def test_patron(cliente):
    r = cliente.simulate_get("/api/m1/patron", params={"patron": "RRVAR"})
    assert r.json["resultado"]["total"] == 2
    assert r.json["resultado"]["primer_indice"] == 2


def test_dijkstra(cliente):
    r = cliente.simulate_get("/api/m2/dijkstra", params={"origen": 1, "destino": 3})
    assert r.json["resultado"]["ruta"] == ["1", "2", "3"]
    assert r.json["resultado"]["costo"] == 300.0


def test_dijkstra_nodo_inexistente(cliente):
    r = cliente.simulate_get("/api/m2/dijkstra", params={"origen": 1, "destino": 99})
    assert r.status_code == 400


def test_dag_critico(cliente):
    r = cliente.simulate_get("/api/m2/dag", params={"origen": 1, "modo": "critico"})
    assert r.status_code == 200
    assert r.json["resultado"]["ruta"][0] == "1"


def test_mst(cliente):
    r = cliente.simulate_get("/api/m3/mst")
    assert r.json["resultado"]["conexo"] is True
    assert r.json["resultado"]["costo_total"] == 350


def test_flujo(cliente):
    r = cliente.simulate_get("/api/m3/flujo", params={"fuente": 1, "sumidero": 4})
    assert r.json["resultado"]["flujo_maximo"] == 10


def test_mochila(cliente):
    r = cliente.simulate_get("/api/m4/mochila", params={"capacidad": 7})
    assert r.json["resultado"]["valor_maximo"] == 9


def test_mochila_capacidad_texto(cliente):
    r = cliente.simulate_get("/api/m4/mochila", params={"capacidad": "abc"})
    assert r.status_code == 400


def test_tsp(cliente):
    r = cliente.simulate_get("/api/m4/tsp")
    assert r.json["resultado"]["costo"] == 21
    assert "podadas" in r.json["resultado"]


def test_modulo_sin_datos_es_503(tmp_path, datos):
    (datos / "suministros.csv").unlink()
    cliente = testing.TestClient(crear_app(datos))
    assert cliente.simulate_get("/api/m4/tsp").status_code == 503
    assert cliente.simulate_get("/api/m1/patron", params={"patron": "R"}).status_code == 200


def test_ruta_inexistente(cliente):
    r = cliente.simulate_get("/api/nada")
    assert r.status_code == 404
    assert r.json["ok"] is False


def test_guarda_resultados(cliente, datos):
    cliente.simulate_get("/api/m4/tsp")
    contenido = (datos / "resultados.csv").read_text(encoding="utf-8")
    assert "/api/m4/tsp" in contenido


def test_mapa(cliente):
    r = cliente.simulate_get("/api/mapa")
    assert r.status_code == 200
    mapa = r.json["resultado"]
    assert set(mapa["nodos"]) == {"1", "2", "3", "4"}
    assert ["1", "3", True] in mapa["calles"]
    assert mapa["tsp"] == []


def test_mapa_con_puntos_tsp(datos):
    (datos / "puntos_tsp.csv").write_text("1\n2\n3\n4\n", encoding="utf-8")
    cliente = testing.TestClient(crear_app(datos))
    assert cliente.simulate_get("/api/mapa").json["resultado"]["tsp"] == ["1", "2", "3", "4"]