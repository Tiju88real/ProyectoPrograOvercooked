import pyxel

# Constantes de pantalla, tiempos y casillas
from constantes import (
    ALTO_PANTALLA,
    ALTO_TABLERO,
    ANCHO_PANTALLA,
    DURACION_SERVICIO,
    FPS,
    TAM_CASILLA,
)
# Clases de personajes, texto y gestores de cocina y pedidos
from entidades import Chef
from fuente import FuentePequena
from gestores import Cocina, GestorPedidos


# Coordina el bucle principal, los controles, los sonidos y las pantallas
class JuegoServiceRush:
    # Arranca Pyxel, carga recursos si existen, prepara sonidos y crea la partida
    def __init__(self):
        pyxel.init(ANCHO_PANTALLA, ALTO_PANTALLA, title="Service Rush", fps=FPS)
        # Carga el archivo de gráficos y sonidos sin romper si aún no está
        try:
            pyxel.load("example.pyxres")
        except Exception:
            pass

        self._configurar_sonidos()
        self.tiempo_restante = DURACION_SERVICIO
        self.frames_pasados = 0
        self.en_inicio = True
        self.estado = "jugando"

        self.gestor = GestorPedidos()
        self.cocina = Cocina(self.gestor)

        # Chef 1 arriba con WASD y Mayús izquierda
        self.chef1 = Chef(
            5 * TAM_CASILLA + 2,
            ALTO_TABLERO + 2 * TAM_CASILLA + 2,
            {
                "arr": pyxel.KEY_W,
                "aba": pyxel.KEY_S,
                "izq": pyxel.KEY_A,
                "der": pyxel.KEY_D,
                "accion": pyxel.KEY_SHIFT,
            },
        )
        # Chef 2 abajo con flechas y Mayús derecha
        self.chef2 = Chef(
            5 * TAM_CASILLA + 2,
            ALTO_TABLERO + 6 * TAM_CASILLA + 2,
            {
                "arr": pyxel.KEY_UP,
                "aba": pyxel.KEY_DOWN,
                "izq": pyxel.KEY_LEFT,
                "der": pyxel.KEY_RIGHT,
                "accion": pyxel.KEY_RSHIFT,
            },
        )

    # Configura efectos de sonido básicos para acciones y avisos
    def _configurar_sonidos(self):
        pyxel.sounds[0].set("c3e3", "p", "6", "n", 8)
        pyxel.sounds[1].set("c3e3g3", "t", "6", "n", 10)
        pyxel.sounds[2].set("c3e3g3c4", "t", "7", "n", 14)
        pyxel.sounds[3].set("g2d2", "n", "7", "f", 16)

    # Inicia el bucle de actualización y dibujo de Pyxel
    def ejecutar(self):
        pyxel.run(self.update, self.draw)

    # Avanza al siguiente nivel o reinicia pedidos, cocina y platos
    def reiniciar(self, subir_nivel):
        self.tiempo_restante = DURACION_SERVICIO
        self.frames_pasados = 0

        if subir_nivel:
            self.gestor.siguiente_nivel()
        else:
            # Reinicia el gestor y la cocina y deja vacías las manos de ambos chefs
            self.gestor = GestorPedidos()
            self.cocina = Cocina(self.gestor)
            self.chef1.plato = None
            self.chef2.plato = None

        self.estado = "jugando"

    # Calcula de 1 a 3 estrellas según los puntos y el nivel actual
    def _calcular_estrellas(self):
        if self.gestor.puntos >= 30 * self.gestor.nivel:
            return 3
        if self.gestor.puntos >= 15 * self.gestor.nivel:
            return 2
        return 1

    # Permite salir del juego en las pantallas finales
    def _comprobar_salida(self):
        if pyxel.btnp(pyxel.KEY_Q) or pyxel.btnp(pyxel.KEY_ESCAPE):
            pyxel.quit()

    # Actualiza el estado del juego en cada fotograma
    def update(self):
        if self.en_inicio:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                self.en_inicio = False
            return

        if self.estado == "jugando":
            self.frames_pasados += 1
            self.tiempo_restante = max(0, self.tiempo_restante - 1)

            self.chef1.actualizar(self.cocina)
            self.chef2.actualizar(self.cocina)
            self.gestor.actualizar(self.frames_pasados)

            if self.gestor.game_over:
                self.estado = "game_over"
            elif self.tiempo_restante == 0:
                self.estado = "fin_nivel"

        elif self.estado == "fin_nivel":
            self._comprobar_salida()
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                self.reiniciar(True)

        elif self.estado == "game_over":
            self._comprobar_salida()
            if pyxel.btnp(pyxel.KEY_R) or pyxel.btnp(pyxel.KEY_RETURN):
                self.reiniciar(False)

    # Devuelve las estaciones que tiene delante cada chef para resaltarlas
    def _estaciones_marcadas(self):
        marcadas = []
        for chef in (self.chef1, self.chef2):
            est = chef.obtener_estacion_objetivo(self.cocina)
            if est is not None:
                marcadas.append(est)
        return marcadas

    # Dibuja la pantalla inicial con controles y recetas
    def _dibujar_inicio(self):
        pyxel.rectb(4, 4, ANCHO_PANTALLA - 8, ALTO_PANTALLA - 8, 9)
        FuentePequena.escribir(66, 12, "SERVICE RUSH", 10)
        FuentePequena.escribir(12, 26, "CHEF 1: WASD + SHIFT IZQ", 12)
        FuentePequena.escribir(12, 34, "CHEF 2: FLECHAS + SHIFT DER", 8)
        pyxel.line(8, 44, ANCHO_PANTALLA - 8, 44, 5)
        FuentePequena.escribir(12, 50, "RECETAS:", 11)
        FuentePequena.escribir(12, 60, "GAZPACHO: TOMATE(C)+CEBOLLA(C)->BAT", 7)
        FuentePequena.escribir(12, 72, "TORTILLA: PATATA(C)+CEBOLLA(C)+HUEVO", 7)
        FuentePequena.escribir(12, 80, "  -> SARTEN", 15)
        FuentePequena.escribir(12, 92, "HUEVOS ROTOS: PATATA(C)+HUEVO", 7)
        FuentePequena.escribir(12, 100, "  + CHORIZO(C) -> SARTEN", 15)
        FuentePequena.escribir(36, 146, "ENTER O ESPACIO PARA EMPEZAR", 11)

    # Dibuja el cartel de fin de nivel o game over con puntuación y estrellas
    def _dibujar_cartel(self, titulo, ayuda, color_borde):
        estrellas = self._calcular_estrellas()
        pyxel.rect(18, 60, 156, 54, 0)
        pyxel.rectb(18, 60, 156, 54, color_borde)
        FuentePequena.escribir(26, 68, titulo, 10)
        FuentePequena.escribir(26, 79, f"PTS:{self.gestor.puntos} ({estrellas} ESTRELLAS)", 11)
        FuentePequena.escribir(26, 90, ayuda, 7)
        FuentePequena.escribir(26, 101, "Q / ESC: SALIR", 6)

    # Dibuja la escena completa según el estado actual
    def draw(self):
        pyxel.cls(0)
        if self.en_inicio:
            self._dibujar_inicio()
            return

        self.gestor.dibujar_tablero(self.tiempo_restante)
        self.cocina.dibujar(self._estaciones_marcadas())
        self.chef1.dibujar()
        self.chef2.dibujar()

        if self.estado == "fin_nivel":
            self._dibujar_cartel("FIN DE SERVICIO", "ENTER: SIG. NIVEL", 11)
        elif self.estado == "game_over":
            self._dibujar_cartel("GAME OVER", "R: REINTENTAR", 8)
