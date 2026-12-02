import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from algoritmos import a_estrella, backtracking, bfs
from laberintos import NORMAL, generar, limite_aleatorio, sin_paredes, sin_salida_aleatorio
from sonidos import Sonido

# Paleta oscura de la aplicación
FONDO = "#0b1220"
PANEL = "#141d33"
TARJETA = "#0f172a"
BORDE = "#26324f"
TEXTO = "#e5e7eb"
SUAVE = "#94a3b8"
ROJO = "#ef4444"
VERDE = "#22c55e"
CIAN = "#06b6d4"
FUENTE = "Segoe UI"
TAM_LIENZO = 560

CELDAS = {"#": "#1e293b", ".": "#e2e8f0", "S": VERDE, "E": ROJO}

# Por cada algoritmo: colores de la onda de exploración, color del algoritmo,
# color con el que pinto la ruta encima de la onda (que contraste) y función
ALGORITMOS = {
    "BFS": {"onda": ("#7dd3fc", "#2563eb"), "ruta": "#3b82f6", "camino": "#facc15", "funcion": bfs},
    "Backtracking": {"onda": ("#fdba74", "#ea580c"), "ruta": "#f97316", "camino": "#0f766e",
                     "funcion": backtracking},
    "A*": {"onda": ("#d8b4fe", "#9333ea"), "ruta": "#a855f7", "camino": "#84cc16", "funcion": a_estrella},
}
# Cada modo recibe el tamaño n y devuelve un laberinto de n × n
MODOS = {
    "Laberinto": lambda n: generar(n, n),
    "Sin paredes": lambda n: sin_paredes(n, n),
    "Sin salida": lambda n: sin_salida_aleatorio(n, n),
    "Límite": lambda n: limite_aleatorio(n, n),
    "Ejemplo 9×11": lambda n: NORMAL,
}
HERRAMIENTAS = {"Pared": "#", "Borrar": ".", "Inicio": "S", "Meta": "E"}
VELOCIDADES = {1: "Muy lenta", 2: "Lenta", 3: "Normal", 4: "Rápida", 5: "Muy rápida"}


