import random
import pyxel

# =============================================================================
# CONSTANTES DEL JUEGO (SEGÚN ESPECIFICACIÓN DEL PROYECTO UC3M)
# =============================================================================
ANCHO_PANTALLA = 192
ALTO_PANTALLA = 176
ALTO_TABLERO = 32
TAM_CASILLA = 16
COLS = 12
FILAS = 9
FPS = 30
ESCALA_PANTALLA = 4

# Tiempos, límites y reglas de puntuación
DURACION_SERVICIO = 180 * FPS       # 3 minutos por servicio
RETRASO_PRIMER_PEDIDO = 3 * FPS     # Primer pedido a los 3 segundos
MAX_PEDIDOS_ACTIVOS = 3             # Máximo 3 comandas simultáneas
MAX_FALLOS = 3                      # Game Over al llegar a 3 fallos
PEDIDOS_NIVEL_1 = 4                 # 4 pedidos en nivel 1 (+1 por nivel)

INGREDIENTES_CORTABLES = ("cebolla", "chorizo", "tomate", "patata")

# Definición fija de recetas: ingredientes requeridos, aparato, puntos y tiempos
RECETAS = {
    "gazpacho": {
        "nombre": "GAZPACHO",
        "aparato": "batidora",
        "req": [("tomate", "cortado"), ("cebolla", "cortado")],
        "puntos": 10,
        "penalizacion": 5,
        "tiempo": 48 * FPS,
    },
    "tortilla": {
        "nombre": "TORTILLA",
        "aparato": "sarten",
        "req": [("patata", "cortado"), ("cebolla", "cortado"), ("huevo", "entero")],
        "puntos": 12,
        "penalizacion": 6,
        "tiempo": 60 * FPS,
    },
    "huevos_rotos": {
        "nombre": "HUEVOS ROTOS",
        "aparato": "sarten",
        "req": [("patata", "cortado"), ("huevo", "entero"), ("chorizo", "cortado")],
        "puntos": 12,
        "penalizacion": 6,
        "tiempo": 60 * FPS,
    },
}

# Distribución exacta de la cocina (Figura 1 del documento, 12x9 casillas)
# c: Cebolla, h: Huevo, z: Chorizo, t: Tomate, p: Patata
# E: Encimera libre, T: Tabla de cortar, M: Batidora, F: Sartén
# D: Mostrador entrega, P: Pared, S: Superficie de paso, B: Cubo de basura, L: Platos
MAPA_COCINA = [
    "chzETEMEEEED",
    "............",
    "............",
    "............",
    "PSPSPBPSPPSP",
    "............",
    "............",
    "............",
    "tpEEETEFEELE",
]


# =============================================================================
# UTILIDAD DE TEXTO PEQUEÑO (3x4 PÍXELES)
# =============================================================================

class FuentePequena:
    """Renderizador de texto compacto (3x4 px por carácter) sin dibujos."""

    GLIFOS = {
        "A": ("010", "101", "111", "101"),
        "B": ("110", "111", "101", "110"),
        "C": ("011", "100", "100", "011"),
        "D": ("110", "101", "101", "110"),
        "E": ("111", "110", "100", "111"),
        "F": ("111", "110", "100", "100"),
        "G": ("011", "100", "101", "011"),
        "H": ("101", "101", "111", "101"),
        "I": ("111", "010", "010", "111"),
        "J": ("001", "001", "101", "010"),
        "K": ("101", "110", "101", "101"),
        "L": ("100", "100", "100", "111"),
        "M": ("101", "111", "111", "101"),
        "N": ("110", "101", "101", "101"),
        "O": ("010", "101", "101", "010"),
        "P": ("110", "101", "110", "100"),
        "Q": ("010", "101", "111", "011"),
        "R": ("110", "101", "110", "101"),
        "S": ("011", "100", "010", "110"),
        "T": ("111", "010", "010", "010"),
        "U": ("101", "101", "101", "111"),
        "V": ("101", "101", "101", "010"),
        "W": ("101", "101", "111", "101"),
        "X": ("101", "010", "010", "101"),
        "Y": ("101", "101", "010", "010"),
        "Z": ("111", "001", "010", "111"),
        "0": ("111", "101", "101", "111"),
        "1": ("010", "110", "010", "111"),
        "2": ("110", "001", "010", "111"),
        "3": ("110", "010", "001", "110"),
        "4": ("101", "111", "001", "001"),
        "5": ("111", "110", "001", "110"),
        "6": ("011", "110", "101", "111"),
        "7": ("111", "001", "010", "010"),
        "8": ("111", "111", "101", "111"),
        "9": ("111", "101", "011", "001"),
        ":": ("000", "010", "000", "010"),
        "/": ("001", "010", "010", "100"),
        "-": ("000", "000", "111", "000"),
        "+": ("000", "010", "111", "010"),
        ">": ("100", "010", "010", "100"),
        "(": ("010", "100", "100", "010"),
        ")": ("010", "001", "001", "010"),
        ".": ("000", "000", "000", "010"),
        " ": ("000", "000", "000", "000"),
    }

    @classmethod
    def escribir(cls, x, y, texto, color):
        """Dibuja una cadena usando glifos de 3x4 píxeles con paso de 4 px."""
        cursor_x = x
        for car in texto.upper():
            patron = cls.GLIFOS.get(car, cls.GLIFOS[" "])
            for fila_idx, fila_bits in enumerate(patron):
                for col_idx, bit in enumerate(fila_bits):
                    if bit == "1":
                        pyxel.pset(cursor_x + col_idx, y + fila_idx, color)
            cursor_x += 4


