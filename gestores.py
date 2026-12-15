import random
import pyxel

# Constantes del juego y distribución del mapa
from constantes import (
    ALTO_PANTALLA,
    ALTO_TABLERO,
    ANCHO_PANTALLA,
    COLUMNAS,
    DURACION_SERVICIO,
    FILAS,
    FPS,
    MAPA_COCINA,
    MAX_FALLOS,
    MAX_PEDIDOS_ACTIVOS,
    PEDIDOS_NIVEL_1,
    RECETAS,
    RETRASO_PRIMER_PEDIDO,
    TAM_CASILLA,
)

# Clases de estaciones que aparecen en la cocina
from entidades import (
    Basura,
    Batidora,
    Cajon,
    MostradorEntrega,
    Pared,
    PilaPlatos,
    Sarten,
    Superficie,
    SuperficiePaso,
    TablaCortar,
)

# Fuente de texto y clase de pedido activo
from fuente import FuentePequena
from modelo import Pedido

# Relación entre letra del mapa, ingrediente y sus dos etiquetas cortas
CAJONES_MAPA = {
    "C": ("cebolla", "CEBO", "LLA"),
    "H": ("huevo", "HUE", "VO"),
    "O": ("chorizo", "CHO", "RIZO"),
    "T": ("tomate", "TOM", "ATE"),
    "P": ("patata", "PAT", "ATA"),
}


# Gestiona las estaciones y el suelo de la cocina
class Cocina:
    # Guarda la referencia al gestor y carga las estaciones del mapa
    def __init__(self, gestor_pedidos):
        self.gestor_pedidos = gestor_pedidos
        self.estaciones = {}
        self.cargar_mapa()

    # Lee MAPA_COCINA y crea las estaciones en su posición
    def cargar_mapa(self):
        self.estaciones = {}
        for fila, linea in enumerate(MAPA_COCINA):
            for col, letra in enumerate(linea):
                est = self._estacion_por_letra(letra, col, fila)
                if est is not None:
                    self.estaciones[(col, fila)] = est

    # Devuelve la estación correspondiente a cada carácter del mapa
    def _estacion_por_letra(self, letra, col, fila):
        if letra in CAJONES_MAPA:
            ing, l1, l2 = CAJONES_MAPA[letra]
            return Cajon(col, fila, ing, l1, l2)
        if letra in ("e", "n"):
            return Superficie(col, fila)
        if letra == "u":
            return SuperficiePaso(col, fila)
        if letra in ("p", "f"):
            return Pared(col, fila)
        if letra == "r":
            return Basura(col, fila)
        if letra == "t":
            return TablaCortar(col, fila)
        if letra == "b":
            return Batidora(col, fila)
        if letra == "s":
            return Sarten(col, fila)
        if letra == "l":
            return PilaPlatos(col, fila)
        if letra == "m":
            return MostradorEntrega(col, fila, self.gestor_pedidos)
        return None

    # Busca una estación en la casilla (col, fila)
    def obtener_estacion(self, col, fila):
        return self.estaciones.get((col, fila))

    # Comprueba si un rectángulo choca con alguna estación
    def colisiona_solido(self, x, y, w, h):
        for est in self.estaciones.values():
            if est.colisiona(x, y, w, h):
                return True
        return False

    # Dibuja las casillas del suelo y las estaciones encima
    def dibujar(self, resaltadas):
        for fila in range(FILAS):
            for col in range(COLUMNAS):
                # Alterna dos tonos claros para el suelo
                color = 15 if (fila + col) % 2 == 0 else 7
                pyxel.rect(
                    col * TAM_CASILLA,
                    ALTO_TABLERO + fila * TAM_CASILLA,
                    TAM_CASILLA,
                    TAM_CASILLA,
                    color,
                )

        # Marca en blanco la estación que tiene delante cada chef
        for est in self.estaciones.values():
            est.dibujar(resaltada=est in resaltadas)


# Controla pedidos, tiempos, puntos, fallos y cabecera superior
class GestorPedidos:
    # Inicializa marcadores y prepara el primer nivel
    def __init__(self):
        self.puntos = 0
        self.fallos = 0
        self.nivel = 1
        self.pedidos = []
        self.llegadas = []
        self.recetas_ids = list(RECETAS.keys())
        self.preparar_nivel()

    # Indica si se ha llegado al máximo de fallos permitidos
    @property
    def game_over(self):
        return self.fallos >= MAX_FALLOS

    # Calcula en qué fotograma aparece cada pedido del nivel
    def preparar_nivel(self):
        total = PEDIDOS_NIVEL_1 + (self.nivel - 1)
        self.pedidos = []
        tiempo_util = max(1, DURACION_SERVICIO - RETRASO_PRIMER_PEDIDO)
        intervalo = tiempo_util // max(1, total)
        self.llegadas = [RETRASO_PRIMER_PEDIDO + i * intervalo for i in range(total)]

    # Avanza al siguiente nivel manteniendo puntos y fallos
    def siguiente_nivel(self):
        self.nivel += 1
        self.preparar_nivel()

    # Crea pedidos si toca y actualiza el tiempo de los activos
    def actualizar(self, frame_actual):
        # Respeta el tope de pedidos activos en pantalla
        while (
            self.llegadas
            and frame_actual >= self.llegadas[0]
            and len(self.pedidos) < MAX_PEDIDOS_ACTIVOS
        ):
            self.llegadas.pop(0)
            receta_elegida = random.choice(self.recetas_ids)
            self.pedidos.append(Pedido(receta_elegida))

        siguientes = []
        for pedido in self.pedidos:
            pedido.actualizar()
            if pedido.expirado:
                # Penaliza el fallo sin bajar la puntuación de cero
                self.fallos += 1
                self.puntos = max(0, self.puntos - pedido.penalizacion)
                pyxel.play(0, 3)
            else:
                siguientes.append(pedido)
        self.pedidos = siguientes

    # Comprueba si el plato servido coincide con algún pedido activo
    def entregar_plato(self, plato):
        if plato.preparacion is not None:
            for i, pedido in enumerate(self.pedidos):
                if pedido.id_receta == plato.preparacion:
                    self.puntos += pedido.puntos
                    self.pedidos.pop(i)
                    return True

        self.fallos += 1
        return False

    # Dibuja los pedidos activos y el panel de reloj, puntos y fallos
    def dibujar_tablero(self, frames_restantes):
        pyxel.rect(0, 0, ANCHO_PANTALLA, ALTO_TABLERO, 4)

        for i, pedido in enumerate(self.pedidos):
            pedido.dibujar(i * 48, 0)

        segs = max(0, frames_restantes) // FPS
        mins, segs = divmod(segs, 60)

        # Panel derecho de estado del servicio
        pyxel.rect(144, 0, 48, ALTO_TABLERO, 0)
        pyxel.rectb(144, 0, 48, ALTO_TABLERO, 9)
        FuentePequena.escribir(146, 4, f"{mins:02d}:{segs:02d} NV{self.nivel}", 10)
        FuentePequena.escribir(146, 13, f"PTS:{self.puntos}", 11)
        FuentePequena.escribir(146, 22, f"FALLOS:{self.fallos}/{MAX_FALLOS}", 8)
