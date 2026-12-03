from app.modulos.modulo_3 import edmonds_karp, kruskal

NODOS = ["1", "2", "3", "4"]


def calle(origen, destino, distancia, capacidad):
    return {"origen": origen, "destino": destino, "distancia": distancia,
            "sentido": "1", "capacidad": capacidad}


CALLES = [calle("1", "2", 1, 10), calle("1", "3", 4, 5),
          calle("2", "3", 2, 15), calle("2", "4", 6, 5),
          calle("3", "4", 3, 10)]


def test_kruskal():
    r = kruskal(NODOS, CALLES)
    assert r["costo_total"] == 6
    assert len(r["aristas"]) == 3
    assert r["conexo"]


def test_edmonds_karp():
    r = edmonds_karp(NODOS, CALLES, "1", "4")
    assert r["flujo_maximo"] == 15