# =============================================================================
# MODELO DE INGREDIENTES, PLATOS Y PEDIDOS
# =============================================================================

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

    def color(self):
        """Devuelve el color representativo según tipo y estado."""
        colores = {
            "cebolla": 14,
            "huevo": 10,
            "chorizo": 8,
            "tomate": 8,
            "patata": 9,
        }
        if self._estado in ("triturado", "cocinado"):
            return 4
        return colores.get(self._nombre, 13)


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
        """Representa el plato mediante un bloque rectangular liso sin dibujos."""
        pyxel.rect(x - 3, y - 3, 6, 6, 7)
        pyxel.rectb(x - 3, y - 3, 6, 6, 0)
        if self._preparacion is not None:
            colores_plato = {"gazpacho": 8, "tortilla": 10, "huevos_rotos": 9}
            pyxel.rect(x - 1, y - 1, 2, 2, colores_plato.get(self._preparacion, 11))
        elif self._ingredientes:
            pyxel.rect(x - 1, y - 1, 2, 2, self._ingredientes[-1].color())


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
        """Dibuja la tarjeta de comanda con letras pequeñas y barra de tiempo."""
        pyxel.rect(x, y, 47, 31, 7)
        pyxel.rectb(x, y, 47, 31, 0)
        pyxel.rect(x, y, 47, 6, 9)
        FuentePequena.escribir(x + 1, y + 1, self._nombre[:11], 0)

        # Ingredientes requeridos con texto pequeño
        datos = RECETAS[self._id_receta]
        for idx, (ing, est) in enumerate(datos["req"]):
            etiqueta = f"{ing.upper()}(C)" if est == "cortado" else ing.upper()
            FuentePequena.escribir(x + 1, y + 7 + idx * 5, etiqueta[:11], 0)

        # Electrodoméstico necesario
        y_ap = y + 7 + len(datos["req"]) * 5
        FuentePequena.escribir(x + 1, y_ap, f">{datos['aparato'].upper()}", 1)

        # Barra de tiempo restante
        ratio = self._tiempo_restante / self._tiempo_total
        ancho = int(45 * ratio)
        color = 11 if ratio > 0.5 else (10 if ratio > 0.25 else 8)
        pyxel.rect(x + 1, y + 28, ancho, 2, color)


# =============================================================================
# ENTIDADES: CHEFS Y ESTACIONES DE LA COCINA
# =============================================================================

class Entidad:
    """Clase base para cualquier objeto con posición y caja de colisión."""

    def __init__(self, x, y, w, h):
        self._x = x
        self._y = y
        self._w = w
        self._h = h

    def colisiona(self, ox, oy, ow, oh):
        """Comprueba solapamiento rectangular (AABB)."""
        return (
            ox < self._x + self._w
            and ox + ow > self._x
            and oy < self._y + self._h
            and oy + oh > self._y
        )


