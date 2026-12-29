from fastmcp import FastMCP, Image
from ctypes import cdll, c_bool, c_int, c_char_p, c_size_t, c_longlong, create_string_buffer, sizeof, POINTER
import inspect
import json
import os
import re
from typing import Annotated, List
from pydantic import Field

import registro

# Constantes básicas
(P1_UP, P1_LEFT, P1_DOWN, P1_RIGHT, P1_BUTTON1, P1_BUTTON2,
 P2_UP, P2_LEFT, P2_DOWN, P2_RIGHT, P2_BUTTON1, P2_BUTTON2,
 START_1, START_2, COIN_1, COIN_2, SERVICE_1, SERVICE_2,
 KEYBOARD_A, KEYBOARD_B, KEYBOARD_C, KEYBOARD_D, KEYBOARD_E, KEYBOARD_F,
 KEYBOARD_G, KEYBOARD_H, KEYBOARD_I, KEYBOARD_J, KEYBOARD_K, KEYBOARD_L,
 KEYBOARD_M, KEYBOARD_N, KEYBOARD_O, KEYBOARD_P, KEYBOARD_Q, KEYBOARD_R,
 KEYBOARD_S, KEYBOARD_T, KEYBOARD_U, KEYBOARD_V, KEYBOARD_W, KEYBOARD_X,
 KEYBOARD_Y, KEYBOARD_Z, KEYBOARD_0, KEYBOARD_1, KEYBOARD_2, KEYBOARD_3,
 KEYBOARD_4, KEYBOARD_5, KEYBOARD_6, KEYBOARD_7, KEYBOARD_8, KEYBOARD_9,
 KEYBOARD_SPACE, KEYBOARD_INTRO, KEYBOARD_SUPR,
 FUNCTION_1, FUNCTION_2, FUNCTION_3, FUNCTION_4, FUNCTION_5, FUNCTION_6,
 FUNCTION_7, FUNCTION_8, FUNCTION_9, FUNCTION_10, FUNCTION_11, FUNCTION_12) = range(69)

Controles = c_int * 70

# Clase básica original
class AbadIA(object):
    def __init__(self):
        self.lib = cdll.LoadLibrary('./libAbadIA.so')
        self.lib.LibAbadIA_init()
        self.lib.LibAbadIA_step.restype = c_char_p
        self.lib.LibAbadIA_step.argtypes = [POINTER(c_int), c_char_p, c_size_t]
        self.lib.LibAbadIA_save.restype = c_char_p
        self.lib.LibAbadIA_save.argtypes = [c_char_p, c_size_t]
        self.lib.LibAbadIA_load.restype = c_bool
        self.lib.LibAbadIA_load.argtypes = [c_char_p]
        self.lib.LibAbadIA_pantalla.restype = None
        self.lib.LibAbadIA_pantalla.argtypes = [c_char_p, c_char_p]
        self.lib.LibAbadIA_frase.restype = None
        self.lib.LibAbadIA_frase.argtypes = [c_int, c_char_p, c_size_t]
        try:
            self.lib.LibAbadIA_semilla.restype = None
            self.lib.LibAbadIA_semilla.argtypes = [c_longlong]
            self.semilla = self.lib.LibAbadIA_semilla
        except AttributeError:  # librería anterior: el juego usa la hora
            self.semilla = None
        self.ultimo = None  # último estado devuelto por step
        self.controles = Controles()

    def pantalla(self):
        """Píxeles indexados (640x200) y paleta RGB activa, sin avanzar la simulación."""
        pixeles = create_string_buffer(640 * 200)
        paleta = create_string_buffer(768)
        self.lib.LibAbadIA_pantalla(pixeles, paleta)
        return pixeles.raw, paleta.raw

    def frase(self, n):
        texto = create_string_buffer(2000)
        self.lib.LibAbadIA_frase(n, texto, sizeof(texto))
        return texto.value.decode("utf-8", "replace").strip()

    def save(self):
        datos = create_string_buffer(200000)
        return self.lib.LibAbadIA_save(datos, sizeof(datos))

    def load(self, datos):
        self.ultimo = None
        return self.lib.LibAbadIA_load(datos)

    def step(self, controles_lista=None):
        if controles_lista:
            self.controles[:] = controles_lista
        else:
            self.controles = Controles()
            
        result = create_string_buffer(65536)
        tmp = self.lib.LibAbadIA_step(self.controles, result, sizeof(result)).decode()
        self.controles = Controles()
        self.ultimo = json.loads(tmp)
        return self.ultimo

