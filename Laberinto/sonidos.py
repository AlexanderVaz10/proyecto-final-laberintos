import math
import os
import struct
import tempfile
import wave

# winsound solo existe en Windows; en otro sistema la app funciona en silencio
try:
    import winsound
except ImportError:
    winsound = None

TASA = 22050
CARPETA = os.path.join(tempfile.gettempdir(), "laberinto_sonidos")

# Cada sonido es una lista de notas (frecuencia en Hz, duración en segundos)
NOTAS = {
    "clic": [(880, 0.035)],
    "pared": [(240, 0.03)],
    "cargar": [(330, 0.05), (440, 0.05), (660, 0.07)],
    "paso": [(1200, 0.012)],
    "ruta": [(523, 0.08), (659, 0.08), (784, 0.08), (1047, 0.18)],
    "sin_ruta": [(392, 0.12), (311, 0.12), (233, 0.25)],
}


def crear_wav(ruta, notas, volumen=0.35):
    # Escribo cada nota como una onda senoidal con entrada y salida suaves
    muestras = bytearray()
    for frecuencia, duracion in notas:
        total = int(TASA * duracion)
        borde = max(1, int(total * 0.15))
        for i in range(total):
            envolvente = min(1, i / borde, (total - i) / borde)
            valor = volumen * envolvente * math.sin(2 * math.pi * frecuencia * i / TASA)
            muestras += struct.pack("<h", int(valor * 32767))
    with wave.open(ruta, "wb") as archivo:
        archivo.setnchannels(1)
        archivo.setsampwidth(2)
        archivo.setframerate(TASA)
        archivo.writeframes(bytes(muestras))


class Sonido:
    def __init__(self):
        self.activo = winsound is not None
        self.rutas = {}
        if winsound is None:
            return
        # Genero los archivos una sola vez y luego solo los reproduzco
        os.makedirs(CARPETA, exist_ok=True)
        for nombre, notas in NOTAS.items():
            ruta = os.path.join(CARPETA, nombre + ".wav")
            if not os.path.exists(ruta):
                crear_wav(ruta, notas)
            self.rutas[nombre] = ruta

    def tocar(self, nombre):
        if self.activo and nombre in self.rutas:
            # SND_ASYNC: suena sin congelar la ventana
            winsound.PlaySound(self.rutas[nombre],
                               winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
