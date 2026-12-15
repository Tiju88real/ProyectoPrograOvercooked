import os

#Dimensiones
ancho_total = 192
alto_total = 176
alto_cabecera = 32
tamaño_cuadro = 16
filas = 9
columnas = 12

#fps obligatorios
FPS = 30
escala = 4

#ubicación archivo
ruta = os.path.dirname(os.path.abspath(__file__))
archivo_pyxel = os.path.join(ruta, "example.pyxres")

#coordenadas sprtes
sprites_coords = {
    "chef": (0, 0),
    "cebolla": (16, 0),
    "huevo": (32, 0),
    "chorizo": (48, 0),
    "plato": (0, 16),
    "tomate": (16, 16),
    "patata": (32, 16),
}

# Tiempos
duracion_servicio = 180 * FPS
retraso_primer_pedido = 3 * FPS
max_pedidos_activos = 3
max_fallos = 3
pedidos_nivel_1 = 4

#Ingredientes cortables
ingredientes_cortables = ("cebolla", "chorizo", "tomate", "patata")

#Recetas
recetas = {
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

#mapeo de la cocina
#C: cebolla, H: huevo, O: chorizo, e: encimera, b: batidora, m: mesa de entrega
#p: pared, u: superficie de paso, r: basura, f: fregadero
#T: tomate, P: patata, t: tabla de cortar, n: retorno de platos, l: pila de platos
mapa_cocina = [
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