class Chef(Entidad):
    """Personaje jugable representado por un bloque liso con etiqueta."""

    def __init__(self, x, y, color_bloque, etiqueta, controles):
        super().__init__(x, y, 12, 12)
        self._color_bloque = color_bloque
        self._etiqueta = etiqueta
        self._controles = controles
        self._velocidad = 2
        self._dir_x = 0
        self._dir_y = 1
        self._plato = None

    @property
    def plato(self):
        return self._plato

    @plato.setter
    def plato(self, nuevo_plato):
        self._plato = nuevo_plato

    def actualizar(self, cocina):
        """Gestiona desplazamiento en 4 direcciones e interacción contextual."""
        dx, dy = 0, 0
        if pyxel.btn(self._controles["izq"]):
            dx = -self._velocidad
            self._dir_x, self._dir_y = -1, 0
        if pyxel.btn(self._controles["der"]):
            dx = self._velocidad
            self._dir_x, self._dir_y = 1, 0
        if pyxel.btn(self._controles["arr"]):
            dy = -self._velocidad
            self._dir_x, self._dir_y = 0, -1
        if pyxel.btn(self._controles["aba"]):
            dy = self._velocidad
            self._dir_x, self._dir_y = 0, 1

        self._mover(dx, dy, cocina)

        if pyxel.btnp(self._controles["accion"]):
            estacion = self.obtener_estacion_objetivo(cocina)
            if estacion is not None:
                estacion.interactuar(self)

    def _mover(self, dx, dy, cocina):
        """Mueve al chef eje por eje evitando atravesar estaciones o paredes."""
        nx = max(0, min(ANCHO_PANTALLA - self._w, self._x + dx))
        if not cocina.colisiona_solido(nx, self._y, self._w, self._h):
            self._x = nx

        ny = max(ALTO_TABLERO, min(ALTO_PANTALLA - self._h, self._y + dy))
        if not cocina.colisiona_solido(self._x, ny, self._w, self._h):
            self._y = ny

    def obtener_estacion_objetivo(self, cocina):
        """Devuelve la estación situada justo delante del chef."""
        cx = self._x + self._w // 2
        cy = self._y + self._h // 2

        for dist in (8, 12, 16):
            tx = cx + self._dir_x * dist
            ty = cy + self._dir_y * dist
            est = cocina.obtener_estacion(
                tx // TAM_CASILLA, (ty - ALTO_TABLERO) // TAM_CASILLA
            )
            if est is not None and not isinstance(est, Pared):
                return est
        return None

    def dibujar(self):
        """Dibuja al chef como un cuadrado liso con letra pequeña y su plato."""
        pyxel.rect(self._x, self._y, self._w, self._h, self._color_bloque)
        pyxel.rectb(self._x, self._y, self._w, self._h, 0)
        FuentePequena.escribir(self._x + 3, self._y + 4, self._etiqueta, 7)

        if self._plato is not None:
            px = self._x + 6 + self._dir_x * 7
            py = self._y + 6 + self._dir_y * 7
            self._plato.dibujar(px, py)


class Estacion(Entidad):
    """Clase base para cualquier casilla fija de encimera o barra central."""

    def __init__(self, col, fila, etiqueta_l1="", etiqueta_l2="", color_fondo=4, color_borde=9):
        super().__init__(
            col * TAM_CASILLA,
            ALTO_TABLERO + fila * TAM_CASILLA,
            TAM_CASILLA,
            TAM_CASILLA,
        )
        self._etiqueta_l1 = etiqueta_l1
        self._etiqueta_l2 = etiqueta_l2
        self._color_fondo = color_fondo
        self._color_borde = color_borde

    def interactuar(self, chef):
        """Acción ejecutada al pulsar la tecla de acción frente a la estación."""

    def _dibujar_nombre_casilla(self, color_texto=7):
        """Escribe el nombre entero con letras pequeñas dentro de la casilla."""
        if self._etiqueta_l1 and self._etiqueta_l2:
            FuentePequena.escribir(self._x + 1, self._y + 3, self._etiqueta_l1, color_texto)
            FuentePequena.escribir(self._x + 1, self._y + 9, self._etiqueta_l2, color_texto)
        elif self._etiqueta_l1:
            FuentePequena.escribir(self._x + 1, self._y + 6, self._etiqueta_l1, color_texto)

    def dibujar(self, resaltada=False):
        """Dibuja la casilla lisa con su borde de selección."""
        pyxel.rect(self._x, self._y, self._w, self._h, self._color_fondo)
        pyxel.rect(self._x + 1, self._y + 1, self._w - 2, self._h - 2, self._color_borde)
        pyxel.rectb(self._x, self._y, self._w, self._h, 7 if resaltada else 0)


