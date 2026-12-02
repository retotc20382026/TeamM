import itertools
import random

import pytest

from app.modulos.modulo_4 import cargar, mochila, tsp


def s(id_, peso, valor):
    return {"id": id_, "peso": peso, "valor": valor}


# ---------- Mochila ----------

def test_mochila_caso_clasico():
    suministros = [s("agua", 1, 1), s("botiquin", 3, 4), s("comida", 4, 5), s("mantas", 5, 7)]
    r = mochila(suministros, 7)
    assert r["valor_maximo"] == 9
    assert sorted(r["elegidos"]) == ["botiquin", "comida"]
    assert r["peso_usado"] == 7


def test_mochila_capacidad_cero():
    r = mochila([s("a", 1, 10)], 0)
    assert r == {"valor_maximo": 0, "peso_usado": 0, "elegidos": []}


def test_mochila_ningun_objeto_cabe():
    r = mochila([s("a", 10, 5), s("b", 20, 8)], 5)
    assert r["valor_maximo"] == 0
    assert r["elegidos"] == []


def test_mochila_sin_suministros():
    assert mochila([], 10)["valor_maximo"] == 0


@pytest.mark.parametrize("W", [-1, 2.5, "10"])
def test_mochila_capacidad_invalida(W):
    with pytest.raises(ValueError):
        mochila([s("a", 1, 1)], W)


def test_mochila_rechaza_tablas_enormes():
    with pytest.raises(ValueError):
        mochila([s("a", 1, 1)] * 1000, 100_000)


def test_mochila_coincide_con_fuerza_bruta():
    rnd = random.Random(7)
    for _ in range(30):
        n = rnd.randint(1, 8)
        items = [s(str(i), rnd.randint(1, 10), rnd.randint(0, 20)) for i in range(n)]
        W = rnd.randint(0, 30)
        mejor = 0
        for k in range(n + 1):
            for combo in itertools.combinations(items, k):
                if sum(x["peso"] for x in combo) <= W:
                    mejor = max(mejor, sum(x["valor"] for x in combo))
        r = mochila(items, W)
        assert r["valor_maximo"] == mejor
        elegidos = [x for x in items if x["id"] in r["elegidos"]]
        assert sum(x["peso"] for x in elegidos) == r["peso_usado"] <= W
        assert sum(x["valor"] for x in elegidos) == mejor


# ---------- TSP ----------

def costo_ruta(matriz, ruta):
    return sum(matriz[a][b] for a, b in zip(ruta, ruta[1:]))


def fuerza_bruta(matriz):
    n = len(matriz)
    return min(costo_ruta(matriz, [0, *p, 0]) for p in itertools.permutations(range(1, n)))


def test_tsp_4_nodos_resuelto_a_mano():
    # a mano: la mejor es 0-1-3-2-0 = 10 + 25 + 30 + 15 = 80
    matriz = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    r = tsp(matriz)
    assert r["costo"] == 80
    assert r["ruta"][0] == r["ruta"][-1] == 0
    assert sorted(r["ruta"][:-1]) == [0, 1, 2, 3]
    assert costo_ruta(matriz, r["ruta"]) == 80


def test_tsp_coincide_con_fuerza_bruta_y_poda():
    rnd = random.Random(11)
    for n in range(3, 9):
        matriz = [[0 if i == j else rnd.randint(1, 100) for j in range(n)] for i in range(n)]
        r = tsp(matriz)
        assert r["costo"] == fuerza_bruta(matriz)
        assert costo_ruta(matriz, r["ruta"]) == r["costo"]
        assert sorted(r["ruta"][:-1]) == list(range(n))


def test_tsp_poda_ramas_con_15_nodos():
    rnd = random.Random(3)
    n = 15
    matriz = [[0 if i == j else rnd.randint(1, 100) for j in range(n)] for i in range(n)]
    r = tsp(matriz)
    assert r["podadas"] > 0
    assert len(r["ruta"]) == n + 1


@pytest.mark.parametrize("matriz", [
    [[0]],                          # muy pequeña
    [[0, 1], [1, 0, 3]],            # no cuadrada
    [[0, -1], [1, 0]],              # distancia negativa
    [[0] * 16 for _ in range(16)],  # más de 15 nodos
])
def test_tsp_matriz_invalida(matriz):
    with pytest.raises(ValueError):
        tsp(matriz)


# ---------- Carga ----------

def test_cargar_lee_archivos(tmp_path):
    (tmp_path / "suministros.csv").write_text("id,peso,valor\nagua,2,3\nmantas,3,4\n", encoding="utf-8")
    (tmp_path / "distancias_tsp.csv").write_text("0,2,9\n1,0,6\n15,7,0\n", encoding="utf-8")

    datos = cargar(tmp_path)
    assert datos["suministros"][1] == {"id": "mantas", "peso": 3, "valor": 4}
    assert datos["matriz"][2] == [15.0, 7.0, 0.0]


def test_cargar_rechaza_pesos_negativos(tmp_path):
    (tmp_path / "suministros.csv").write_text("id,peso,valor\nagua,-2,3\n", encoding="utf-8")
    (tmp_path / "distancias_tsp.csv").write_text("0,1\n1,0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        cargar(tmp_path)
