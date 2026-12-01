import time

from algoritmos import bfs, backtracking
from laberintos import NORMAL, LIMITE, SIN_SALIDA, generar

# Caso adverso: el mapa no tiene meta
SIN_META = [
    "#####",
    "#S..#",
    "#####",
]


def pasos(ruta):
    if ruta is None:
        return "sin ruta"
    n = len(ruta) - 1
    return f"{n} paso" if n == 1 else f"{n} pasos"


def casos():
    # Comparo el resultado esperado con el que obtengo
    print("CASOS DE PRUEBA (BFS)")
    lista = [
        ("Normal", NORMAL, "18 pasos"),
        ("Límite: S junto a E", LIMITE, "1 paso"),
        ("Sin salida", SIN_SALIDA, "sin ruta"),
        ("Sin meta en el mapa", SIN_META, "sin ruta"),
    ]
    for nombre, laberinto, esperado in lista:
        ruta, explorados = bfs(laberinto)
        obtenido = pasos(ruta)
        estado = "OK" if obtenido == esperado else "NO"
        print(f"{nombre:22} esperado: {esperado:9} obtenido: {obtenido:9} {estado}")


def rendimiento():
    # Promedio 20 laberintos por tamaño para que el tiempo sea estable
    print("\nRENDIMIENTO (promedio de 20 laberintos por tamaño)")
    print(f"{'Tamaño':9}{'Algoritmo':14}{'Ruta':>8}{'Exploradas':>12}{'Tiempo (ms)':>13}")
    for n in [21, 51, 101, 201]:
        for nombre, funcion in [("BFS", bfs), ("Backtracking", backtracking)]:
            total_ruta, total_exp, total_ms = 0, 0, 0
            for semilla in range(20):
                laberinto = generar(n, n, semilla=semilla)
                inicio = time.perf_counter()
                ruta, explorados = funcion(laberinto)
                total_ms += (time.perf_counter() - inicio) * 1000
                total_ruta += len(ruta) - 1
                total_exp += len(explorados)
            tam = f"{n}x{n}"
            print(f"{tam:9}{nombre:14}{total_ruta / 20:8.1f}{total_exp / 20:12.1f}{total_ms / 20:13.3f}")


if __name__ == "__main__":
    casos()
    rendimiento()
