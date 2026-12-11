import pyxel
from constantes import (
    ALTO_PANTALLA,
    ALTO_TABLERO,
    ANCHO_PANTALLA,
    ARCHIVO_RECURSOS,
    DURACION_SERVICIO,
    ESCALA_PANTALLA,
    FPS,
    TAM_CASILLA,
)
from entidades import Chef
from fuente import FuentePequena
from gestores import Cocina, GestorPedidos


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
        pyxel.load(ARCHIVO_RECURSOS)
        self._configurar_sonidos()
        self._en_inicio = True
        self._reiniciar_partida()

    def ejecutar(self):
        """Arranca el bucle principal de Pyxel."""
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
            Chef(90, ALTO_TABLERO + 2 * TAM_CASILLA + 2, controles_c1),
            Chef(90, ALTO_TABLERO + 6 * TAM_CASILLA + 2, controles_c2),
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