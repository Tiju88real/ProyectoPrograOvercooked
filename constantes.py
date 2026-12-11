import os

# =============================================================================
# CONSTANTES DEL JUEGO (SEGÚN ESPECIFICACIÓN DEL PROYECTO UC3M)
# =============================================================================

# Dimensiones de pantalla, tablero y cuadrícula (192x176 px, casillas 16x16 px)
ANCHO_PANTALLA = 192
ALTO_PANTALLA = 176
ALTO_TABLERO = 32
TAM_CASILLA = 16
COLS = 12
FILAS = 9
FPS = 30
ESCALA_PANTALLA = 4

# Ruta al archivo de recursos gráficos (.pyxres) en la misma carpeta del proyecto
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_RECURSOS = os.path.join(RUTA_BASE, "example.pyxres")

# Coordenadas exactas (u, v) de los sprites 16x16 en example_2.pyxres
SPRITES = {
    "chef": (0, 0),
    "cebolla": (16, 0),
    "huevo": (32, 0),
    "chorizo": (48, 0),
    "plato": (0, 16),
    "tomate": (16, 16),
    "patata": (32, 16),
}

# Tiempos, límites y reglas de puntuación
DURACION_SERVICIO = 180 * FPS       # 3 minutos por servicio (5400 fotogramas)
RETRASO_PRIMER_PEDIDO = 3 * FPS     # Primer pedido a los 3 segundos
MAX_PEDIDOS_ACTIVOS = 3             # Máximo 3 comandas simultáneas
MAX_FALLOS = 3                      # Game Over al acumular 3 fallos
PEDIDOS_NIVEL_1 = 4                 # 4 pedidos en el nivel 1 (+1 cada nivel)

# Ingredientes que admiten corte en la tabla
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