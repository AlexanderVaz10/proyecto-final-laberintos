import time
import tkinter as tk
from tkinter import ttk

from algoritmos import bfs, backtracking
from laberintos import NORMAL, LIMITE, SIN_SALIDA, generar

# Paleta oscura de la aplicación
FONDO = "#0b1220"
PANEL = "#16213a"
BORDE = "#2a3a5e"
TEXTO = "#e5e7eb"
SUAVE = "#94a3b8"
ROJO = "#ef4444"
FUENTE = "Segoe UI"

# Colores de cada tipo de celda en el tablero
CELDAS = {"#": "#0f172a", ".": "#e2e8f0", "S": "#22c55e", "E": "#ef4444"}
ESTILO = {
    "BFS": {"explorado": "#bfdbfe", "ruta": "#3b82f6", "funcion": bfs},
    "Backtracking": {"explorado": "#fed7aa", "ruta": "#f97316", "funcion": backtracking},
}
OPCIONES = ["Normal", "Límite", "Sin salida", "Aleatorio 15x15", "Aleatorio 31x31", "Aleatorio 51x51"]
TAM_LIENZO = 560


def aclarar(color, factor=0.15):
    # Mezclo el color con blanco para el efecto al pasar el mouse
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    r, g, b = (int(v + (255 - v) * factor) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def boton(padre, texto, color, comando, letra="#ffffff"):
    # Botón plano que cambia de tono al pasar el mouse
    b = tk.Label(padre, text=texto, bg=color, fg=letra, font=(FUENTE, 10, "bold"),
                 pady=8, cursor="hand2")
    b.bind("<Enter>", lambda e: b.config(bg=aclarar(color)))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    b.bind("<Button-1>", lambda e: comando())
    return b


def seccion(padre, texto):
    tk.Label(padre, text=texto, bg=PANEL, fg=SUAVE,
             font=(FUENTE, 8, "bold")).pack(anchor="w", pady=(18, 6))


class Tarjeta:
    # Muestra la ruta, las celdas exploradas y el tiempo de un algoritmo
    def __init__(self, padre, nombre):
        color = ESTILO[nombre]["ruta"]
        marco = tk.Frame(padre, bg=FONDO, highlightbackground=BORDE, highlightthickness=1)
        marco.pack(fill="x", pady=4)
        tk.Frame(marco, bg=color, width=4).pack(side="left", fill="y")
        cuerpo = tk.Frame(marco, bg=FONDO, padx=12, pady=8)
        cuerpo.pack(side="left", fill="both", expand=True)
        tk.Label(cuerpo, text=nombre, bg=FONDO, fg=color,
                 font=(FUENTE, 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        self.valores = {}
        for i, campo in enumerate(["Ruta", "Exploradas", "Tiempo"], start=1):
            tk.Label(cuerpo, text=campo, bg=FONDO, fg=SUAVE,
                     font=(FUENTE, 9)).grid(row=i, column=0, sticky="w")
            valor = tk.Label(cuerpo, text="—", bg=FONDO, fg=TEXTO, font=("Consolas", 10, "bold"))
            valor.grid(row=i, column=1, sticky="e")
            self.valores[campo] = valor
        cuerpo.columnconfigure(1, weight=1)

    def mostrar(self, ruta, explorados, ms):
        if ruta is None:
            self.valores["Ruta"].config(text="Sin ruta", fg=ROJO)
        else:
            n = len(ruta) - 1
            self.valores["Ruta"].config(text=f"{n} paso" if n == 1 else f"{n} pasos", fg=TEXTO)
        self.valores["Exploradas"].config(text=str(len(explorados)))
        self.valores["Tiempo"].config(text=f"{ms:.2f} ms")

    def limpiar(self):
        for valor in self.valores.values():
            valor.config(text="—", fg=TEXTO)


class App:
    def __init__(self, ventana):
        self.ventana = ventana
        ventana.title("Resolvedor de laberintos")
        ventana.configure(bg=FONDO)
        ventana.resizable(False, False)
        self.estilos()

        # Encabezado
        cabecera = tk.Frame(ventana, bg=FONDO)
        cabecera.grid(row=0, column=0, columnspan=2, sticky="w", padx=24, pady=(20, 4))
        tk.Label(cabecera, text="Resolvedor de laberintos", bg=FONDO, fg="#ffffff",
                 font=(FUENTE, 18, "bold")).pack(anchor="w")
        subtitulo = tk.Frame(cabecera, bg=FONDO)
        subtitulo.pack(anchor="w")
        for texto, color in [("BFS", ESTILO["BFS"]["ruta"]), ("  vs.  ", SUAVE),
                             ("Backtracking", ESTILO["Backtracking"]["ruta"])]:
            tk.Label(subtitulo, text=texto, bg=FONDO, fg=color,
                     font=(FUENTE, 10, "bold")).pack(side="left")

        # A la izquierda va el tablero dentro de un marco
        marco = tk.Frame(ventana, bg=PANEL, highlightbackground=BORDE, highlightthickness=1)
        marco.grid(row=1, column=0, sticky="n", padx=(24, 12), pady=12)
        self.lienzo = tk.Canvas(marco, width=TAM_LIENZO, height=TAM_LIENZO,
                                bg=PANEL, highlightthickness=0)
        self.lienzo.pack(padx=14, pady=14)

        # A la derecha van los controles
        panel = tk.Frame(ventana, bg=PANEL, highlightbackground=BORDE, highlightthickness=1,
                         padx=18, pady=4, width=270)
        panel.grid(row=1, column=1, sticky="ns", padx=(0, 24), pady=12)

        seccion(panel, "LABERINTO")
        self.opcion = tk.StringVar(value=OPCIONES[0])
        ttk.Combobox(panel, textvariable=self.opcion, values=OPCIONES,
                     state="readonly", width=26).pack(fill="x")
        boton(panel, "Cargar", BORDE, self.cargar).pack(fill="x", pady=(8, 0))

        seccion(panel, "RESOLVER")
        boton(panel, "BFS  ·  ruta más corta", ESTILO["BFS"]["ruta"],
              lambda: self.resolver("BFS")).pack(fill="x", pady=3)
        boton(panel, "Backtracking", ESTILO["Backtracking"]["ruta"],
              lambda: self.resolver("Backtracking")).pack(fill="x", pady=3)
        boton(panel, "Comparar ambos", "#0891b2", self.comparar).pack(fill="x", pady=3)
        boton(panel, "Limpiar", PANEL, self.dibujar, letra=SUAVE).pack(fill="x", pady=3)

        self.animar = tk.BooleanVar(value=True)
        tk.Checkbutton(panel, text="Animar búsqueda", variable=self.animar,
                       bg=PANEL, fg=TEXTO, selectcolor=FONDO, activebackground=PANEL,
                       activeforeground=TEXTO, font=(FUENTE, 9), bd=0,
                       highlightthickness=0).pack(anchor="w", pady=(8, 0))

        seccion(panel, "RESULTADOS")
        self.tarjetas = {nombre: Tarjeta(panel, nombre) for nombre in ESTILO}

        seccion(panel, "LEYENDA")
        leyenda = tk.Frame(panel, bg=PANEL)
        leyenda.pack(anchor="w", pady=(0, 14))
        for texto, color in [("Inicio", CELDAS["S"]), ("Meta", CELDAS["E"]), ("Pared", CELDAS["#"])]:
            tk.Label(leyenda, bg=color, width=2, highlightbackground=BORDE,
                     highlightthickness=1).pack(side="left")
            tk.Label(leyenda, text=texto, bg=PANEL, fg=SUAVE,
                     font=(FUENTE, 9)).pack(side="left", padx=(4, 12))

        # Barra inferior con el tamaño del laberinto
        self.estado = tk.Label(ventana, text="", bg=FONDO, fg=SUAVE, font=(FUENTE, 9))
        self.estado.grid(row=2, column=0, columnspan=2, sticky="w", padx=24, pady=(0, 14))

        self.tarea = None
        self.cargar()

    def estilos(self):
        # Ajusto el combobox de ttk al tema oscuro
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("TCombobox", foreground=TEXTO, background=BORDE,
                         arrowcolor=TEXTO, bordercolor=BORDE, padding=6)
        estilo.map("TCombobox", fieldbackground=[("readonly", FONDO)],
                   foreground=[("readonly", TEXTO)], selectbackground=[("readonly", FONDO)],
                   selectforeground=[("readonly", TEXTO)])
        self.ventana.option_add("*TCombobox*Listbox.background", PANEL)
        self.ventana.option_add("*TCombobox*Listbox.foreground", TEXTO)
        self.ventana.option_add("*TCombobox*Listbox.selectBackground", BORDE)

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
        filas, columnas = len(self.laberinto), len(self.laberinto[0])
        libres = sum(len(fila) - fila.count("#") for fila in self.laberinto)
        self.estado.config(text=f"{nombre}  ·  {filas}×{columnas}  ·  {libres} celdas libres")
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
                self.pintar((f, c), CELDAS[self.laberinto[f][c]], forzar=True)
        for tarjeta in self.tarjetas.values():
            tarjeta.limpiar()

    def pintar(self, celda, color, forzar=False):
        f, c = celda
        # No tapo el inicio ni la meta
        if not forzar and self.laberinto[f][c] in "SE":
            return
        # Dejo un pequeño espacio entre celdas para que se vean como baldosas
        x, y = c * self.lado, f * self.lado
        hueco = 1 if self.lado > 6 else 0
        self.lienzo.create_rectangle(x + hueco, y + hueco, x + self.lado - hueco,
                                     y + self.lado - hueco, fill=color, width=0)

    def medir(self, nombre):
        # Mido solo el algoritmo, sin contar el dibujo
        inicio = time.perf_counter()
        ruta, explorados = ESTILO[nombre]["funcion"](self.laberinto)
        ms = (time.perf_counter() - inicio) * 1000
        return ruta, explorados, ms

    def resolver(self, nombre):
        # Primero resuelvo y luego muestro las celdas exploradas y la ruta
        self.dibujar()
        ruta, explorados, ms = self.medir(nombre)
        estilo = ESTILO[nombre]
        self.tarjetas[nombre].mostrar(ruta, explorados, ms)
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
        for nombre in ["Backtracking", "BFS"]:
            ruta, explorados, ms = self.medir(nombre)
            for celda in ruta or []:
                self.pintar(celda, ESTILO[nombre]["ruta"])
            self.tarjetas[nombre].mostrar(ruta, explorados, ms)


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()