# Instancia global
libAbadIA = AbadIA()
registrada = registro.registrada(libAbadIA.pantalla, libAbadIA.semilla)

# De las instrucciones del juego original, con los nombres de tecla de `pulsar`
MANUAL = """Instrucciones del juego:
Su novicio puede ser manejado, aunque todo dentro de la pantalla en la que se encuentra Guillermo,
con la tecla cursor abajo ("abajo"). Mientras se pulse esta tecla, el novicio se dirigirá a la misma
dirección a la que mire Guillermo, a menos que se encuentre un obstáculo.
Para coger objetos, basta con colocarse enfrente de éstos. Guillermo puede coger seis objetos y su
novicio otros dos distintos. Para dejar los objetos se puede pulsar Espacio ("espacio"), dejándose
siempre el objeto que aparece más a la izquierda del marcador, en el que sólo aparecen los objetos
que lleva Guillermo y son los únicos que se pueden dejar."""


def con_manual(f):
    """Añade el manual a la descripción: no todos los clientes enseñan las instrucciones del servidor."""
    f.__doc__ = inspect.cleandoc(f.__doc__) + "\n\n" + MANUAL
    return f


# Servidor MCP básico
mcp = FastMCP(name="MCP Abadía - Mínimo Funcional", instructions=MANUAL)

@mcp.tool()
@registrada
def seguir_npc_completo(
    npc_nombre: Annotated[str, Field(description="Nombre del NPC a seguir")] = "Abad",
    max_ciclos: Annotated[int, Field(description="Máximo de ciclos")] = 100
) -> dict:
    """
    Función minimalista para seguir a un NPC.
    Sin arquitecturas complejas, sin análisis sofisticados.
    Solo funcionalidad básica que DEBE funcionar.
    """
    
    ciclos_ejecutados = 0
    
    for i in range(max_ciclos):
        # Step básico
        estado = libAbadIA.step()
        ciclos_ejecutados += 1
        
        # Si cambió de pantalla, parar
        if i > 0 and estado.get("numPantalla") != pantalla_inicial:
            return {
                "exito": True,
                "razon": "cambio_pantalla",
                "ciclos_ejecutados": ciclos_ejecutados,
                "estado_final": estado
            }
        
        # Guardar pantalla inicial
        if i == 0:
            pantalla_inicial = estado.get("numPantalla")
        
        # Buscar Abad y Guillermo
        abad = None
        guillermo = None
        
        personajes = estado.get("Personajes", estado.get("personajes", []))
        for p in personajes:
            if p["nombre"] == "Abad":
                abad = p
            elif p["nombre"] == "Guillermo":
                guillermo = p
        
        # Si no encuentra al Abad, solo esperar
        if not abad or not guillermo:
            continue
        
        # Calcular distancia
        dx = abad["posX"] - guillermo["posX"]
        dy = abad["posY"] - guillermo["posY"]
        distancia = (dx**2 + dy**2)**0.5
        
        # Si está muy lejos, acercarse
        if distancia > 10:
            # Decidir dirección
            if abs(dx) > abs(dy):
                orientacion_objetivo = 0 if dx > 0 else 2  # Derecha/Izquierda
            else:
                orientacion_objetivo = 3 if dy > 0 else 1  # Arriba/Abajo
            
            # Girar si es necesario
            if guillermo["orientacion"] != orientacion_objetivo:
                diff = (orientacion_objetivo - guillermo["orientacion"]) % 4
                controles = [0] * 70
                if diff <= 2:
                    controles[P1_RIGHT] = 1  # Girar derecha
                else:
                    controles[P1_LEFT] = 1   # Girar izquierda
                
                libAbadIA.step(controles)
                ciclos_ejecutados += 1
            else:
                # Avanzar
                controles = [0] * 70
                controles[P1_UP] = 1
                libAbadIA.step(controles)
                ciclos_ejecutados += 1
    
    return {
        "exito": False,
        "razon": "max_ciclos_alcanzado",
        "ciclos_ejecutados": ciclos_ejecutados,
        "estado_final": libAbadIA.step()
    }

@mcp.tool()
@registrada
def ejecutar_comando_alto_nivel(
    comando: Annotated[str, Field(description="'seguir_abad'")] = "seguir_abad"
) -> dict:
    """Comando simple"""
    if comando == "seguir_abad":
        return seguir_npc_completo("Abad", 100)
    else:
        return {"error": "comando no reconocido"}

