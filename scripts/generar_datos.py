#responsable Marco

import argparse
import csv
import math
import random
from collections import deque
from pathlib import Path

CENTRO_LAT = 19.4326
CENTRO_LON = -99.1332
PASO_LAT = 0.0085
PASO_LON = 0.0090

NOMBRES = [
    ("Avenida Insurgentes Sur", 980), ("Avenida Insurgentes Norte", 940),
    ("Paseo de la Reforma", 1000), ("Eje Central Lazaro Cardenas", 900),
    ("Avenida Universidad", 700), ("Anillo Periferico", 960),
    ("Calzada de Tlalpan", 880), ("Avenida Revolucion", 640),
    ("Viaducto Miguel Aleman", 830), ("Circuito Interior", 790),
    ("Avenida Chapultepec", 610), ("Calzada Ignacio Zaragoza", 850),
    ("Zaragoza", 300), ("Zaragoza Poniente", 120), ("Zaragoza Oriente", 90),
    ("Avenida Juarez", 720), ("Avenida Hidalgo", 400), ("Calle Madero", 520),
    ("Avenida 5 de Mayo", 560), ("Avenida Patriotismo", 580),
    ("Avenida Constituyentes", 600), ("Rio Churubusco", 740),
    ("Calzada de Taxquena", 420), ("Avenida Observatorio", 380),
    ("Avenida Cuauhtemoc", 660), ("Avenida Coyoacan", 630),
    ("Avenida Division del Norte", 540), ("Calzada Mexico-Tacuba", 500),
    ("Calzada de los Misterios", 350), ("Calzada Vallejo", 470),
    ("Avenida Oceania", 330), ("Avenida Texcoco", 260),
    ("Avenida Rio Consulado", 690), ("Avenida Rio Mixcoac", 410),
    ("Avenida San Antonio", 280), ("Avenida Barranca del Muerto", 450),
    ("Avenida Xola", 360), ("Avenida Universidad Poniente", 110),
    ("Avenida Municipio Libre", 240), ("Avenida Politecnico Nacional", 500),
    ("Avenida Montevideo", 200), ("Avenida Lomas Verdes", 310),
    ("Avenida Toluca", 190), ("Avenida Centenario", 270),
    ("Avenida Cuitlahuac", 430), ("Avenida Azcapotzalco", 220),
    ("Avenida Eduardo Molina", 460), ("Avenida Ermita Iztapalapa", 570),
    ("Calzada Zaragoza Sur", 100), ("Avenida Canal de Miramontes", 340),
    ("Avenida Aztecas", 150), ("Avenida Miguel Angel de Quevedo", 390),
    ("Avenida Rio Becerra", 130), ("Avenida Jalisco", 170),
    ("Avenida Tlahuac", 480), ("Avenida Hidalgo Poniente", 80),
    ("Avenida Vasco de Quiroga", 370), ("Avenida Santa Fe", 560),
    ("Avenida Tamaulipas", 140), ("Avenida Sonora", 160),
    ("Avenida Veracruz", 125), ("Avenida Yucatan", 95),
    ("Avenida Nuevo Leon", 105), ("Avenida Michoacan", 85),
    ("Avenida Monterrey", 135), ("Avenida Guadalajara", 75),
    ("Calle Dr Lavista", 55), ("Calle Dr Vertiz", 65),
    ("Calle Amsterdam", 115), ("Calle Orizaba", 70),
    ("Calle Durango", 60), ("Calle Puebla", 50), ("Calle Colima", 45),
    ("Calle Tonala", 52), ("Calle Medellin", 48), ("Calle Chihuahua", 42),
]

SUMINISTROS = [
    ("agua_potable", 25, 90), ("botiquin_primeros_auxilios", 8, 95),
    ("alimentos_no_perecederos", 20, 70), ("mantas_termicas", 6, 40),
    ("generador_electrico", 45, 85), ("lamparas_led", 4, 35),
    ("radios_comunicacion", 3, 60), ("camillas_plegables", 12, 55),
    ("extintores", 10, 50), ("herramientas_rescate", 30, 80),
    ("tiendas_de_campana", 22, 45), ("cuerdas_y_arneses", 9, 65),
    ("cascos_y_guantes", 7, 58), ("medicamentos", 5, 88),
    ("tanques_de_oxigeno", 18, 92), ("kit_de_higiene", 6, 30),
    ("pilas_y_baterias", 2, 25), ("bolsas_de_arena", 28, 20),
    ("lonas_impermeables", 11, 32), ("desfibriladores", 5, 98),
]


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def generar_grafo(lado, rng):
    nodos = {}
    for f in range(lado):
        for c in range(lado):
            idn = f * lado + c + 1
            lat = CENTRO_LAT + (lado / 2 - f) * PASO_LAT + rng.uniform(-0.0012, 0.0012)
            lon = CENTRO_LON + (c - lado / 2) * PASO_LON + rng.uniform(-0.0012, 0.0012)
            nodos[idn] = (round(lat, 6), round(lon, 6))

    calles = []

    def agregar(a, b, un_sentido, avenida):
        dist = haversine(*nodos[a], *nodos[b]) * rng.uniform(1.1, 1.3)
        cap = rng.randrange(1800, 2600, 100) if avenida else rng.randrange(500, 1100, 50)
        calles.append((a, b, round(dist, 1), un_sentido, cap))

    for f in range(lado):
        for c in range(lado):
            a = f * lado + c + 1
            if c + 1 < lado:
                b = a + 1
                borde = f in (0, lado - 1)
                if not borde and f % 4 == 1:
                    agregar(a, b, True, False)
                elif not borde and f % 4 == 3:
                    agregar(b, a, True, False)
                else:
                    agregar(a, b, False, True)
            if f + 1 < lado:
                b = a + lado
                borde = c in (0, lado - 1)
                if not borde and c % 4 == 1:
                    agregar(a, b, True, False)
                elif not borde and c % 4 == 3:
                    agregar(b, a, True, False)
                else:
                    agregar(a, b, False, True)
    return nodos, calles


