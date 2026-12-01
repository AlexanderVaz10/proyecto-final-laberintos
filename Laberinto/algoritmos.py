from collections import deque

# Me muevo arriba, abajo, izquierda y derecha
MOVIMIENTOS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def buscar(laberinto, simbolo):
    # Recorro la cuadrícula hasta encontrar el símbolo (S o E)
    for f in range(len(laberinto)):
        for c in range(len(laberinto[f])):
            if laberinto[f][c] == simbolo:
                return (f, c)
    return None


def vecinos(laberinto, celda):
    # Devuelvo las celdas vecinas que no son pared
    f, c = celda
    libres = []
    for df, dc in MOVIMIENTOS:
        nf, nc = f + df, c + dc
        if 0 <= nf < len(laberinto) and 0 <= nc < len(laberinto[0]):
            if laberinto[nf][nc] != "#":
                libres.append((nf, nc))
    return libres


def reconstruir(padre, meta):
    # Sigo los padres desde la meta hasta el inicio
    ruta = []
    celda = meta
    while celda is not None:
        ruta.append(celda)
        celda = padre[celda]
    ruta.reverse()
    return ruta


def bfs(laberinto):
    inicio = buscar(laberinto, "S")
    meta = buscar(laberinto, "E")
    if inicio is None or meta is None:
        return None, []

    # Uso una cola FIFO; padre también me sirve para marcar visitados
    cola = deque([inicio])
    padre = {inicio: None}
    explorados = []
    while cola:
        actual = cola.popleft()
        explorados.append(actual)
        # La primera vez que llego a la meta es por el camino más corto
        if actual == meta:
            return reconstruir(padre, meta), explorados
        for v in vecinos(laberinto, actual):
            if v not in padre:
                padre[v] = actual
                cola.append(v)
    return None, explorados


def backtracking(laberinto):
    inicio = buscar(laberinto, "S")
    meta = buscar(laberinto, "E")
    if inicio is None or meta is None:
        return None, []

    # La pila guarda el camino que estoy probando
    camino = [inicio]
    visitados = {inicio}
    explorados = [inicio]
    while camino:
        actual = camino[-1]
        if actual == meta:
            return camino.copy(), explorados
        # Avanzo al primer vecino que no he visitado
        avance = False
        for v in vecinos(laberinto, actual):
            if v not in visitados:
                visitados.add(v)
                camino.append(v)
                explorados.append(v)
                avance = True
                break
        if not avance:
            # Callejón sin salida: retrocedo
            camino.pop()
    return None, explorados
