import argparse
import csv
import json
import math
import random
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

SERVIDORES = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

ZONAS = {
    "demo": (19.415, -99.175, 19.445, -99.140),
    "grande": (19.370, -99.210, 19.480, -99.090),
}

CAPACIDAD = {
    "motorway": 4000, "trunk": 3000, "primary": 2400, "secondary": 1800,
    "tertiary": 1200, "unclassified": 800, "residential": 600, "living_street": 300,
    "motorway_link": 1500, "trunk_link": 1500, "primary_link": 1200,
    "secondary_link": 1000, "tertiary_link": 800,
}

SENTIDO_UNICO = {"yes", "true", "1"}
SENTIDO_INVERSO = {"-1", "reverse"}


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def descargar(bbox, servidores=SERVIDORES):
    s, w, n, e = bbox
    tipos = "|".join(CAPACIDAD)
    consulta = (f'[out:json][timeout:300][maxsize:1073741824];'
                f'way["highway"~"^({tipos})$"]({s},{w},{n},{e});out body;>;out skel qt;')
    cuerpo = urllib.parse.urlencode({"data": consulta}).encode()
    for url in servidores:
        print(f"Descargando de {url} (puede tardar varios minutos)")
        peticion = urllib.request.Request(url, data=cuerpo, headers={"User-Agent": "UrbanOS-proyecto-escolar/1.0"})
        try:
            with urllib.request.urlopen(peticion, timeout=600) as r:
                return json.load(r)
        except Exception as error:
            print(f"Fallo con ese servidor: {error}")
            time.sleep(2)
    raise SystemExit("No se pudo descargar de ningun servidor Overpass. Intente mas tarde o con una zona mas chica.")


def sentido_de(tags):
    valor = str(tags.get("oneway", "")).lower()
    if valor in SENTIDO_UNICO:
        return 1
    if valor in SENTIDO_INVERSO:
        return -1
    if valor == "no":
        return 0
    if tags.get("junction") == "roundabout" or tags.get("highway") in ("motorway", "motorway_link"):
        return 1
    return 0


def segmentar(elementos):
    coords = {}
    vias = []
    for e in elementos:
        if e["type"] == "node":
            coords[e["id"]] = (e["lat"], e["lon"])
        elif e["type"] == "way" and e.get("tags", {}).get("highway") in CAPACIDAD:
            vias.append(e)

    usos = Counter()
    for v in vias:
        usos.update(n for n in v["nodes"] if n in coords)

    segmentos = []
    for v in vias:
        nodos = [n for n in v["nodes"] if n in coords]
        if len(nodos) < 2:
            continue
        tags = v["tags"]
        capacidad = CAPACIDAD[tags["highway"]]
        sentido = sentido_de(tags)
        nombre = (tags.get("name") or "").strip()
        inicio = nodos[0]
        acumulado = 0.0
        for anterior, actual in zip(nodos, nodos[1:]):
            acumulado += haversine(*coords[anterior], *coords[actual])
            if usos[actual] >= 2 or actual == nodos[-1]:
                if actual != inicio:
                    a, b = (actual, inicio) if sentido == -1 else (inicio, actual)
                    segmentos.append((a, b, max(acumulado, 0.1), sentido != 0, capacidad, nombre))
                inicio = actual
                acumulado = 0.0
    return coords, segmentos


def componente_fuerte(n, adyacencia, inversa):
    visto = [False] * n
    orden = []
    for s in range(n):
        if visto[s]:
            continue
        visto[s] = True
        pila = [(s, 0)]
        while pila:
            u, i = pila.pop()
            if i < len(adyacencia[u]):
                pila.append((u, i + 1))
                v = adyacencia[u][i]
                if not visto[v]:
                    visto[v] = True
                    pila.append((v, 0))
            else:
                orden.append(u)

    comp = [-1] * n
    tamanos = []
    for s in reversed(orden):
        if comp[s] != -1:
            continue
        c = len(tamanos)
        comp[s] = c
        cuenta = 1
        pila = [s]
        while pila:
            u = pila.pop()
            for v in inversa[u]:
                if comp[v] == -1:
                    comp[v] = c
                    cuenta += 1
                    pila.append(v)
        tamanos.append(cuenta)
    mejor = max(range(len(tamanos)), key=tamanos.__getitem__)
    return [c == mejor for c in comp]