class Pared(Estacion):
    """Separador sólido de la barra central."""

    def __init__(self, col, fila):
        super().__init__(col, fila, color_fondo=5, color_borde=13)


class Superficie(Estacion):
    """Encimera libre sin texto donde puede dejarse o recogerse un plato."""

    def __init__(self, col, fila, l1="", l2="", color_fondo=4, color_borde=9, color_texto=15):
        super().__init__(col, fila, l1, l2, color_fondo, color_borde)
        self._color_texto = color_texto
        self._plato = None

    def interactuar(self, chef):
        """Permite dejar un plato, cogerlo o trasvasar ingredientes entre platos."""
        if chef.plato is None and self._plato is not None:
            chef.plato = self._plato
            self._plato = None
        elif chef.plato is not None and self._plato is None:
            self._plato = chef.plato
            chef.plato = None
        elif chef.plato is not None and self._plato is not None and not chef.plato.esta_vacio:
            chef.plato.transferir_a(self._plato)

    def dibujar(self, resaltada=False):
        """Dibuja la superficie lisa y el plato apoyado si lo hay."""
        super().dibujar(resaltada)
        if self._plato is not None:
            self._plato.dibujar(self._x + 8, self._y + 8)
        else:
            self._dibujar_nombre_casilla(self._color_texto)


class SuperficiePaso(Superficie):
    """Superficie compartida en la barra central para intercambiar platos."""

    def __init__(self, col, fila):
        super().__init__(col, fila, l1="PASO", l2="", color_fondo=9, color_borde=15, color_texto=0)


class Cajon(Estacion):
    """Fuente ilimitada de un ingrediente crudo concreto."""

    def __init__(self, col, fila, nombre_ingrediente, l1, l2):
        super().__init__(col, fila, l1, l2, color_fondo=4, color_borde=1)
        self._nombre_ingrediente = nombre_ingrediente

    def interactuar(self, chef):
        """Añade una unidad del ingrediente al plato que lleva el chef."""
        if chef.plato is not None:
            chef.plato.agregar_ingrediente(Ingrediente(self._nombre_ingrediente))
            pyxel.play(0, 0)

    def dibujar(self, resaltada=False):
        """Dibuja el cajón con solo el nombre completo en letra pequeña."""
        super().dibujar(resaltada)
        self._dibujar_nombre_casilla(10)


class TablaCortar(Estacion):
    """Corta todos los ingredientes cortables depositados desde un plato."""

    def __init__(self, col, fila):
        super().__init__(col, fila, "TAB", "LA", color_fondo=4, color_borde=7)
        self._ingredientes = []

    def interactuar(self, chef):
        """Deposita ingredientes para cortarlos o los devuelve al plato vacío."""
        if chef.plato is None:
            return
        if not chef.plato.esta_vacio and not self._ingredientes and chef.plato.preparacion is None:
            for ing in chef.plato.ingredientes:
                ing.cortar()
                self._ingredientes.append(ing)
            chef.plato.vaciar()
            pyxel.play(0, 0)
        elif chef.plato.esta_vacio and self._ingredientes:
            for ing in self._ingredientes:
                chef.plato.agregar_ingrediente(ing)
            self._ingredientes = []

    def dibujar(self, resaltada=False):
        """Dibuja la tabla de cortar como casilla lisa con texto pequeño."""
        super().dibujar(resaltada)
        if self._ingredientes:
            FuentePequena.escribir(self._x + 1, self._y + 6, "CORT", 0)
        else:
            self._dibujar_nombre_casilla(0)


