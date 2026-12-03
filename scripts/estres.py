import argparse
import csv
import math
import platform
import random
import statistics
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app.modulos import modulo_1, modulo_2, modulo_3, modulo_4  # noqa: E402


def haversine(a, b):
    r = 6371000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(x))


def cronometrar(funcion, repeticiones=1):
    tiempos = []
    resultado = None
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        resultado = funcion()
        tiempos.append((time.perf_counter() - inicio) * 1000)
    return tiempos, resultado


def texto_ms(tiempos):
    if len(tiempos) == 1:
        return f"{tiempos[0]:,.1f} ms"
    return f"{statistics.median(tiempos):,.1f} ms (mediana de {len(tiempos)}, máx. {max(tiempos):,.1f} ms)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", default=str(RAIZ / "data"))
    ap.add_argument("--salida", default=str(RAIZ / "docs" / "resultados_estres.md"))
    ap.add_argument("--semilla", type=int, default=7)
    ap.add_argument("--log-largo", type=int, default=10_000_000)
    ap.add_argument("--repeticiones", type=int, default=10)
    args = ap.parse_args()

    datos = Path(args.datos)
    rng = random.Random(args.semilla)
    filas = []

    def agregar(algoritmo, prueba, tiempo, detalle=""):
        filas.append((algoritmo, prueba, tiempo, detalle))
        print(f"{algoritmo:<22} {prueba:<46} {tiempo}")

    t, d1 = cronometrar(lambda: modulo_1.cargar(datos))
    agregar("Carga módulo 1", "Trie con catálogo de calles + log de tráfico", texto_ms(t))
    t, d2 = cronometrar(lambda: modulo_2.cargar_datos(datos))
    agregar("Carga módulo 2", "Grafo dirigido + grafo para DAG", texto_ms(t))
    t, d3 = cronometrar(lambda: modulo_3.cargar_datos(datos))
    agregar("Carga módulo 3", "Nodos y calles con capacidad", texto_ms(t))
    t, d4 = cronometrar(lambda: modulo_4.cargar(datos))
    agregar("Carga módulo 4", "Suministros y matriz TSP", texto_ms(t))

    grafo, dag = d2["grafo"], d2["dag"]
    nodos = list(grafo)
    aristas = sum(len(v) for v in grafo.values())
    tamano = f"{len(nodos):,} cruces · {aristas:,} aristas dirigidas"

    with open(datos / "calles_nombres.csv", encoding="utf-8") as f:
        nombres = [fila["nombre"] for fila in csv.DictReader(f)]
    prefijos = []
    for _ in range(1000):
        n = rng.choice(nombres)
        prefijos.append(n[: rng.randint(min(3, len(n)), min(8, len(n)))])
    trie = d1["trie"]
    t, resultados = cronometrar(lambda: [trie.autocompletar(p, 5) for p in prefijos])
    sin_resultado = sum(1 for r in resultados if not r)
    agregar("Trie", f"1,000 consultas · catálogo de {len(nombres):,} calles", f"{t[0] * 1000 / len(prefijos):,.1f} µs por consulta",
            f"{sin_resultado} consultas sin coincidencias")

    log = d1["log"]
    t, r = cronometrar(lambda: modulo_1.buscar_kmp(log, "RRVAR"), 5)
    agregar("KMP", f"Registro de {len(log):,} caracteres", texto_ms(t), f"{r['total']:,} coincidencias")
    grande = "".join(rng.choices("VARB", weights=[60, 15, 20, 5], k=args.log_largo))
    t, r = cronometrar(lambda: modulo_1.buscar_kmp(grande, "RRVAR"), 3)
    agregar("KMP", f"Registro de {len(grande):,} caracteres", texto_ms(t), f"{r['total']:,} coincidencias")

    pares = [(rng.choice(nodos), rng.choice(nodos)) for _ in range(args.repeticiones)]
    tiempos = []
    for o, d in pares:
        ti, _ = cronometrar(lambda: modulo_2.dijkstra(grafo, o, d))
        tiempos += ti
    agregar("Dijkstra", f"{len(pares)} pares aleatorios · {tamano}", texto_ms(tiempos))

    tiempos, _ = cronometrar(lambda: modulo_2.ruta_dag(dag, nodos[0], "critico"), 5)
    agregar("DAG (camino crítico)", tamano, texto_ms(tiempos))
    tiempos, _ = cronometrar(lambda: modulo_2.ruta_dag(dag, nodos[0], "min", nodos[-1]), 5)
    agregar("DAG (mínimo)", tamano, texto_ms(tiempos))

    tiempos, r = cronometrar(lambda: modulo_3.kruskal(d3["nodos"], d3["calles"]), 5)
    agregar("Kruskal", f"{len(d3['nodos']):,} nodos · {len(d3['calles']):,} calles", texto_ms(tiempos),
            f"{len(r['aristas']):,} tramos, {r['costo_total'] / 1000:,.0f} km, conexo: {r['conexo']}")

    pares_flujo = [(rng.choice(nodos), rng.choice(nodos)) for _ in range(5)]
    tiempos = []
    detalles = []
    for o, d in pares_flujo:
        if o == d:
            continue
        ti, r = cronometrar(lambda: modulo_3.edmonds_karp(d3["nodos"], d3["calles"], o, d))
        tiempos += ti
        detalles.append(r["flujo_maximo"])
    agregar("Edmonds-Karp", f"{len(detalles)} pares aleatorios · {tamano}", texto_ms(tiempos),
            "flujos de " + ", ".join(f"{x:,}" for x in detalles) + " autos/h")

    suministros = [{"id": str(i), "peso": rng.randint(1, 50), "valor": rng.randint(1, 500)} for i in range(1000)]
    tiempos, r = cronometrar(lambda: modulo_4.mochila(suministros, 9000), 3)
    agregar("Mochila 0/1", "1,000 suministros · capacidad 9,000", texto_ms(tiempos), f"valor {r['valor_maximo']:,}")
    tiempos, r = cronometrar(lambda: modulo_4.mochila(d4["suministros"], 100), 20)
    agregar("Mochila 0/1", f"{len(d4['suministros'])} suministros del archivo · capacidad 100", texto_ms(tiempos), f"valor {r['valor_maximo']:,}")

    with open(datos / "nodos.csv", encoding="utf-8") as f:
        coords = {fila["ID"]: (float(fila["Latitud"]), float(fila["Longitud"])) for fila in csv.DictReader(f)}
    for n in (10, 12, 15):
        puntos = rng.sample(sorted(coords), n)
        matriz = [[0 if i == j else haversine(coords[i], coords[j]) * 1.2 for j in puntos] for i in puntos]
        tiempos, r = cronometrar(lambda: modulo_4.tsp(matriz))
        total = r["podadas"] + r["exploradas"]
        agregar("TSP con poda", f"{n} puntos de la ciudad", texto_ms(tiempos),
                f"{r['podadas']:,} podadas, {r['exploradas']:,} exploradas, {100 * r['podadas'] / total:.1f} % podado")

    try:
        import resource
        memoria = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        entorno_mem = f", memoria máxima {memoria:,.0f} MB"
    except ImportError:
        entorno_mem = ""
    entorno = f"{platform.system()} {platform.release()}, Python {platform.python_version()}, {platform.processor() or platform.machine()}{entorno_mem}"

    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    lineas = ["| Algoritmo | Prueba | Tiempo | Detalle |", "|---|---|---|---|"]
    for a, p, t, d in filas:
        lineas.append(f"| {a} | {p} | {t} | {d} |")
    salida.write_text("Entorno de medición: " + entorno + "\n\n" + "\n".join(lineas) + "\n", encoding="utf-8")
    print("\nEntorno:", entorno)
    print("Tabla guardada en", salida)


if __name__ == "__main__":
    main()
