import random

# Laberinto con varios caminos: sirve para comparar ambos algoritmos
NORMAL = [
    "###########",
    "#S..#.....#",
    "#.#.#.###.#",
    "#.#...#...#",
    "#.#####.#.#",
    "#...#...#.#",
    "###.#.###.#",
    "#.....#..E#",
    "###########",
]

# Caso límite: el inicio está junto a la meta
LIMITE = [
    "####",
    "#SE#",
    "####",
]

# Caso sin solución: la meta está rodeada de paredes
SIN_SALIDA = [
    "#########",
    "#S..#...#",
    "#.#.#.#.#",
    "#.#...###",
    "#.#####E#",
    "#......##",
    "#########",
]


def generar(filas, columnas, apertura=0.1, semilla=None):
    if semilla is not None:
        random.seed(semilla)
    # Uso medidas impares para que haya paredes entre las celdas
    if filas % 2 == 0:
        filas += 1
    if columnas % 2 == 0:
        columnas += 1

    # Empiezo con todo pared y cavo pasillos con DFS aleatorio
    grilla = [["#"] * columnas for f in range(filas)]
    grilla[1][1] = "."
    pila = [(1, 1)]
    while pila:
        f, c = pila[-1]
        opciones = []
        for df, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nf, nc = f + df, c + dc
            if 0 < nf < filas - 1 and 0 < nc < columnas - 1 and grilla[nf][nc] == "#":
                opciones.append((nf, nc))
        if opciones:
            nf, nc = random.choice(opciones)
            grilla[(f + nf) // 2][(c + nc) // 2] = "."
            grilla[nf][nc] = "."
            pila.append((nf, nc))
        else:
            pila.pop()

    # Abro algunas paredes para que exista más de un camino
    for f in range(1, filas - 1):
        for c in range(1, columnas - 1):
            entre_celdas = (f % 2) != (c % 2)
            if grilla[f][c] == "#" and entre_celdas and random.random() < apertura:
                grilla[f][c] = "."

    grilla[1][1] = "S"
    grilla[filas - 2][columnas - 2] = "E"
    return ["".join(fila) for fila in grilla]
