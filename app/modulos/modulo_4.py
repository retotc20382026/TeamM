# Módulo 4: Logística operativa (Mochila 0/1 + TSP con ramificación y poda)
# Responsable: Core 2 - Jacqui
# Datos: data/suministros.csv (id, peso, valor)
#        data/distancias_tsp.csv (matriz cuadrada de 10 a 15 nodos, sin encabezados)
#
# Para app.py:
#   datos = cargar(DATA_DIR)  ->  {"suministros": [...], "matriz": [[...]]}
#   mochila(datos["suministros"], capacidad)
#   tsp(datos["matriz"])
# Si algo viene mal se lanza ValueError (app.py lo regresa como 400)

import csv
from pathlib import Path

MAX_CELDAS = 10_000_000  # limite de la tabla de la mochila para no acabarse la RAM
MAX_NODOS = 15


def cargar(data_dir):
    data_dir = Path(data_dir)

    suministros = []
    with open(data_dir / "suministros.csv", newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            peso = int(fila["peso"])
            valor = int(fila["valor"])
            if peso < 0 or valor < 0:
                raise ValueError(f"el suministro {fila['id']} tiene peso o valor negativo")
            suministros.append({"id": fila["id"], "peso": peso, "valor": valor})

    matriz = []
    with open(data_dir / "distancias_tsp.csv", newline="", encoding="utf-8") as f:
        for fila in csv.reader(f):
            if fila:
                matriz.append([float(x) for x in fila])
    validar_matriz(matriz)

    return {"suministros": suministros, "matriz": matriz}


def validar_matriz(matriz):
    n = len(matriz)
    if n < 2 or n > MAX_NODOS:
        raise ValueError(f"la matriz tiene que ser de 2 a {MAX_NODOS} nodos")
    for fila in matriz:
        if len(fila) != n:
            raise ValueError("la matriz no es cuadrada")
        for d in fila:
            if d < 0:
                raise ValueError("hay distancias negativas en la matriz")


# ---------- Mochila 0/1 ----------

def mochila(suministros, W):
    # tiempo O(N * W)
    # espacio O(N * W), la tabla completa se ocupa para saber que objetos se eligieron
    if not isinstance(W, int) or W < 0:
        raise ValueError("la capacidad tiene que ser un entero >= 0")
    N = len(suministros)
    if (N + 1) * (W + 1) > MAX_CELDAS:
        raise ValueError("N * W es demasiado grande")

    dp = [[0] * (W + 1) for _ in range(N + 1)]
    for i in range(1, N + 1):
        peso = suministros[i - 1]["peso"]
        valor = suministros[i - 1]["valor"]
        for w in range(W + 1):
            dp[i][w] = dp[i - 1][w]
            if peso <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - peso] + valor)

    # reconstruir: si el valor cambio al meter el objeto i, es que si se eligio
    elegidos = []
    peso_usado = 0
    w = W
    for i in range(N, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            obj = suministros[i - 1]
            elegidos.append(obj["id"])
            peso_usado += obj["peso"]
            w -= obj["peso"]
    elegidos.reverse()

    return {"valor_maximo": dp[N][W], "peso_usado": peso_usado, "elegidos": elegidos}


# ---------- TSP ----------

def vecino_mas_cercano(matriz, inicio=0):
    # solucion rapida (no siempre optima) para empezar con una cota y podar desde el inicio
    n = len(matriz)
    ruta = [inicio]
    visitados = {inicio}
    costo = 0
    actual = inicio
    while len(ruta) < n:
        siguiente = min((j for j in range(n) if j not in visitados), key=lambda j: matriz[actual][j])
        costo += matriz[actual][siguiente]
        ruta.append(siguiente)
        visitados.add(siguiente)
        actual = siguiente
    costo += matriz[actual][inicio]
    return costo, ruta


def tsp(matriz):
    # peor caso O((n-1)!), con la poda explora muchisimo menos
    # espacio O(n) por la recursion
    validar_matriz(matriz)
    n = len(matriz)
    inicio = 0

    # minimo[i] = arista mas barata que sale de i
    minimo = [min(matriz[i][j] for j in range(n) if j != i) for i in range(n)]
    # vecinos de cada nodo del mas cercano al mas lejano
    orden = [sorted((j for j in range(n) if j != i), key=lambda j: matriz[i][j]) for i in range(n)]

    mejor_costo, mejor_ruta = vecino_mas_cercano(matriz, inicio)
    podadas = 0
    exploradas = 0

    visitados = [False] * n
    visitados[inicio] = True
    ruta = [inicio]

    def explorar(actual, costo, suma_minimos):
        # suma_minimos = suma de minimo[] de los nodos que faltan por visitar
        nonlocal mejor_costo, mejor_ruta, podadas, exploradas
        exploradas += 1

        if len(ruta) == n:
            total = costo + matriz[actual][inicio]
            if total < mejor_costo:
                mejor_costo = total
                mejor_ruta = ruta[:]
            return

        for siguiente in orden[actual]:
            if visitados[siguiente]:
                continue
            nuevo = costo + matriz[actual][siguiente]
            # cota: lo que llevamos + lo minimo que costaria salir de cada nodo que falta
            # (minimo[siguiente] ya viene en suma_minimos)
            cota = nuevo + suma_minimos
            if cota >= mejor_costo:
                podadas += 1  # esta rama ya no puede mejorar, se corta todo su subarbol
                continue
            visitados[siguiente] = True
            ruta.append(siguiente)
            explorar(siguiente, nuevo, suma_minimos - minimo[siguiente])
            ruta.pop()  # backtracking
            visitados[siguiente] = False

    explorar(inicio, 0, sum(minimo) - minimo[inicio])

    return {
        "ruta": mejor_ruta + [inicio],
        "costo": mejor_costo,
        "podadas": podadas,
        "exploradas": exploradas,
    }