class Aparato(Estacion):
    """Electrodoméstico que transforma un conjunto de ingredientes."""

    def __init__(self, col, fila, tipo_aparato, l1, l2, color_aparato):
        super().__init__(col, fila, l1, l2, color_fondo=4, color_borde=color_aparato)
        self._tipo_aparato = tipo_aparato
        self._contenido_ingredientes = []
        self._preparacion_lista = None

    def interactuar(self, chef):
        """Introduce los ingredientes del plato o extrae la preparación resultante."""
        if chef.plato is None:
            return
        esta_vacio = not self._contenido_ingredientes and self._preparacion_lista is None

        if not chef.plato.esta_vacio and esta_vacio and chef.plato.preparacion is None:
            self._procesar(chef.plato.ingredientes)
            chef.plato.vaciar()
            pyxel.play(0, 1)
        elif chef.plato.esta_vacio and not esta_vacio:
            if self._preparacion_lista is not None:
                chef.plato.establecer_preparacion(self._preparacion_lista)
                self._preparacion_lista = None
            else:
                for ing in self._contenido_ingredientes:
                    chef.plato.agregar_ingrediente(ing)
                self._contenido_ingredientes = []

    def _procesar(self, ingredientes):
        """Comprueba si los ingredientes coinciden exactamente con una receta."""
        claves = sorted(ing.clave() for ing in ingredientes)
        for id_receta, datos in RECETAS.items():
            if datos["aparato"] == self._tipo_aparato and sorted(datos["req"]) == claves:
                self._preparacion_lista = id_receta
                return
        for ing in ingredientes:
            ing.procesar(self._tipo_aparato)
            self._contenido_ingredientes.append(ing)

    def dibujar(self, resaltada=False):
        """Dibuja el aparato como bloque liso indicando su nombre o estado."""
        super().dibujar(resaltada)
        if self._preparacion_lista is not None:
            FuentePequena.escribir(self._x + 1, self._y + 6, "LIST", 11)
        elif self._contenido_ingredientes:
            FuentePequena.escribir(self._x + 1, self._y + 6, "MAL", 8)
        else:
            self._dibujar_nombre_casilla(7)


class Batidora(Aparato):
    """Batidora situada en la zona superior (para gazpacho)."""

    def __init__(self, col, fila):
        super().__init__(col, fila, "batidora", "BATI", "DORA", color_aparato=12)


class Sarten(Aparato):
    """Sartén situada en la zona inferior (para tortilla y huevos rotos)."""

    def __init__(self, col, fila):
        super().__init__(col, fila, "sarten", "SAR", "TEN", color_aparato=0)


class PilaPlatos(Estacion):
    """Fuente ilimitada de platos vacíos en la zona del Chef 2."""

    def __init__(self, col, fila):
        super().__init__(col, fila, "PLA", "TOS", color_fondo=4, color_borde=7)

    def interactuar(self, chef):
        """Entrega un plato vacío si el chef tiene las manos libres."""
        if chef.plato is None:
            chef.plato = Plato()

    def dibujar(self, resaltada=False):
        """Dibuja la pila de platos como bloque liso."""
        super().dibujar(resaltada)
        self._dibujar_nombre_casilla(1)


class Basura(Estacion):
    """Cubo de basura compartido que vacía el plato sin destruirlo."""

    def __init__(self, col, fila):
        super().__init__(col, fila, "BAS", "URA", color_fondo=5, color_borde=0)

    def interactuar(self, chef):
        """Vacía el contenido del plato que lleva el chef."""
        if chef.plato is not None and not chef.plato.esta_vacio:
            chef.plato.vaciar()

    def dibujar(self, resaltada=False):
        """Dibuja el cubo de basura como bloque liso."""
        super().dibujar(resaltada)
        self._dibujar_nombre_casilla(8)


class MostradorEntrega(Estacion):
    """Mostrador de la zona superior donde la Chef 1 sirve los pedidos."""

    def __init__(self, col, fila, gestor_pedidos):
        super().__init__(col, fila, "ENT", "REGA", color_fondo=9, color_borde=11)
        self._gestor = gestor_pedidos

    def interactuar(self, chef):
        """Entrega el plato lleno y lo hace desaparecer."""
        if chef.plato is not None and not chef.plato.esta_vacio:
            exito = self._gestor.entregar_plato(chef.plato)
            pyxel.play(0, 2 if exito else 3)
            chef.plato = None

    def dibujar(self, resaltada=False):
        """Dibuja el mostrador de entrega como bloque liso."""
        super().dibujar(resaltada)
        self._dibujar_nombre_casilla(0)


# =============================================================================
# GESTIÓN DE COCINA, PEDIDOS Y BUCLE PRINCIPAL
# =============================================================================