def fuertemente_conexo(nodos, calles):
    def alcanza(pares):
        ady = {n: [] for n in nodos}
        for u, v in pares:
            ady[u].append(v)
        visto = {1}
        cola = deque([1])
        while cola:
            u = cola.popleft()
            for v in ady[u]:
                if v not in visto:
                    visto.add(v)
                    cola.append(v)
        return len(visto) == len(nodos)

    directas, inversas = [], []
    for a, b, _, un_sentido, _ in calles:
        directas.append((a, b))
        inversas.append((b, a))
        if not un_sentido:
            directas.append((b, a))
            inversas.append((a, b))
    return alcanza(directas) and alcanza(inversas)


def escribir_grafo(destino, nodos, calles):
    with open(destino / "nodos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Latitud", "Longitud"])
        for idn, (lat, lon) in nodos.items():
            w.writerow([idn, lat, lon])
    with open(destino / "calles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Origen_ID", "Destino_ID", "Distancia_Metros", "Es_Un_Sentido", "Sentido", "Capacidad"])
        for a, b, dist, un_sentido, cap in calles:
            w.writerow([a, b, dist, "True" if un_sentido else "False", "1" if un_sentido else "2", cap])


def escribir_nombres(destino):
    with open(destino / "calles_nombres.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nombre", "frecuencia"])
        w.writerows(NOMBRES)


def escribir_suministros(destino):
    with open(destino / "suministros.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "peso", "valor"])
        w.writerows(SUMINISTROS)


def escribir_tsp(destino, nodos, cantidad, rng):
    elegidos = rng.sample(sorted(nodos), cantidad)
    (destino / "puntos_tsp.csv").write_text("\n".join(str(i) for i in elegidos) + "\n", encoding="utf-8")
    with open(destino / "distancias_tsp.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for i in elegidos:
            w.writerow([0 if i == j else round(haversine(*nodos[i], *nodos[j]) * 1.2, 1) for j in elegidos])


def escribir_log(destino, largo, rng):
    transiciones = {"V": "VVVVVVVVAR", "A": "AVRRVVVB", "R": "RRRRRVVAB", "B": "BBBBRRRV"}
    patron = "RRVAR"
    simbolos = []
    actual = "V"
    while len(simbolos) < largo:
        if rng.random() < 0.0004:
            simbolos.extend(patron)
            actual = "R"
            continue
        actual = rng.choice(transiciones[actual])
        simbolos.append(actual)
    texto = "".join(simbolos[:largo])
    with open(destino / "traffic_logs.txt", "w", encoding="utf-8") as f:
        for i in range(0, largo, 1000):
            f.write(texto[i:i + 1000] + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lado", type=int, default=30)
    ap.add_argument("--tsp", type=int, default=12)
    ap.add_argument("--log", type=int, default=1_000_000)
    ap.add_argument("--semilla", type=int, default=42)
    ap.add_argument("--salida", default=str(Path(__file__).resolve().parent.parent / "data"))
    args = ap.parse_args()

    rng = random.Random(args.semilla)
    destino = Path(args.salida)
    destino.mkdir(parents=True, exist_ok=True)

    nodos, calles = generar_grafo(args.lado, rng)
    if not fuertemente_conexo(nodos, calles):
        raise SystemExit("el grafo generado no es fuertemente conexo")

    escribir_grafo(destino, nodos, calles)
    escribir_nombres(destino)
    escribir_suministros(destino)
    escribir_tsp(destino, nodos, args.tsp, rng)
    escribir_log(destino, args.log, rng)
    print(f"{len(nodos)} nodos, {len(calles)} calles, escritos en {destino}")


if __name__ == "__main__":
    main()