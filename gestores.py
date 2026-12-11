import random
import pyxel
from constantes import (
    ALTO_TABLERO,
    ANCHO_PANTALLA,
    COLS,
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