class Cocina:
    """Construye y dibuja el escenario a partir de MAPA_COCINA."""

    def __init__(self, gestor_pedidos):
        self._estaciones = {}
        self._cargar_mapa(gestor_pedidos)

    def _cargar_mapa(self, gestor_pedidos):
        """Recorre la matriz MAPA_COCINA e instancia cada estación."""
        for fila, linea in enumerate(MAPA_COCINA):
            for col, simb in enumerate(linea):
                est = self._crear_estacion(simb, col, fila, gestor_pedidos)
                if est is not None:
                    self._estaciones[(col, fila)] = est

    def _crear_estacion(self, simb, col, fila, gestor_pedidos):
        """Crea la instancia correspondiente a cada símbolo del mapa."""
        mapa_cajones = {
            "c": ("cebolla", "CEBO", "LLA"),
            "h": ("huevo", "HUE", "VO"),
            "z": ("chorizo", "CHO", "RIZO"),
            "t": ("tomate", "TOM", "ATE"),
            "p": ("patata", "PAT", "ATA"),
        }
        if simb in mapa_cajones:
            nombre, l1, l2 = mapa_cajones[simb]
            return Cajon(col, fila, nombre, l1, l2)
        constructores = {
            "E": lambda: Superficie(col, fila),
            "S": lambda: SuperficiePaso(col, fila),
            "P": lambda: Pared(col, fila),
            "B": lambda: Basura(col, fila),
            "T": lambda: TablaCortar(col, fila),
            "M": lambda: Batidora(col, fila),
            "F": lambda: Sarten(col, fila),
            "L": lambda: PilaPlatos(col, fila),
            "D": lambda: MostradorEntrega(col, fila, gestor_pedidos),
        }
        return constructores[simb]() if simb in constructores else None

    def obtener_estacion(self, col, fila):
        """Devuelve la estación en (col, fila) o None si es suelo."""
        return self._estaciones.get((col, fila))

    def colisiona_solido(self, x, y, w, h):
        """Comprueba si un rectángulo choca con alguna estación o pared."""
        return any(est.colisiona(x, y, w, h) for est in self._estaciones.values())

    def dibujar(self, estaciones_resaltadas):
        """Dibuja el suelo ajedrezado de ambas zonas y todas las estaciones."""
        for fila in range(FILAS):
            for col in range(COLS):
                color = 15 if (fila + col) % 2 == 0 else 7
                pyxel.rect(
                    col * TAM_CASILLA,
                    ALTO_TABLERO + fila * TAM_CASILLA,
                    TAM_CASILLA,
                    TAM_CASILLA,
                    color,
                )
        for est in self._estaciones.values():
            est.dibujar(resaltada=(est in estaciones_resaltadas))


