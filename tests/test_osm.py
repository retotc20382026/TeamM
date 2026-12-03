import importlib.util
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "scripts" / "descargar_osm.py"
spec = importlib.util.spec_from_file_location("descargar_osm", RUTA)
osm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(osm)


def nodo(i, lat, lon):
    return {"type": "node", "id": i, "lat": lat, "lon": lon}


def via(i, nodos, **tags):
    tags.setdefault("highway", "residential")
    return {"type": "way", "id": i, "nodes": nodos, "tags": tags}


def mapa_pequeno():
    nodos = [nodo(i, 19.40 + i * 0.001, -99.10 + (i % 3) * 0.001) for i in range(1, 13)]
    vias = [
        via(100, [1, 2, 3], name="Calle Uno"),
        via(101, [3, 4, 5], highway="primary", oneway="yes", name="Avenida Dos"),
        via(102, [5, 6], name="Calle Tres"),
        via(103, [2, 7], name="Calle Uno"),
        via(104, [6, 12, 1], oneway="yes", name="Calle Cuatro"),
        via(105, [8, 9], name="Isla"),
        via(106, [6, 10], oneway="yes", name="Sin salida"),
    ]
    return nodos + vias


def test_convertir_une_tramos_y_quita_lo_inalcanzable():
    r = osm.convertir(mapa_pequeno())
    assert len(r["nodos"]) == 6
    assert len(r["calles"]) == 6
    assert sum(1 for c in r["calles"] if c[3]) == 2
    assert r["descartados"] == 3
    assert r["nombres"]["Calle Uno"] == 3
    assert "Isla" not in r["nombres"]


def test_distancia_suma_los_nodos_intermedios():
    elementos = mapa_pequeno()
    coords = {e["id"]: (e["lat"], e["lon"]) for e in elementos if e["type"] == "node"}
    esperado = osm.haversine(*coords[3], *coords[4]) + osm.haversine(*coords[4], *coords[5])
    r = osm.convertir(elementos)
    distancias = [c[2] for c in r["calles"] if c[3] and c[4] == 2400]
    assert len(distancias) == 1
    assert abs(distancias[0] - esperado) < 0.1


def test_sentido_inverso():
    elementos = [nodo(1, 19.40, -99.10), nodo(2, 19.41, -99.10), nodo(3, 19.41, -99.11),
                 via(10, [1, 2], oneway="-1"),
                 via(11, [1, 3], oneway="yes"),
                 via(12, [3, 2], oneway="yes")]
    r = osm.convertir(elementos)
    assert {(c[0], c[1]) for c in r["calles"]} == {(2, 1), (1, 3), (3, 2)}
    assert all(c[3] for c in r["calles"])


def test_escribir_archivos(tmp_path):
    r = osm.convertir(mapa_pequeno())
    osm.escribir(tmp_path, r, 4, 1)
    for nombre in ["nodos.csv", "calles.csv", "calles_nombres.csv", "distancias_tsp.csv", "puntos_tsp.csv"]:
        assert (tmp_path / nombre).exists()
    cabecera = (tmp_path / "calles.csv").read_text(encoding="utf-8").splitlines()[0]
    assert cabecera == "Origen_ID,Destino_ID,Distancia_Metros,Es_Un_Sentido,Sentido,Capacidad"
    assert len((tmp_path / "distancias_tsp.csv").read_text(encoding="utf-8").splitlines()) == 4