@mcp.tool()
@registrada
def step(controles: Annotated[List[int], Field(description="Lista de 70 controles")]) -> dict:
    """Step básico"""
    return libAbadIA.step(controles)

# --- Herramientas para jugar viendo solo lo que ve un humano ---

TECLAS = {
    "arriba": [P1_UP],            # Guillermo avanza
    "izquierda": [P1_LEFT],       # Guillermo gira a su izquierda
    "derecha": [P1_RIGHT],        # Guillermo gira a su derecha
    "abajo": [P1_DOWN],           # Adso avanza en la orientación de Guillermo
    "espacio": [P1_BUTTON1],      # deja un objeto; tras morir, empieza otra partida
    "s": [KEYBOARD_S],            # sí, a la pregunta de dormir
    "n": [KEYBOARD_N],            # no, a la pregunta de dormir
    "qr": [KEYBOARD_Q, KEYBOARD_R],
    "nada": [],
}
MOMENTOS = ["NOCHE", "PRIMA", "TERCIA", "SEXTA", "NONA", "VISPERAS", "COMPLETAS"]
# Los 6 huecos del marcador (Marcador::dibujaObjetos)
OBJETOS = [(0x80, "libro"), (0x40, "guantes"), (0x20, "gafas"),
           (0x10, "pergamino"), (0x08, "llave 1"), (0x04, "llave 2")]
# Avanzar una casilla cuesta 2 pasos: un paso suelto sin moverse no es un choque
PASOS_SIN_MOVERSE = 3
# Lo que se oye, en el orden del array "sonidos" del juego y con nombres que no digan
# más de lo que sabría un jugador al oírlo: ni quién lo hace, ni dónde, ni qué ha cambiado
SONIDOS = ["puerta que se abre", "golpes en una puerta", "campanas", "puerta que se cierra",
           "coger objeto", "dejar objeto", "sonido extraño", "música de final", "música de fondo",
           "música de inicio", "pasos", "tintineo"]
SONIDOS_QUE_PARAN = {"golpes en una puerta", "campanas", "sonido extraño", "tintineo"}
PARTIDAS = registro.PARTIDAS
NOMBRE_VALIDO = re.compile(r"[A-Za-z0-9_-]{1,40}")


def _personaje(estado, nombre):
    for p in estado["Personajes"]:
        if p["nombre"] == nombre:
            return p
    return None


def _posicion(estado, nombre):
    p = _personaje(estado, nombre)
    return p and (p["posX"], p["posY"], p["altura"])


def _se_oye(estado):
    return [nombre for nombre, suena in zip(SONIDOS, estado["sonidos"]) if suena] if estado else []


def _marcador(estado, frases):
    guillermo = _personaje(estado, "Guillermo")
    bits = guillermo["objetos"] if guillermo else 0
    if not frases and estado["estado_scroll"] == "activo" and estado["frases"]:
        frases = [libAbadIA.frase(estado["frases"][0])]
    aviso = {"aviso": "no se están guardando las órdenes: " + registro.fallo} if registro.fallo else {}
    return {
        **aviso,
        "frase": " / ".join(f for f in frases if f) or None,
        "dia": estado["dia"],
        "momento": MOMENTOS[estado["momentoDia"]],
        "obsequium": estado["obsequium"],
        "objetos": [nombre for bit, nombre in OBJETOS if bits & bit],
    }


@mcp.tool()
@registrada
def ver_pantalla() -> Image:
    """Devuelve la pantalla actual del juego como imagen, sin avanzar la simulación."""
    return Image(data=registro.png(*libAbadIA.pantalla()), format="png")