def mezclar(color1, color2, t):
    # Interpolo dos colores: t = 0 da color1 y t = 1 da color2
    a = [int(color1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(color2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * t):02x}" for x, y in zip(a, b))


def seccion(padre, texto):
    tk.Label(padre, text=texto, bg=PANEL, fg=SUAVE,
             font=(FUENTE, 8, "bold")).pack(anchor="w", pady=(14, 6))


class Boton(tk.Label):
    # Botón plano: cambia de tono al pasar el mouse y suena al hacer clic
    def __init__(self, padre, texto, color, comando, sonido=None, letra="#ffffff", **opciones):
        super().__init__(padre, text=texto, bg=color, fg=letra, font=(FUENTE, 10, "bold"),
                         pady=7, cursor="hand2", **opciones)
        self.color = color
        self.bind("<Enter>", lambda e: self.config(bg=mezclar(self.color, "#ffffff", 0.15)))
        self.bind("<Leave>", lambda e: self.config(bg=self.color))
        self.bind("<Button-1>", lambda e: self.pulsar(comando, sonido))

    def pulsar(self, comando, sonido):
        if sonido:
            sonido.tocar("clic")
        comando()

    def pintar(self, color):
        self.color = color
        self.config(bg=color)


class Tarjeta:
    # Muestra la ruta, las celdas exploradas y el tiempo de un algoritmo
    def __init__(self, padre, nombre):
        self.color = ALGORITMOS[nombre]["ruta"]
        marco = tk.Frame(padre, bg=TARJETA, highlightbackground=BORDE, highlightthickness=1)
        marco.pack(fill="x", pady=3)
        tk.Frame(marco, bg=self.color, width=4).pack(side="left", fill="y")
        cuerpo = tk.Frame(marco, bg=TARJETA, padx=10, pady=6)
        cuerpo.pack(side="left", fill="both", expand=True)
        tk.Label(cuerpo, text=nombre, bg=TARJETA, fg=self.color,
                 font=(FUENTE, 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        # Etiqueta con el color de la ruta de este algoritmo en el tablero
        tk.Label(cuerpo, text=" ruta ", bg=ALGORITMOS[nombre]["camino"], fg=TARJETA,
                 font=(FUENTE, 7, "bold")).grid(row=0, column=2, sticky="e")
        self.valores = {}
        for col, campo in enumerate(["Ruta", "Exploradas", "Tiempo"]):
            tk.Label(cuerpo, text=campo, bg=TARJETA, fg=SUAVE,
                     font=(FUENTE, 8)).grid(row=1, column=col, sticky="w", padx=(0, 10))
            valor = tk.Label(cuerpo, text="—", bg=TARJETA, fg=TEXTO, font=("Consolas", 10, "bold"))
            valor.grid(row=2, column=col, sticky="w", padx=(0, 10))
            self.valores[campo] = valor

    def mostrar(self, ruta, explorados, ms):
        if ruta is None:
            self.valores["Ruta"].config(text="Sin ruta", fg=ROJO)
        else:
            self.valores["Ruta"].config(text=str(len(ruta) - 1), fg=TEXTO)
        self.valores["Exploradas"].config(text=str(len(explorados)))
        self.valores["Tiempo"].config(text=f"{ms:.2f} ms")

    def limpiar(self):
        for valor in self.valores.values():
            valor.config(text="—", fg=TEXTO)


class Grafico:
    # Barras horizontales para comparar los algoritmos que ya resolví
    def __init__(self, padre):
        self.lienzo = tk.Canvas(padre, width=250, height=190, bg=TARJETA,
                                highlightthickness=1, highlightbackground=BORDE)
        self.lienzo.pack(fill="x", pady=3)
        self.mostrar({})

    def mostrar(self, datos):
        lienzo = self.lienzo
        lienzo.delete("all")
        if not datos:
            lienzo.create_text(125, 95, text="Resuelve para comparar", fill=SUAVE, font=(FUENTE, 9))
            return
        y = 12
        for titulo, indice in [("Pasos de la ruta", 0), ("Celdas exploradas", 1)]:
            lienzo.create_text(12, y, text=titulo, anchor="w", fill=SUAVE, font=(FUENTE, 8, "bold"))
            y += 18
            # La barra más larga ocupa todo el ancho disponible
            maximo = max((d[indice] or 0) for d in datos.values()) or 1
            for nombre in ALGORITMOS:
                if nombre not in datos:
                    continue
                valor = datos[nombre][indice]
                color = ALGORITMOS[nombre]["ruta"]
                lienzo.create_text(12, y + 6, text=nombre, anchor="w", fill=color, font=(FUENTE, 8, "bold"))
                largo = 0 if valor is None else 120 * valor / maximo
                lienzo.create_rectangle(92, y, 92 + max(largo, 2), y + 12, fill=color, width=0)
                texto = "sin ruta" if valor is None else str(valor)
                lienzo.create_text(98 + largo, y + 6, text=texto, anchor="w", fill=TEXTO, font=("Consolas", 8))
                y += 18
            y += 10


class App:
    def __init__(self, ventana):
        self.ventana = ventana
        ventana.title("Resolvedor de laberintos")
        ventana.configure(bg=FONDO)
        ventana.resizable(False, False)
        self.sonido = Sonido()
        self.estilos()

        self.tarea = None
        self.rects = {}
        self.datos = {}
        self.herramienta = "Pared"

        self.crear_cabecera()
        izquierda = self.crear_panel(0)
        self.crear_tablero()
        derecha = self.crear_panel(2)
        self.crear_controles(izquierda)
        self.crear_resultados(derecha)
        self.crear_barra()
        self.atajos()
        self.crear()

    # ---------- Construcción de la ventana ----------

    def estilos(self):
        # Ajusto el combobox de ttk al tema oscuro
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("TCombobox", foreground=TEXTO, background=BORDE,
                         arrowcolor=TEXTO, bordercolor=BORDE, padding=5)
        estilo.map("TCombobox", fieldbackground=[("readonly", TARJETA)],
                   foreground=[("readonly", TEXTO)], selectbackground=[("readonly", TARJETA)],
                   selectforeground=[("readonly", TEXTO)])
        self.ventana.option_add("*TCombobox*Listbox.background", PANEL)
        self.ventana.option_add("*TCombobox*Listbox.foreground", TEXTO)
        self.ventana.option_add("*TCombobox*Listbox.selectBackground", BORDE)

    def crear_cabecera(self):
        cabecera = tk.Frame(self.ventana, bg=FONDO)
        cabecera.grid(row=0, column=0, columnspan=3, sticky="ew", padx=20, pady=(16, 4))
        tk.Label(cabecera, text="Resolvedor de laberintos", bg=FONDO, fg="#ffffff",
                 font=(FUENTE, 18, "bold")).pack(side="left")
        subtitulo = tk.Frame(cabecera, bg=FONDO)
        subtitulo.pack(side="left", padx=16, pady=(8, 0))
        for i, nombre in enumerate(ALGORITMOS):
            if i:
                tk.Label(subtitulo, text="·", bg=FONDO, fg=SUAVE).pack(side="left", padx=4)
            tk.Label(subtitulo, text=nombre, bg=FONDO, fg=ALGORITMOS[nombre]["ruta"],
                     font=(FUENTE, 10, "bold")).pack(side="left")
        Boton(cabecera, "Guardar", PANEL, self.guardar, self.sonido, letra=TEXTO,
              padx=14).pack(side="right")
        Boton(cabecera, "Abrir", PANEL, self.abrir, self.sonido, letra=TEXTO,
              padx=14).pack(side="right", padx=6)

    def crear_panel(self, columna):
        panel = tk.Frame(self.ventana, bg=PANEL, highlightbackground=BORDE,
                         highlightthickness=1, padx=16, pady=2)
        padx = (20, 0) if columna == 0 else (0, 20)
        panel.grid(row=1, column=columna, sticky="ns", padx=padx, pady=10)
        return panel

    def crear_tablero(self):
        marco = tk.Frame(self.ventana, bg=PANEL, highlightbackground=BORDE, highlightthickness=1)
        marco.grid(row=1, column=1, sticky="n", padx=12, pady=10)
        self.lienzo = tk.Canvas(marco, width=TAM_LIENZO, height=TAM_LIENZO,
                                bg=PANEL, highlightthickness=0, cursor="crosshair")
        self.lienzo.pack(padx=12, pady=12)
        # Con el mouse dibujo o borro paredes y muevo el inicio o la meta
        self.lienzo.bind("<Button-1>", self.editar)
        self.lienzo.bind("<B1-Motion>", self.editar)

    def crear_controles(self, panel):
        seccion(panel, "LABERINTO")
        self.modo = tk.StringVar(value="Laberinto")
        lista = ttk.Combobox(panel, textvariable=self.modo, values=list(MODOS),
                             state="readonly", width=24)
        lista.pack(fill="x")
        # Al elegir otro modo creo el laberinto de inmediato
        lista.bind("<<ComboboxSelected>>", lambda e: self.crear())

        self.tamano = tk.IntVar(value=15)
        self.texto_tamano = tk.Label(panel, bg=PANEL, fg=TEXTO, font=(FUENTE, 9))
        self.texto_tamano.pack(anchor="w", pady=(10, 0))
        self.escala(panel, self.tamano, 5, 50, self.ver_tamano)
        Boton(panel, "Crear laberinto", BORDE, self.crear,
              self.sonido).pack(fill="x", pady=(4, 0))

        seccion(panel, "EDITAR CON EL MOUSE")
        rejilla = tk.Frame(panel, bg=PANEL)
        rejilla.pack(fill="x")
        self.botones_herramienta = {}
        for i, nombre in enumerate(HERRAMIENTAS):
            b = Boton(rejilla, nombre, TARJETA, lambda n=nombre: self.elegir(n), self.sonido)
            b.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
            self.botones_herramienta[nombre] = b
        rejilla.columnconfigure((0, 1), weight=1, uniform="h")
        self.elegir("Pared", sonar=False)

        seccion(panel, "RESOLVER")
        for nombre in ALGORITMOS:
            Boton(panel, nombre, ALGORITMOS[nombre]["ruta"],
                  lambda n=nombre: self.resolver(n)).pack(fill="x", pady=2)
        Boton(panel, "Comparar los tres", CIAN, self.comparar).pack(fill="x", pady=2)
        Boton(panel, "Limpiar", PANEL, self.limpiar, self.sonido, letra=SUAVE,
              highlightbackground=BORDE, highlightthickness=1).pack(fill="x", pady=2)

        seccion(panel, "OPCIONES")
        self.velocidad = tk.IntVar(value=3)
        self.texto_velocidad = tk.Label(panel, bg=PANEL, fg=TEXTO, font=(FUENTE, 9))
        self.texto_velocidad.pack(anchor="w")
        self.escala(panel, self.velocidad, 1, 5, self.ver_velocidad)
        fila = tk.Frame(panel, bg=PANEL)
        fila.pack(fill="x", pady=(4, 12))
        self.animar = tk.BooleanVar(value=True)
        self.con_sonido = tk.BooleanVar(value=self.sonido.activo)
        for texto, variable in [("Animar", self.animar), ("Sonido", self.con_sonido)]:
            tk.Checkbutton(fila, text=texto, variable=variable, command=self.ver_sonido,
                           bg=PANEL, fg=TEXTO, selectcolor=TARJETA, activebackground=PANEL,
                           activeforeground=TEXTO, font=(FUENTE, 9), bd=0,
                           highlightthickness=0).pack(side="left", padx=(0, 10))
        self.ver_tamano()
        self.ver_velocidad()

    def escala(self, padre, variable, minimo, maximo, al_mover):
        tk.Scale(padre, variable=variable, from_=minimo, to=maximo, orient="horizontal",
                 showvalue=False, command=lambda v: al_mover(), bg=CIAN, troughcolor=TARJETA,
                 activebackground=mezclar(CIAN, "#ffffff", 0.3), highlightthickness=0, bd=0,
                 sliderrelief="flat", sliderlength=22, width=12).pack(fill="x", pady=(4, 0))

    def crear_resultados(self, panel):
        seccion(panel, "RESULTADOS")
        self.tarjetas = {nombre: Tarjeta(panel, nombre) for nombre in ALGORITMOS}
        seccion(panel, "COMPARACIÓN")
        self.grafico = Grafico(panel)
        seccion(panel, "LEYENDA")
        leyenda = tk.Frame(panel, bg=PANEL)
        leyenda.pack(anchor="w", pady=(0, 12))
        for i, (texto, color) in enumerate([("Inicio", CELDAS["S"]), ("Meta", CELDAS["E"]),
                                            ("Pared", CELDAS["#"]), ("Libre", CELDAS["."])]):
            tk.Label(leyenda, bg=color, width=2, highlightbackground=BORDE,
                     highlightthickness=1).grid(row=i // 2, column=(i % 2) * 2, pady=2)
            tk.Label(leyenda, text=texto, bg=PANEL, fg=SUAVE,
                     font=(FUENTE, 9)).grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=(4, 18))

    def crear_barra(self):
        barra = tk.Frame(self.ventana, bg=FONDO)
        barra.grid(row=2, column=0, columnspan=3, sticky="ew", padx=20, pady=(0, 12))
        self.mensaje = tk.Label(barra, text="", bg=FONDO, fg=TEXTO, font=(FUENTE, 9, "bold"))
        self.mensaje.pack(side="left")
        tk.Label(barra, text="Atajos: 1 BFS · 2 Backtracking · 3 A* · C comparar · G crear · Esc limpiar",
                 bg=FONDO, fg=SUAVE, font=(FUENTE, 8)).pack(side="right")
        self.info = tk.Label(barra, text="", bg=FONDO, fg=SUAVE, font=(FUENTE, 9))
        self.info.pack(side="right", padx=20)

    def atajos(self):
        for tecla, nombre in [("1", "BFS"), ("2", "Backtracking"), ("3", "A*")]:
            self.ventana.bind(tecla, lambda e, n=nombre: self.resolver(n))
        self.ventana.bind("c", lambda e: self.comparar())
        self.ventana.bind("g", lambda e: self.crear())
        self.ventana.bind("<Escape>", lambda e: self.limpiar())

    # ---------- Opciones ----------

    def ver_tamano(self):
        n = self.tamano.get() * 2 + 1
        self.texto_tamano.config(text=f"Tamaño: {n} × {n}")

    def ver_velocidad(self):
        self.texto_velocidad.config(text=f"Velocidad: {VELOCIDADES[self.velocidad.get()]}")

    def ver_sonido(self):
        self.sonido.activo = self.con_sonido.get() and bool(self.sonido.rutas)

    def avisar(self, texto, color=TEXTO):
        self.mensaje.config(text=texto, fg=color)

    # ---------- Cargar, generar, abrir y guardar ----------

    def usar(self, filas, nombre):
        # Guardo el laberinto como lista de listas para poder editarlo
        self.laberinto = [list(fila) for fila in filas]
        self.nombre = nombre
        self.dibujar()
        self.sonido.tocar("cargar")
        self.avisar(f"Laberinto cargado: {nombre}")

    def crear(self):
        # Creo el laberinto del modo elegido con el tamaño del deslizador
        modo = self.modo.get()
        n = self.tamano.get() * 2 + 1
        self.usar(MODOS[modo](n), modo)

    def abrir(self):
        ruta = filedialog.askopenfilename(title="Abrir laberinto",
                                          filetypes=[("Laberinto", "*.txt"), ("Todos", "*.*")])
        if not ruta:
            return
        with open(ruta, encoding="utf-8") as archivo:
            filas = [linea.rstrip("\n") for linea in archivo if linea.strip()]
        # Reviso que sea rectangular y que solo use los símbolos válidos
        valido = filas and all(len(f) == len(filas[0]) for f in filas) \
            and all(c in "#.SE" for f in filas for c in f)
        if not valido:
            messagebox.showerror("Archivo no válido",
                                 "El laberinto debe ser rectangular y usar solo # . S E")
            return
        self.usar(filas, ruta.replace("\\", "/").split("/")[-1])

    def guardar(self):
        ruta = filedialog.asksaveasfilename(title="Guardar laberinto", defaultextension=".txt",
                                            filetypes=[("Laberinto", "*.txt")])
        if ruta:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write("\n".join("".join(fila) for fila in self.laberinto) + "\n")
            self.avisar("Laberinto guardado", VERDE)

    # ---------- Tablero ----------

    def dibujar(self):
        # Creo un rectángulo por celda y guardo su id para cambiarle el color luego
        self.cancelar()
        self.lienzo.delete("all")
        self.rects = {}
        filas, columnas = len(self.laberinto), len(self.laberinto[0])
        self.lado = TAM_LIENZO // max(filas, columnas)
        self.lienzo.config(width=columnas * self.lado, height=filas * self.lado)
        hueco = 1 if self.lado > 6 else 0
        for f in range(filas):
            for c in range(columnas):
                x, y = c * self.lado, f * self.lado
                self.rects[(f, c)] = self.lienzo.create_rectangle(
                    x + hueco, y + hueco, x + self.lado - hueco, y + self.lado - hueco,
                    fill=CELDAS[self.laberinto[f][c]], width=0)
        libres = sum(len(fila) - fila.count("#") for fila in self.laberinto)
        self.info.config(text=f"{self.nombre} · {filas}×{columnas} · {libres} celdas libres")
        self.datos = {}
        self.grafico.mostrar({})
        for tarjeta in self.tarjetas.values():
            tarjeta.limpiar()
        self.sucio = False

    def limpiar(self):
        # Quito los colores de la búsqueda, pero conservo el laberinto
        self.cancelar()
        self.lienzo.delete("linea")
        for (f, c), rect in self.rects.items():
            self.lienzo.itemconfig(rect, fill=CELDAS[self.laberinto[f][c]], outline="", width=0)
        self.sucio = False

    def cancelar(self):
        if self.tarea:
            self.ventana.after_cancel(self.tarea)
            self.tarea = None
        self.lienzo.delete("cabeza")

    def pintar(self, celda, color):
        f, c = celda
        # No tapo el inicio ni la meta
        if self.laberinto[f][c] not in "SE":
            self.lienzo.itemconfig(self.rects[celda], fill=color)

    def centro(self, celda, desfase=0):
        f, c = celda
        return c * self.lado + self.lado / 2 + desfase, f * self.lado + self.lado / 2 + desfase

    # ---------- Edición con el mouse ----------

    def elegir(self, nombre, sonar=True):
        self.herramienta = nombre
        for n, boton in self.botones_herramienta.items():
            boton.pintar(CIAN if n == nombre else TARJETA)
        if sonar:
            self.avisar(f"Herramienta: {nombre}. Haz clic o arrastra sobre el tablero.")

    def editar(self, evento):
        f, c = evento.y // self.lado, evento.x // self.lado
        if (f, c) not in self.rects:
            return
        if self.sucio:
            self.limpiar()
        simbolo = HERRAMIENTAS[self.herramienta]
        actual = self.laberinto[f][c]
        if actual == simbolo or (actual in "SE" and simbolo in "#."):
            return
        if simbolo in "SE":
            # Solo puede haber un inicio y una meta: borro el anterior
            for celda, rect in self.rects.items():
                if self.laberinto[celda[0]][celda[1]] == simbolo:
                    self.laberinto[celda[0]][celda[1]] = "."
                    self.lienzo.itemconfig(rect, fill=CELDAS["."])
        self.laberinto[f][c] = simbolo
        self.lienzo.itemconfig(self.rects[(f, c)], fill=CELDAS[simbolo])
        self.sonido.tocar("pared")
        self.nombre = "Editado"
        self.datos = {}
        self.grafico.mostrar({})

    # ---------- Resolver ----------

    def medir(self, nombre):
        # Mido solo el algoritmo, sin contar el dibujo
        inicio = time.perf_counter()
        ruta, explorados = ALGORITMOS[nombre]["funcion"](self.laberinto)
        ms = (time.perf_counter() - inicio) * 1000
        self.tarjetas[nombre].mostrar(ruta, explorados, ms)
        self.datos[nombre] = (None if ruta is None else len(ruta) - 1, len(explorados))
        self.grafico.mostrar(self.datos)
        return ruta, explorados

    def resolver(self, nombre):
        self.limpiar()
        self.sucio = True
        ruta, explorados = self.medir(nombre)
        self.avisar(f"{nombre} explorando...", ALGORITMOS[nombre]["ruta"])
        if self.animar.get():
            self.explorar(nombre, ruta, explorados)
        else:
            for i, celda in enumerate(explorados):
                self.pintar(celda, self.onda(nombre, i, len(explorados)))
            for celda in ruta or []:
                self.pintar(celda, ALGORITMOS[nombre]["camino"])
            self.terminar(nombre, ruta)

    def onda(self, nombre, i, total):
        # Las primeras celdas salen claras y las últimas más intensas
        claro, oscuro = ALGORITMOS[nombre]["onda"]
        return mezclar(claro, oscuro, i / max(1, total - 1))

    def explorar(self, nombre, ruta, explorados, i=0):
        # Más velocidad = menos cuadros = más celdas pintadas por cuadro
        cuadros = {1: 400, 2: 220, 3: 120, 4: 60, 5: 25}[self.velocidad.get()]
        paso = max(1, len(explorados) // cuadros)
        for j in range(i, min(i + paso, len(explorados))):
            self.pintar(explorados[j], self.onda(nombre, j, len(explorados)))
        if (i // paso) % 5 == 0:
            self.sonido.tocar("paso")
        if i + paso < len(explorados):
            self.tarea = self.ventana.after(12, self.explorar, nombre, ruta, explorados, i + paso)
        elif ruta:
            self.tarea = self.ventana.after(150, self.recorrer, nombre, ruta)
        else:
            self.terminar(nombre, ruta)

    def recorrer(self, nombre, ruta, i=0):
        # Avanzo un marcador por la ruta y la voy pintando detrás de él
        color = ALGORITMOS[nombre]["camino"]
        paso = max(1, len(ruta) // 120)
        for celda in ruta[i:i + paso]:
            self.pintar(celda, color)
        self.lienzo.delete("cabeza")
        x, y = self.centro(ruta[min(i + paso, len(ruta) - 1)])
        r = max(3, self.lado * 0.38)
        self.lienzo.create_oval(x - r, y - r, x + r, y + r, fill="#ffffff",
                                outline=color, width=2, tags="cabeza")
        if i + paso < len(ruta):
            self.tarea = self.ventana.after(25, self.recorrer, nombre, ruta, i + paso)
        else:
            self.tarea = self.ventana.after(250, self.terminar, nombre, ruta)

    def terminar(self, nombre, ruta):
        self.lienzo.delete("cabeza")
        self.tarea = None
        if ruta is None:
            self.sonido.tocar("sin_ruta")
            self.avisar(f"{nombre}: no hay ruta a la salida", ROJO)
        else:
            self.sonido.tocar("ruta")
            # Trazo una línea sobre la ruta para que se vea su recorrido aunque cubra mucho
            color = mezclar(ALGORITMOS[nombre]["camino"], "#000000", 0.45)
            puntos = [p for celda in ruta for p in self.centro(celda)]
            self.lienzo.create_line(*puntos, fill=color, width=max(2, self.lado // 4),
                                    capstyle="round", joinstyle="round", tags="linea")
            n = len(ruta) - 1
            self.avisar(f"{nombre} encontró una ruta de {n} {'paso' if n == 1 else 'pasos'}",
                        ALGORITMOS[nombre]["ruta"])
            self.destello(ruta[-1], 6)

    def destello(self, celda, veces):
        # La meta parpadea para celebrar que llegué
        rect = self.rects[celda]
        ancho = 3 if veces % 2 == 0 else 0
        self.lienzo.itemconfig(rect, outline="#ffffff", width=ancho)
        if veces > 0:
            self.tarea = self.ventana.after(140, self.destello, celda, veces - 1)

    def comparar(self):
        # Dibujo las tres rutas como líneas paralelas para verlas a la vez
        self.limpiar()
        self.sucio = True
        desfases = {"Backtracking": 0, "A*": self.lado * 0.18, "BFS": -self.lado * 0.18}
        ancho = max(2, self.lado // 5)
        alguna = False
        for nombre in ["Backtracking", "A*", "BFS"]:
            ruta, _ = self.medir(nombre)
            if ruta:
                alguna = True
                puntos = [p for celda in ruta for p in self.centro(celda, desfases[nombre])]
                self.lienzo.create_line(*puntos, fill=ALGORITMOS[nombre]["ruta"], width=ancho,
                                        capstyle="round", joinstyle="round", tags="linea")
        if alguna:
            self.sonido.tocar("ruta")
            pasos = " · ".join(f"{n}: {self.datos[n][0]}" for n in ALGORITMOS)
            self.avisar(f"Pasos de cada ruta → {pasos}", CIAN)
        else:
            self.sonido.tocar("sin_ruta")
            self.avisar("Ningún algoritmo encontró ruta: no hay salida", ROJO)


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()
