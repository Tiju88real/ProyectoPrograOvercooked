import pyxel
from constantes import (
    ALTO_PANTALLA,
    ALTO_TABLERO,
    ANCHO_PANTALLA,
    RECETAS,
    SPRITES,
    TAM_CASILLA,
)
from fuente import FuentePequena
from modelo import Ingrediente, Plato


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
    """Personaje jugable dibujado con el sprite del chef (0, 0)."""

    def __init__(self, x, y, controles):
        super().__init__(x, y, 12, 12)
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

        # Ejecutar acción sobre la estación que el chef tiene delante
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
        """Dibuja el sprite 16x16 del chef y el plato/ingrediente que lleva."""
        u, v = SPRITES["chef"]
        pyxel.blt(self._x - 2, self._y - 2, 0, u, v, 16, 16, 0)

        if self._plato is not None:
            px = max(8, min(ANCHO_PANTALLA - 8, self._x + 6 + self._dir_x * 6))
            py = max(ALTO_TABLERO + 8, min(ALTO_PANTALLA - 8, self._y + 6 + self._dir_y * 6))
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
        """Dibuja la casilla lisa (sin iconos de fondo) y su borde de selección."""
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
    """Fuente ilimitada de un ingrediente crudo (solo texto en la mesa)."""

    def __init__(self, col, fila, nombre_ingrediente, l1, l2):
        super().__init__(col, fila, l1, l2, color_fondo=4, color_borde=1)
        self._nombre_ingrediente = nombre_ingrediente

    def interactuar(self, chef):
        """Añade una unidad del ingrediente al plato que lleva el chef."""
        if chef.plato is not None:
            chef.plato.agregar_ingrediente(Ingrediente(self._nombre_ingrediente))
            pyxel.play(0, 0)

    def dibujar(self, resaltada=False):
        """Dibuja la mesa del ingrediente con solo su nombre (sin icono)."""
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
        """Dibuja la tabla de cortar o el icono del ingrediente cortado."""
        super().dibujar(resaltada)
        if self._ingredientes:
            self._ingredientes[-1].dibujar(self._x + 8, self._y + 8)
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
        # Si no coincide con ninguna receta, tritura o cocina igualmente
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