class GestorPedidos:
    """Controla la generación de comandas, la puntuación, los fallos y niveles."""

    def __init__(self):
        self._puntos = 0
        self._fallos = 0
        self._nivel = 1
        self._pedidos_activos = []
        self._tiempos_llegada = []
        self._programar_nivel()

    @property
    def puntos(self):
        return self._puntos

    @property
    def fallos(self):
        return self._fallos

    @property
    def nivel(self):
        return self._nivel

    @property
    def game_over(self):
        return self._fallos >= MAX_FALLOS

    def _programar_nivel(self):
        """Calcula los instantes uniformes de llegada de pedidos del nivel."""
        total = PEDIDOS_NIVEL_1 + (self._nivel - 1)
        self._pedidos_activos = []
        intervalo = (DURACION_SERVICIO - RETRASO_PRIMER_PEDIDO) // max(1, total)
        self._tiempos_llegada = [
            RETRASO_PRIMER_PEDIDO + i * intervalo for i in range(total)
        ]

    def siguiente_nivel(self):
        """Avanza de nivel manteniendo puntuación y fallos acumulados."""
        self._nivel += 1
        self._programar_nivel()

    def actualizar(self, tiempo_transcurrido):
        """Genera nuevos pedidos si hay hueco y descuenta el tiempo de los activos."""
        while (
            self._tiempos_llegada
            and tiempo_transcurrido >= self._tiempos_llegada[0]
            and len(self._pedidos_activos) < MAX_PEDIDOS_ACTIVOS
        ):
            self._tiempos_llegada.pop(0)
            id_receta = random.choice(list(RECETAS.keys()))
            self._pedidos_activos.append(Pedido(id_receta))

        activos = []
        for pedido in self._pedidos_activos:
            pedido.actualizar()
            if pedido.expirado:
                self._fallos += 1
                self._puntos = max(0, self._puntos - pedido.penalizacion)
                pyxel.play(0, 3)
            else:
                activos.append(pedido)
        self._pedidos_activos = activos

    def entregar_plato(self, plato):
        """Valida un plato entregado en el mostrador; devuelve True si acierta."""
        for idx, pedido in enumerate(self._pedidos_activos):
            if plato.preparacion == pedido.id_receta:
                self._puntos += pedido.puntos
                self._pedidos_activos.pop(idx)
                return True
        self._fallos += 1
        return False

    def dibujar_tablero(self, tiempo_restante):
        """Dibuja el tablero superior (192x32 px) con letras pequeñas."""
        pyxel.rect(0, 0, ANCHO_PANTALLA, ALTO_TABLERO, 4)

        for idx, pedido in enumerate(self._pedidos_activos):
            pedido.dibujar(idx * 48, 0)

        seg = tiempo_restante // FPS
        mins, segs = divmod(seg, 60)
        pyxel.rect(144, 0, 48, 32, 0)
        pyxel.rectb(144, 0, 48, 32, 9)
        FuentePequena.escribir(146, 4, f"{mins:02d}:{segs:02d} NV{self._nivel}", 10)
        FuentePequena.escribir(146, 13, f"PTS:{self._puntos}", 11)
        FuentePequena.escribir(146, 22, f"FALLOS:{self._fallos}/{MAX_FALLOS}", 8)