def convertir(elementos):
    coords, segmentos = segmentar(elementos)
    ids = sorted({x for s in segmentos for x in s[:2]})
    indice = {osm: i for i, osm in enumerate(ids)}
    n = len(ids)
    ady = [[] for _ in range(n)]
    inv = [[] for _ in range(n)]
    for a, b, _, un_sentido, _, _ in segmentos:
        i, j = indice[a], indice[b]
        ady[i].append(j)
        inv[j].append(i)
        if not un_sentido:
            ady[j].append(i)
            inv[i].append(j)

    if n == 0:
        raise SystemExit("La zona no tiene calles conducibles.")
    queda = componente_fuerte(n, ady, inv)
    nuevo = {}
    for i, osm in enumerate(ids):
        if queda[i]:
            nuevo[osm] = len(nuevo) + 1

    nodos = [(nuevo[osm], *coords[osm]) for osm in ids if osm in nuevo]
    calles = []
    nombres = Counter()
    for a, b, dist, un_sentido, cap, nombre in segmentos:
        if a in nuevo and b in nuevo:
            calles.append((nuevo[a], nuevo[b], round(dist, 1), un_sentido, cap))
            if nombre:
                nombres[nombre] += 1
    return {"nodos": nodos, "calles": calles, "nombres": nombres,
            "descartados": n - len(nodos)}


def escribir(destino, datos, cantidad_tsp, semilla):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    with open(destino / "nodos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Latitud", "Longitud"])
        for i, lat, lon in datos["nodos"]:
            w.writerow([i, round(lat, 6), round(lon, 6)])
    with open(destino / "calles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Origen_ID", "Destino_ID", "Distancia_Metros", "Es_Un_Sentido", "Sentido", "Capacidad"])
        for o, d, dist, un, cap in datos["calles"]:
            w.writerow([o, d, dist, "True" if un else "False", "1" if un else "2", cap])
    with open(destino / "calles_nombres.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nombre", "frecuencia"])
        for nombre, frecuencia in datos["nombres"].most_common():
            w.writerow([nombre, frecuencia])

    rng = random.Random(semilla)
    pos = {i: (lat, lon) for i, lat, lon in datos["nodos"]}
    elegidos = rng.sample(sorted(pos), min(cantidad_tsp, len(pos)))
    (destino / "puntos_tsp.csv").write_text("\n".join(map(str, elegidos)) + "\n", encoding="utf-8")
    with open(destino / "distancias_tsp.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for i in elegidos:
            w.writerow([0 if i == j else round(haversine(*pos[i], *pos[j]) * 1.2, 1) for j in elegidos])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zona", choices=sorted(ZONAS), default="demo")
    ap.add_argument("--bbox", type=float, nargs=4, metavar=("SUR", "OESTE", "NORTE", "ESTE"))
    ap.add_argument("--tsp", type=int, default=12)
    ap.add_argument("--semilla", type=int, default=42)
    ap.add_argument("--crudo", help="archivo JSON donde guardar o reutilizar la descarga")
    ap.add_argument("--salida", default=str(Path(__file__).resolve().parent.parent / "data"))
    args = ap.parse_args()

    bbox = tuple(args.bbox) if args.bbox else ZONAS[args.zona]
    crudo = Path(args.crudo) if args.crudo else None
    if crudo and crudo.exists():
        print(f"Usando la descarga guardada en {crudo}")
        respuesta = json.loads(crudo.read_text(encoding="utf-8"))
    else:
        respuesta = descargar(bbox)
        if crudo:
            crudo.write_text(json.dumps(respuesta), encoding="utf-8")

    inicio = time.perf_counter()
    datos = convertir(respuesta["elements"])
    escribir(args.salida, datos, args.tsp, args.semilla)
    print(f"{len(datos['nodos'])} cruces, {len(datos['calles'])} calles, "
          f"{len(datos['nombres'])} nombres de calle ({datos['descartados']} cruces descartados por no ser alcanzables)")
    print(f"Archivos escritos en {args.salida} en {time.perf_counter() - inicio:.1f} s")


if __name__ == "__main__":
    sys.exit(main())
