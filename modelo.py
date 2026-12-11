import pyxel
from constantes import INGREDIENTES_CORTABLES, RECETAS, SPRITES
from fuente import FuentePequena


class Ingrediente:
    """Representa una unidad de ingrediente crudo, cortado o procesado."""

    def __init__(self, nombre):
        self._nombre = nombre
        self._estado = "entero"

    @property
    def nombre(self):
        return self._nombre

    @property
    def estado(self):
        return self._estado

    def cortar(self):
        """Corta el ingrediente si admite corte y sigue entero."""
        if self._nombre in INGREDIENTES_CORTABLES and self._estado == "entero":
            self._estado = "cortado"

    def procesar(self, tipo_aparato):
        """Tritura o cocina el ingrediente si no formó una receta válida."""
        self._estado = "triturado" if tipo_aparato == "batidora" else "cocinado"

    def clave(self):
        """Devuelve la tupla (nombre, estado) para validar recetas."""
        return (self._nombre, self._estado)

    def dibujar(self, x, y):
        """Dibuja el icono 16x16 del ingrediente centrado en (x, y)."""
        u, v = SPRITES[self._nombre]
        pyxel.blt(x - 8, y - 8, 0, u, v, 16, 16, 0)
        if self._estado == "cortado":
            pyxel.rect(x + 2, y + 2, 5, 6, 0)
            FuentePequena.escribir(x + 3, y + 3, "C", 11)
        elif self._estado in ("triturado", "cocinado"):
            pyxel.rect(x + 2, y + 2, 5, 6, 0)
            FuentePequena.escribir(x + 3, y + 3, "X", 8)


class Plato:
    """Contenedor que transporta ingredientes o una receta terminada."""

    def __init__(self):
        self._ingredientes = []
        self._preparacion = None

    @property
    def ingredientes(self):
        return self._ingredientes

    @property
    def preparacion(self):
        return self._preparacion

    @property
    def esta_vacio(self):
        return len(self._ingredientes) == 0 and self._preparacion is None

    def agregar_ingrediente(self, ingrediente):
        """Añade un ingrediente al plato si aún no contiene una receta lista."""
        if self._preparacion is None:
            self._ingredientes.append(ingrediente)

    def establecer_preparacion(self, id_receta):
        """Sustituye los ingredientes por la receta terminada."""
        self._ingredientes = []
        self._preparacion = id_receta

    def transferir_a(self, otro_plato):
        """Vacía los ingredientes de este plato sobre otro plato."""
        if otro_plato.preparacion is not None or self._preparacion is not None:
            return
        for ing in self._ingredientes:
            otro_plato.agregar_ingrediente(ing)
        self._ingredientes = []

    def vaciar(self):
        """Deja el plato vacío."""
        self._ingredientes = []
        self._preparacion = None

    def dibujar(self, x, y):
        """Dibuja el icono del plato (0, 16) y el ingrediente o receta encima."""
        u, v = SPRITES["plato"]
        pyxel.blt(x - 8, y - 8, 0, u, v, 16, 16, 0)

        if self._preparacion is not None:
            colores = {"gazpacho": 8, "tortilla": 10, "huevos_rotos": 9}
            etiquetas = {"gazpacho": "GAZ", "tortilla": "TOR", "huevos_rotos": "HUE"}
            pyxel.rect(x - 6, y - 3, 13, 6, colores.get(self._preparacion, 11))
            FuentePequena.escribir(x - 5, y - 2, etiquetas.get(self._preparacion, "OK"), 0)
        elif self._ingredientes:
            self._ingredientes[-1].dibujar(x, y)


class Pedido:
    """Comanda activa en el tablero superior con la receta completa."""

    def __init__(self, id_receta):
        datos = RECETAS[id_receta]
        self._id_receta = id_receta
        self._nombre = datos["nombre"]
        self._puntos = datos["puntos"]
        self._penalizacion = datos["penalizacion"]
        self._tiempo_total = datos["tiempo"]
        self._tiempo_restante = datos["tiempo"]

    @property
    def id_receta(self):
        return self._id_receta

    @property
    def puntos(self):
        return self._puntos

    @property
    def penalizacion(self):
        return self._penalizacion

    @property
    def expirado(self):
        return self._tiempo_restante <= 0

    def actualizar(self):
        """Descuenta un fotograma del tiempo restante del pedido."""
        self._tiempo_restante = max(0, self._tiempo_restante - 1)

    def dibujar(self, x, y):
        """Dibuja la tarjeta de comanda con receta completa, aparato y barra."""
        pyxel.rect(x, y, 47, 31, 7)
        pyxel.rectb(x, y, 47, 31, 0)
        pyxel.rect(x, y, 47, 6, 9)
        FuentePequena.escribir(x + 1, y + 1, self._nombre[:11], 0)

        # Lista completa de ingredientes requeridos
        datos = RECETAS[self._id_receta]
        for idx, (ing, est) in enumerate(datos["req"]):
            etiqueta = f"{ing.upper()}(C)" if est == "cortado" else ing.upper()
            FuentePequena.escribir(x + 1, y + 7 + idx * 5, etiqueta[:11], 0)

        # Electrodoméstico necesario para preparar la receta
        y_ap = y + 7 + len(datos["req"]) * 5
        FuentePequena.escribir(x + 1, y_ap, f">{datos['aparato'].upper()}", 1)

        # Barra de progreso de tiempo restante
        ratio = self._tiempo_restante / self._tiempo_total
        ancho = int(45 * ratio)
        color = 11 if ratio > 0.5 else (10 if ratio > 0.25 else 8)
        pyxel.rect(x + 1, y + 28, ancho, 2, color)