class JuegoServiceRush:
    """Clase principal que coordina pantallas, chefs, cocina y bucle de Pyxel."""

    def __init__(self):
        pyxel.init(
            ANCHO_PANTALLA,
            ALTO_PANTALLA,
            title="Service Rush",
            fps=FPS,
            display_scale=ESCALA_PANTALLA,
        )
        self._configurar_sonidos()
        self._en_inicio = True
        self._reiniciar_partida()
        pyxel.run(self.update, self.draw)

    def _configurar_sonidos(self):
        """Define efectos de sonido retro para cortar, cocinar, servir y fallar."""
        pyxel.sounds[0].set("c3e3", "p", "6", "n", 8)
        pyxel.sounds[1].set("c3e3g3", "t", "6", "n", 10)
        pyxel.sounds[2].set("c3e3g3c4", "t", "7", "n", 14)
        pyxel.sounds[3].set("g2d2", "n", "7", "f", 16)

    def _reiniciar_partida(self):
        """Reinicia puntuación, fallos y nivel a sus valores iniciales."""
        self._gestor = GestorPedidos()
        self._iniciar_servicio()

    def _iniciar_servicio(self):
        """Prepara la cocina y coloca a los dos chefs en el centro de su zona."""
        self._cocina = Cocina(self._gestor)
        controles_c1 = {
            "arr": pyxel.KEY_W,
            "aba": pyxel.KEY_S,
            "izq": pyxel.KEY_A,
            "der": pyxel.KEY_D,
            "accion": pyxel.KEY_LSHIFT,
        }
        controles_c2 = {
            "arr": pyxel.KEY_UP,
            "aba": pyxel.KEY_DOWN,
            "izq": pyxel.KEY_LEFT,
            "der": pyxel.KEY_RIGHT,
            "accion": pyxel.KEY_RSHIFT,
        }
        self._chefs = [
            Chef(90, ALTO_TABLERO + 2 * TAM_CASILLA + 2, 12, "C1", controles_c1),
            Chef(90, ALTO_TABLERO + 6 * TAM_CASILLA + 2, 8, "C2", controles_c2),
        ]
        self._tiempo_restante = DURACION_SERVICIO
        self._fin_servicio = False

    def update(self):
        """Actualiza el estado del juego en cada fotograma."""
        if self._en_inicio:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                self._en_inicio = False
            return

        if self._gestor.game_over:
            if pyxel.btnp(pyxel.KEY_R):
                self._reiniciar_partida()
            return

        if self._fin_servicio:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                self._gestor.siguiente_nivel()
                self._iniciar_servicio()
            return

        self._tiempo_restante -= 1
        if self._tiempo_restante <= 0:
            self._tiempo_restante = 0
            self._fin_servicio = True
            return

        tiempo_transcurrido = DURACION_SERVICIO - self._tiempo_restante
        self._gestor.actualizar(tiempo_transcurrido)

        for chef in self._chefs:
            chef.actualizar(self._cocina)

    def _calcular_estrellas(self):
        """Calcula de 1 a 3 estrellas según los puntos obtenidos."""
        if self._gestor.puntos >= 30 * self._gestor.nivel:
            return 3
        if self._gestor.puntos >= 15 * self._gestor.nivel:
            return 2
        return 1

    def draw(self):
        """Dibuja la pantalla activa del juego."""
        pyxel.cls(0)
        if self._en_inicio:
            self._dibujar_pantalla_inicio()
            return

        self._gestor.dibujar_tablero(self._tiempo_restante)
        objetivos = {chef.obtener_estacion_objetivo(self._cocina) for chef in self._chefs}
        self._cocina.dibujar(objetivos)

        for chef in self._chefs:
            chef.dibujar()

        if self._gestor.game_over:
            estrellas = self._calcular_estrellas()
            self._dibujar_mensaje(
                "GAME OVER",
                f"PTS:{self._gestor.puntos} ({estrellas} ESTRELLAS)",
                "PULSA R PARA REINICIAR",
                8,
            )
        elif self._fin_servicio:
            estrellas = self._calcular_estrellas()
            self._dibujar_mensaje(
                f"NIVEL {self._gestor.nivel} COMPLETADO",
                f"PTS:{self._gestor.puntos} ({estrellas} ESTRELLAS)",
                "ENTER PARA NIVEL SIGUIENTE",
                11,
            )

    def _dibujar_pantalla_inicio(self):
        """Muestra controles y recetario completo con letras pequeñas."""
        pyxel.rectb(4, 4, ANCHO_PANTALLA - 8, ALTO_PANTALLA - 8, 9)
        FuentePequena.escribir(68, 12, "SERVICE RUSH", 10)
        FuentePequena.escribir(12, 26, "CHEF 1 (ARRIBA): WASD + MAYUS IZQ", 12)
        FuentePequena.escribir(12, 34, "CHEF 2 (ABAJO): FLECHAS + MAYUS DER", 8)
        pyxel.line(8, 44, ANCHO_PANTALLA - 8, 44, 5)
        FuentePequena.escribir(12, 50, "RECETARIO COMPLETO:", 11)
        FuentePequena.escribir(12, 60, "GAZPACHO (10PTS, 48S):", 7)
        FuentePequena.escribir(16, 67, "TOMATE(C) + CEBOLLA(C) -> BATIDORA", 15)
        FuentePequena.escribir(12, 78, "TORTILLA (12PTS, 60S):", 7)
        FuentePequena.escribir(16, 85, "PATATA(C) + CEBOLLA(C) + HUEVO -> SARTEN", 15)
        FuentePequena.escribir(12, 96, "HUEVOS ROTOS (12PTS, 60S):", 7)
        FuentePequena.escribir(16, 103, "PATATA(C) + HUEVO + CHORIZO(C) -> SARTEN", 15)
        pyxel.line(8, 114, ANCHO_PANTALLA - 8, 114, 5)
        FuentePequena.escribir(12, 122, "OBJETOS: CEBOLLA, HUEVO, CHORIZO,", 10)
        FuentePequena.escribir(12, 129, "TOMATE, PATATA, TABLA, BATIDORA,", 10)
        FuentePequena.escribir(12, 136, "SARTEN, PLATOS, BASURA, ENTREGA", 10)
        FuentePequena.escribir(44, 154, "PULSA ENTER PARA EMPEZAR", 11)

    def _dibujar_mensaje(self, titulo, linea_pts, subtitulo, color_titulo):
        """Dibuja el cuadro modal de fin de servicio o Game Over."""
        pyxel.rect(24, 64, 144, 48, 0)
        pyxel.rectb(24, 64, 144, 48, 7)
        FuentePequena.escribir(34, 72, titulo, color_titulo)
        FuentePequena.escribir(34, 84, linea_pts, 10)
        FuentePequena.escribir(34, 98, subtitulo, 7)


if __name__ == "__main__":
    JuegoServiceRush()