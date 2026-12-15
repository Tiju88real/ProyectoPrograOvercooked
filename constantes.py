import os

# Dimensiones y pantalla
ANCHO_PANTALLA = 192
ALTO_PANTALLA = 176
ALTO_TABLERO = 32
TAM_CASILLA = 16
FILAS = 9
COLUMNAS = 12

FPS = 30
ESCALA = 4

# Archivo de recursos
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_PYXEL = os.path.join(RUTA_BASE, "example.pyxres")

# Sprites (16x16)
SPRITES = {
    "chef": (0, 0),
    "cebolla": (16, 0),
    "huevo": (32, 0),
    "chorizo": (48, 0),
    "plato": (0, 16),
    "tomate": (16, 16),
    "patata": (32, 16),
}

# Tiempos y límites
DURACION_SERVICIO = 180 * FPS
RETRASO_PRIMER_PEDIDO = 3 * FPS
MAX_PEDIDOS_ACTIVOS = 3
MAX_FALLOS = 3
PEDIDOS_NIVEL_1 = 4

# Ingredientes cortables
INGREDIENTES_CORTABLES = ("cebolla", "chorizo", "tomate", "patata")

# Recetas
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

# Mapa de la cocina (12x9)
# C: cebolla, H: huevo, O: chorizo, e: encimera, b: batidora, m: mesa de entrega
# p: pared, u: superficie de paso, r: basura, f: fregadero
# T: tomate, P: patata, t: tabla de cortar, n: retorno de platos, l: pila de platos
MAPA_COCINA = [
    "CHOetebeeeem",
    "............",
    "............",
    "............",
    "pupuprpupfup",
    "............",
    "............",
    "............",
    "TPeeetesnlee",
]
