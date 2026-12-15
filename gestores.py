import random
import pyxel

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
from fuente import FuentePequena
from modelo import Pedido


CAJONES_MAPA = {
    "C": ("cebolla", "CEBO", "LLA"),
    "H": ("huevo", "HUE", "VO"),
    "O": ("chorizo", "CHO", "RIZO"),
    "T": ("tomate", "TOM", "ATE"),
    "P": ("patata", "PAT", "ATA"),
}


class Cocina:
    def __init__(self, gestor_pedidos):
        self.gestor_pedidos = gestor_pedidos
        self.estaciones = {}
        self.cargar_mapa()

    def cargar_mapa(self):
        self.estaciones = {}
        for fila, linea in enumerate(MAPA_COCINA):
            for col, letra in enumerate(linea):
                est = self._estacion_por_letra(letra, col, fila)
                if est is not None:
                    self.estaciones[(col, fila)] = est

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

    def obtener_estacion(self, col, fila):
        return self.estaciones.get((col, fila))

    def colisiona_solido(self, x, y, w, h):
        for est in self.estaciones.values():
            if est.colisiona(x, y, w, h):
                return True
        return False

    def dibujar(self, resaltadas):
        for fila in range(FILAS):
            for col in range(COLUMNAS):
                color = 15 if (fila + col) % 2 == 0 else 7
                pyxel.rect(
                    col * TAM_CASILLA,
                    ALTO_TABLERO + fila * TAM_CASILLA,
                    TAM_CASILLA,
                    TAM_CASILLA,
                    color,
                )

        for est in self.estaciones.values():
            est.dibujar(resaltada=est in resaltadas)


class GestorPedidos:
    def __init__(self):
        self.puntos = 0
        self.fallos = 0
        self.nivel = 1
        self.pedidos = []
        self.llegadas = []
        self.recetas_ids = list(RECETAS.keys())
        self.preparar_nivel()

    @property
    def game_over(self):
        return self.fallos >= MAX_FALLOS

    def preparar_nivel(self):
        total = PEDIDOS_NIVEL_1 + (self.nivel - 1)
        self.pedidos = []
        tiempo_util = max(1, DURACION_SERVICIO - RETRASO_PRIMER_PEDIDO)
        intervalo = tiempo_util // max(1, total)
        self.llegadas = [RETRASO_PRIMER_PEDIDO + i * intervalo for i in range(total)]

    def siguiente_nivel(self):
        self.nivel += 1
        self.preparar_nivel()

    def actualizar(self, frame_actual):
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
                self.fallos += 1
                self.puntos = max(0, self.puntos - pedido.penalizacion)
                pyxel.play(0, 3)
            else:
                siguientes.append(pedido)
        self.pedidos = siguientes

    def entregar_plato(self, plato):
        if plato.preparacion is not None:
            for i, pedido in enumerate(self.pedidos):
                if pedido.id_receta == plato.preparacion:
                    self.puntos += pedido.puntos
                    self.pedidos.pop(i)
                    return True

        self.fallos += 1
        return False

    def dibujar_tablero(self, frames_restantes):
        pyxel.rect(0, 0, ANCHO_PANTALLA, ALTO_TABLERO, 4)

        for i, pedido in enumerate(self.pedidos):
            pedido.dibujar(i * 48, 0)

        segs = max(0, frames_restantes) // FPS
        mins, segs = divmod(segs, 60)

        pyxel.rect(144, 0, 48, ALTO_TABLERO, 0)
        pyxel.rectb(144, 0, 48, ALTO_TABLERO, 9)
        FuentePequena.escribir(146, 4, f"{mins:02d}:{segs:02d} NV{self.nivel}", 10)
        FuentePequena.escribir(146, 13, f"PTS:{self.puntos}", 11)
        FuentePequena.escribir(146, 22, f"FALLOS:{self.fallos}/{MAX_FALLOS}", 8)
