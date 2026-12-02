# Resolvedor de laberintos

Proyecto final del curso **Análisis de Algoritmos y Estrategias de Programación** (COMP1303A, UPN 2026-2).

Aplicación en Python que encuentra una ruta desde el inicio **S** hasta la meta **E** de un laberinto y compara tres estrategias:

- **BFS** (búsqueda en anchura): explora por niveles con una cola y garantiza la ruta más corta.
- **Backtracking**: avanza con una pila y retrocede en los callejones sin salida; encuentra una ruta, no necesariamente la más corta.
- **A\***: usa una cola de prioridad y la distancia Manhattan a la meta; da la ruta más corta explorando menos celdas.

## Funciones de la aplicación

- Laberintos de ejemplo, generador aleatorio de 11×11 a 101×101 y abrir/guardar en `.txt`.
- Editor con el mouse: dibujar o borrar paredes y mover el inicio y la meta.
- Animación de la búsqueda con velocidad ajustable y recorrido de la ruta.
- Comparación de los tres algoritmos en el mismo tablero, con tarjetas y gráfico de barras.
- Sonidos de interacción (Windows) y atajos de teclado: `1` BFS, `2` Backtracking, `3` A*, `C` comparar, `G` generar, `Esc` limpiar.

## Estructura

```
Laberinto/
├── algoritmos.py   BFS, backtracking, A* y funciones de apoyo
├── laberintos.py   casos de prueba y generador aleatorio
├── interfaz.py     ventana con tkinter, editor y animación
├── sonidos.py      genera y reproduce los sonidos
├── pruebas.py      casos de prueba y medición de rendimiento
└── ejemplo.txt     laberinto de ejemplo para abrir
```

## Cómo ejecutar

Requiere Python 3.12 (tkinter, wave y winsound vienen incluidos; no hay que instalar nada más).

```
cd Laberinto
python interfaz.py    # aplicación
python pruebas.py     # casos de prueba y tiempos
```

## Formato del laberinto

`#` pared · `.` camino libre · `S` inicio · `E` meta. Movimientos: arriba, abajo, izquierda y derecha.

## Resultados (promedio de 20 laberintos por tamaño)

| Tamaño | Ruta BFS / A* | Ruta backtracking | Exploradas BFS | Exploradas A* | Tiempo BFS | Tiempo A* |
|---|---|---|---|---|---|---|
| 21×21 | 56 | 81.8 | 167 | 109 | 0.17 ms | 0.21 ms |
| 51×51 | 131.6 | 427.8 | 1 250 | 695 | 1.2 ms | 1.3 ms |
| 201×201 | 539.4 | 5 576 | 20 890 | 16 480 | 22.8 ms | 37.8 ms |

BFS y backtracking son O(F·C); A* es O(F·C·log(F·C)) por la cola de prioridad. BFS y A* garantizan la ruta más corta; A* explora menos celdas, pero cada paso le cuesta más.

## Autor

Jhandiel Alexander Vasquez Romero · Docente: Giancarlo Daniel Calderon Pereda
