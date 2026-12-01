import time
import tkinter as tk

from algoritmos import bfs, backtracking
from laberintos import NORMAL, LIMITE, SIN_SALIDA, generar

# Colores de cada celda y de cada algoritmo
COLORES = {"#": "#2b2d42", ".": "#ffffff", "S": "#2a9d8f", "E": "#e63946"}
ESTILO = {
    "BFS": {"explorado": "#bde0fe", "ruta": "#1d4ed8", "color": "azul", "funcion": bfs},
    "Backtracking": {"explorado": "#ffe5b4", "ruta": "#e76f51", "color": "naranja", "funcion": backtracking},
}
OPCIONES = ["Normal", "Límite", "Sin salida", "Aleatorio 15x15", "Aleatorio 31x31", "Aleatorio 51x51"]
TAM_LIENZO = 560


class App:
    def __init__(self, ventana):
        self.ventana = ventana
        ventana.title("Resolvedor de laberintos")
        ventana.resizable(False, False)

        # A la izquierda dibujo el laberinto y a la derecha van los controles
        self.lienzo = tk.Canvas(ventana, width=TAM_LIENZO, height=TAM_LIENZO,
                                bg="white", highlightthickness=0)
        self.lienzo.grid(row=0, column=0, padx=16, pady=16)

        panel = tk.Frame(ventana)
        panel.grid(row=0, column=1, sticky="n", padx=(0, 16), pady=16)
        titulo = ("Segoe UI", 11, "bold")

        tk.Label(panel, text="Laberinto", font=titulo).pack(anchor="w")
        self.opcion = tk.StringVar(value=OPCIONES[0])
        tk.OptionMenu(panel, self.opcion, *OPCIONES).pack(fill="x", pady=4)
        tk.Button(panel, text="Cargar", command=self.cargar).pack(fill="x")

        tk.Label(panel, text="Resolver", font=titulo).pack(anchor="w", pady=(16, 0))
        tk.Button(panel, text="BFS (ruta más corta)",
                  command=lambda: self.resolver("BFS")).pack(fill="x", pady=2)
        tk.Button(panel, text="Backtracking",
                  command=lambda: self.resolver("Backtracking")).pack(fill="x", pady=2)
        tk.Button(panel, text="Comparar ambos", command=self.comparar).pack(fill="x", pady=2)
        tk.Button(panel, text="Limpiar", command=self.dibujar).pack(fill="x", pady=2)

        self.animar = tk.BooleanVar(value=True)
        tk.Checkbutton(panel, text="Animar búsqueda", variable=self.animar).pack(anchor="w", pady=(8, 0))

        tk.Label(panel, text="Resultados", font=titulo).pack(anchor="w", pady=(16, 0))
        self.info = tk.Label(panel, text="", justify="left", anchor="w",
                             font=("Consolas", 10), width=30)
        self.info.pack(anchor="w")

        self.tarea = None
        self.cargar()

    def cargar(self):
        nombre = self.opcion.get()
        if nombre == "Normal":
            self.laberinto = NORMAL
        elif nombre == "Límite":
            self.laberinto = LIMITE
        elif nombre == "Sin salida":
            self.laberinto = SIN_SALIDA
        else:
            # Leo el tamaño del nombre, por ejemplo "Aleatorio 31x31"
            n = int(nombre.split()[1].split("x")[0])
            self.laberinto = generar(n, n)
        self.dibujar()

    def dibujar(self):
        # Cancelo cualquier animación pendiente y pinto el laberinto limpio
        if self.tarea:
            self.ventana.after_cancel(self.tarea)
            self.tarea = None
        self.lienzo.delete("all")
        filas, columnas = len(self.laberinto), len(self.laberinto[0])
        self.lado = TAM_LIENZO // max(filas, columnas)
        self.lienzo.config(width=columnas * self.lado, height=filas * self.lado)
        for f in range(filas):
            for c in range(columnas):
                self.pintar((f, c), COLORES[self.laberinto[f][c]], forzar=True)
        self.info.config(text="")

    def pintar(self, celda, color, forzar=False):
        f, c = celda
        # No tapo el inicio ni la meta
        if not forzar and self.laberinto[f][c] in "SE":
            return
        x, y = c * self.lado, f * self.lado
        self.lienzo.create_rectangle(x, y, x + self.lado, y + self.lado,
                                     fill=color, outline="#e9ecef")

    def medir(self, nombre):
        # Mido solo el algoritmo, sin contar el dibujo
        inicio = time.perf_counter()
        ruta, explorados = ESTILO[nombre]["funcion"](self.laberinto)
        ms = (time.perf_counter() - inicio) * 1000
        return ruta, explorados, ms

    def texto(self, nombre, ruta, explorados, ms):
        nombre = f"{nombre} ({ESTILO[nombre]['color']})"
        if ruta is None:
            return f"{nombre}\nNo hay ruta a la salida\nExploradas: {len(explorados)}\nTiempo: {ms:.2f} ms"
        n = len(ruta) - 1
        pasos = "paso" if n == 1 else "pasos"
        return (f"{nombre}\nRuta: {n} {pasos}\n"
                f"Exploradas: {len(explorados)}\nTiempo: {ms:.2f} ms")

    def resolver(self, nombre):
        # Primero resuelvo y luego muestro las celdas exploradas y la ruta
        self.dibujar()
        ruta, explorados, ms = self.medir(nombre)
        estilo = ESTILO[nombre]
        self.info.config(text=self.texto(nombre, ruta, explorados, ms))
        if self.animar.get():
            self.animacion(explorados, estilo["explorado"],
                           lambda: self.animacion(ruta or [], estilo["ruta"], None))
        else:
            for celda in explorados:
                self.pintar(celda, estilo["explorado"])
            for celda in ruta or []:
                self.pintar(celda, estilo["ruta"])

    def animacion(self, celdas, color, al_terminar, i=0):
        # Pinto varias celdas por cuadro para que no tarde mucho
        paso = max(1, len(celdas) // 150)
        for celda in celdas[i:i + paso]:
            self.pintar(celda, color)
        if i + paso < len(celdas):
            self.tarea = self.ventana.after(10, self.animacion, celdas, color, al_terminar, i + paso)
        elif al_terminar:
            self.tarea = self.ventana.after(200, al_terminar)

    def comparar(self):
        # Dibujo las dos rutas; la de BFS queda encima
        self.dibujar()
        resultados = []
        for nombre in ["Backtracking", "BFS"]:
            ruta, explorados, ms = self.medir(nombre)
            for celda in ruta or []:
                self.pintar(celda, ESTILO[nombre]["ruta"])
            resultados.append(self.texto(nombre, ruta, explorados, ms))
        self.info.config(text="\n\n".join(reversed(resultados)))


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()
