# Resolvedor de laberintos

Proyecto final del curso **Análisis de Algoritmos y Estrategias de Programación** (COMP1303A, UPN 2026-2).

Aplicación en Python que encuentra una ruta desde el inicio **S** hasta la meta **E** de un laberinto y compara dos estrategias:

- **BFS** (búsqueda en anchura): explora por niveles con una cola y garantiza la ruta más corta.
- **Backtracking**: avanza con una pila y retrocede en los callejones sin salida; encuentra una ruta, no necesariamente la más corta.

## Estructura

```
Laberinto/
├── algoritmos.py   BFS, backtracking y funciones de apoyo
├── laberintos.py   casos de prueba y generador aleatorio
├── interfaz.py     ventana con tkinter y animación
└── pruebas.py      casos de prueba y medición de rendimiento
```

## Cómo ejecutar

Requiere Python 3.12 (tkinter viene incluido; no hay que instalar nada más).

```
cd Laberinto
python interfaz.py    # aplicación
python pruebas.py     # casos de prueba y tiempos
```

## Formato del laberinto

`#` pared · `.` camino libre · `S` inicio · `E` meta. Movimientos: arriba, abajo, izquierda y derecha.

## Resultados (promedio de 20 laberintos por tamaño)

| Tamaño | BFS: ruta | Backtracking: ruta | Tiempo (ambos) |
|---|---|---|---|
| 21×21 | 56 pasos | 81.8 pasos | menos de 1 ms |
| 101×101 | 265.6 pasos | 1517.4 pasos | ≈ 5 ms |
| 201×201 | 539.4 pasos | 5576 pasos | ≈ 23 ms |

Ambos algoritmos son O(F·C) en tiempo y espacio (F filas, C columnas), pero solo BFS garantiza la ruta más corta.

## Autor

Jhandiel Alexander Vasquez Romero · Docente: Giancarlo Daniel Calderon Pereda