@mcp.tool()
@registrada
@con_manual
def pulsar(
    tecla: Annotated[str, Field(description="arriba (avanzar), izquierda, derecha (girar), abajo (mueve a Adso), espacio (dejar objeto), s, n, qr, nada (esperar)")],
    veces: Annotated[int, Field(description="Pasos que se mantiene la tecla. Avanzar una casilla cuesta 2", ge=1, le=200)] = 1,
    porque: Annotated[str, Field(description="Qué buscas con esta jugada y en qué te basas, en una frase. No afecta al juego: lo lee quien sigue la partida", max_length=300)] = ""
) -> dict:
    """
    Mantiene una tecla durante varios pasos. Para antes si cambia la pantalla, aparece una frase,
    cambia el obsequium, suena algo llamativo (campanas, golpes, un tintineo...), el avance queda
    bloqueado o termina la partida.
    Si la partida ha terminado no mueve nada: hay que cargar una partida o pulsar espacio.
    Devuelve los pasos dados, el motivo de parada, los sonidos que se han oído y lo que se ve en el
    marcador.
    """
    tecla = tecla.strip().lower()
    if tecla not in TECLAS:
        return {"error": f"tecla desconocida: {tecla}", "teclas": list(TECLAS)}
    if tecla != "espacio" and libAbadIA.ultimo and libAbadIA.ultimo["haFracasado"]:
        return {"error": "la partida ha terminado: carga una partida guardada o pulsa espacio para empezar otra"}
    controles = [0] * 70
    for indice in TECLAS[tecla]:
        controles[indice] = 1
    quien = {"arriba": "Guillermo", "abajo": "Adso"}.get(tecla)

    antes = libAbadIA.ultimo
    quieto = 0
    motivo = "completado"
    nuevas = []
    oidos = []
    for pasos in range(1, veces + 1):
        estado = libAbadIA.step(controles)
        n_antes = len(antes["frases"]) if antes else 0
        # las frases se apilan, la más reciente primero; la frase vacía solo limpia el marcador
        recientes = estado["frases"][:max(0, len(estado["frases"]) - n_antes)]
        nuevas = [t for t in (libAbadIA.frase(n) for n in reversed(recientes)) if t]
        suena = _se_oye(estado)
        oidos += [s for s in suena if s not in oidos]
        llamativos = SONIDOS_QUE_PARAN.intersection(suena).difference(_se_oye(antes))
        if antes and estado["haFracasado"] != antes["haFracasado"]:
            motivo = "fin_partida" if estado["haFracasado"] else "partida_nueva"
        elif antes and estado["numPantalla"] != antes["numPantalla"]:
            motivo = "cambio_pantalla"
        elif nuevas:
            motivo = "frase"
        elif antes and estado["obsequium"] != antes["obsequium"]:
            motivo = "cambio_obsequium"
        elif llamativos:
            motivo = "sonido"
        elif quien and antes:
            donde = _posicion(estado, quien)
            quieto = quieto + 1 if donde and donde == _posicion(antes, quien) else 0
            if quieto >= PASOS_SIN_MOVERSE:
                motivo = "bloqueado"
        antes = estado
        if motivo != "completado":
            break
    return {"pasos": pasos, "motivo": motivo, "sonidos": oidos, **_marcador(estado, nuevas)}


def _ruta_partida(nombre):
    if not NOMBRE_VALIDO.fullmatch(nombre):
        raise ValueError("nombre no válido: usa solo letras sin acentos, números, guion y guion bajo (máximo 40)")
    return os.path.join(PARTIDAS, nombre + ".save")


@mcp.tool()
@registrada
def guardar_partida(nombre: Annotated[str, Field(description="Letras, números, guion y guion bajo")]) -> dict:
    """Guarda la partida. Si ya existía ese nombre, la anterior queda como copia en <nombre>.save.anterior."""
    ruta = _ruta_partida(nombre)
    datos = libAbadIA.save()
    if b"// dia" not in datos[:20]:
        return {"error": "el juego no ha podido generar la partida"}
    os.makedirs(PARTIDAS, exist_ok=True)
    with open(ruta + ".tmp", "wb") as f:
        f.write(datos)
    if os.path.exists(ruta):
        os.replace(ruta, ruta + ".anterior")
    os.replace(ruta + ".tmp", ruta)
    return {"guardada": nombre}


@mcp.tool()
@registrada
def cargar_partida(nombre: Annotated[str, Field(description="Nombre usado al guardar")]) -> dict:
    """Carga una partida guardada; la partida en curso se pierde si no se ha guardado antes."""
    ruta = _ruta_partida(nombre)
    if not os.path.isfile(ruta):
        hay = sorted(f[:-5] for f in os.listdir(PARTIDAS) if f.endswith(".save")) if os.path.isdir(PARTIDAS) else []
        return {"error": "no existe esa partida", "disponibles": hay}
    with open(ruta, "rb") as f:
        datos = f.read()
    actual = libAbadIA.save()
    if not libAbadIA.load(datos):
        libAbadIA.load(actual)  # fichero dañado: se recupera la partida en curso
        return {"error": "el fichero está dañado; sigue la partida en curso"}
    registro.archiva_partida(nombre, datos)
    return {"cargada": nombre}


if __name__ == "__main__":
    mcp.run()
