from fastmcp import FastMCP, Image
from ctypes import cdll, c_bool, c_int, c_char_p, c_size_t, c_longlong, create_string_buffer, sizeof, POINTER
import inspect
import json
import os
import re
from typing import Annotated, List
from pydantic import Field

import oscuridad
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

    def apagada(self):
        """La zona de juego (las 160 líneas de arriba) está casi toda negra."""
        pixeles, paleta = self.pantalla()
        negros = {i for i in range(256) if paleta[3 * i:3 * i + 3] == b"\0\0\0"}
        zona = pixeles[64:640 * 160:16]
        return sum(p in negros for p in zona) > 0.9 * len(zona)

    def pergamino(self, nombre):
        """Un pergamino en castellano de los que el juego enseña al jugador."""
        try:
            textos = (c_char_p * 8).in_dll(self.lib, "_ZN6Abadia9Pergamino%d%sE" % (len(nombre), nombre))
        except ValueError:  # librería sin ese texto
            return ""
        # un renglón por línea, con las palabras partidas; los créditos del final no hacen falta
        texto = textos[0].decode("utf-8", "replace").split("autor:")[0].strip("\x1a")
        texto = re.sub(r"-\s*\r", "", texto).replace("\n", "\r\r")
        if nombre == "pergaminoInicio":  # este dibuja la ñ con la w
            texto = texto.replace("w", "ñ")
        parrafos = (" ".join(p.split()).replace(" ,", ",") for p in texto.split("\r\r"))
        return "\n".join(p for p in parrafos if p)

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

# Instrucciones originales del juego (Opera Soft, 1987), adaptadas a estas herramientas
MANUAL = """INTRODUCCIÓN
%s

PRÓLOGO
%s

MANEJO DEL TECLADO
Guillermo puede ser dirigido mediante tres teclas:
- Avanzar: cursor arriba ("arriba") o A.
- Giro a la derecha: cursor derecha ("derecha") o K.
- Giro a la izquierda: cursor izquierda ("izquierda") o L.
Su novicio puede ser manejado, aunque todo dentro de la pantalla en la que se encuentra Guillermo,
con cursor abajo ("abajo") o Z. Mientras se pulse, el novicio se dirigirá a la misma dirección a la
que mire Guillermo, a menos que se encuentre un obstáculo.
Para coger objetos, basta con colocarse enfrente de éstos. Guillermo puede coger seis objetos y su
novicio otros dos distintos. Para dejar los objetos se puede pulsar Espacio ("espacio"), dejándose
siempre el objeto que aparece más a la izquierda del marcador, en el que sólo aparecen los objetos
que lleva Guillermo y son los únicos que se pueden dejar.

DIFERENCIAS CON EL ORIGINAL
- Las situaciones se graban y se recuperan con `guardar_partida` y `cargar_partida`, no con el teclado.
- No hace falta la tecla de pausa: el tiempo solo pasa mientras se pulsa algo o se espera.
- El juego puede cerrarse o quedarse colgado, como cualquier programa u ordenador. No es un error de quien juega. Hay
  situaciones que lo provocan: graba a menudo y, si pasa, recupera la última partida y evita repetir lo mismo en el
  mismo sitio. Lo que no se haya grabado hay que volver a jugarlo.

Juega solo con lo que devuelven estas herramientas. No leas las partidas guardadas, los registros ni el
código del juego: contienen datos que un jugador no ve.""" % (libAbadIA.pergamino("pergaminoIntroduccion"), libAbadIA.pergamino("pergaminoInicio"))


def con_manual(f):
    """Añade el manual a la descripción: no todos los clientes enseñan las instrucciones del servidor."""
    f.__doc__ = inspect.cleandoc(f.__doc__) + "\n\n" + MANUAL
    return f


# Servidor MCP básico
mcp = FastMCP(name="MCP Abadía - Mínimo Funcional", instructions=MANUAL)

@mcp.tool()
@registrada
def step(
    controles: Annotated[List[int], Field(description="Lista de 70 números: 1 si el control está pulsado y 0 si no", min_length=70, max_length=70)]
) -> dict:
    """
    Avanza un solo paso del juego con los controles pulsados y devuelve en JSON lo que hay en la pantalla.

    Posición de cada control en la lista: 0 cursor arriba, 1 cursor izquierda, 2 cursor abajo, 3 cursor
    derecha, 4 espacio, 18 a 43 las letras de la A a la Z y 44 a 53 los números del 0 al 9. Se pueden pulsar
    varios a la vez. Todo a 0 es esperar. Avanzar una casilla cuesta 2 pasos.

    Campos, siempre los mismos:
    - dia, obsequium: lo que pone el marcador.
    - momentoDia: 0 noche, 1 prima, 2 tercia, 3 sexta, 4 nona, 5 vísperas, 6 completas.
    - numPantalla, planta: la pantalla que se ve y su planta.
    - Personajes, Objetos: los que hay en esa pantalla, con posX, posY y altura. orientacion: 0 hacia +X,
      1 hacia -Y, 2 hacia -X, 3 hacia +Y. En Guillermo y Adso, objetos es la suma de los que llevan.
    - Rejilla: alturas del suelo, 24 filas (Y) de 24 casillas (X). Rejilla[0][0] es la casilla
      X = posX - posX % 16 - 4, Y = posY - posY % 16 - 4, con la posición de Guillermo. De 0 a 15 es la altura;
      si Guillermo no sale en Personajes, la cámara se ha ido con otro y cuenta la posición de ese;
      con 16 o más la casilla está ocupada, y la altura es el resto de dividir entre 16.
      -1 es que esa casilla no se ve.
    - En una sala a oscuras, Personajes, Objetos y Rejilla solo traen lo que está iluminado, más Guillermo.
    - sonidos: 12 valores, 1 si suena: abrir puerta, golpes en una puerta, campanas, cerrar puerta, coger
      objeto, dejar objeto, sonido extraño, música de final, de fondo y de inicio, pasos, tintineo.
    - frases: número de cada frase que ha salido, la más reciente primero. estado_scroll: si se está
      mostrando una. El texto lo da `pulsar`.
    - haFracasado: la partida ha terminado. investigacionCompleta: ha terminado porque se ha resuelto.
    - porcentaje: parte resuelta de la investigación. Como en el juego, solo se sabe al terminar la partida:
      mientras haFracasado es falso vale 0, aunque se haya avanzado.

    Con la partida terminada, carga una guardada o repite espacio hasta que empiece otra: no lo hace
    mientras se muestra la última frase.
    """
    controles[:] = _traduce(controles)  # en la misma lista: el registro anota lo que recibe el juego
    return _visible(libAbadIA.step(controles))

# --- Herramientas para jugar viendo solo lo que ve un humano ---

# Las del manual, más las que lee el juego
TECLAS = {
    "arriba": P1_UP, "a": P1_UP,
    "izquierda": P1_LEFT, "l": P1_LEFT,
    "derecha": P1_RIGHT, "k": P1_RIGHT,
    "abajo": P1_DOWN, "z": P1_DOWN,
    "espacio": P1_BUTTON1,        # deja un objeto; tras morir, empieza otra partida
    "n": KEYBOARD_N, "q": KEYBOARD_Q, "r": KEYBOARD_R, "s": KEYBOARD_S,
}
# El resto del teclado del CPC: se puede pulsar, pero el juego original no le hace caso. No se pasa a la
# librería porque en ella algunas letras y números son atajos de desarrollo, con ventaja para quien juega
TECLADO = (set("abcdefghijklmnopqrstuvwxyz0123456789-^@[]:;,./\\") | {"f%d" % n for n in range(10)}
           | {"arriba", "abajo", "izquierda", "derecha", "espacio", "intro", "ctrl", "mayus", "bloqmayus",
              "tab", "esc", "del", "clr", "copy"})


def _indices(tecla):
    """Controles de una tecla o de varias unidas con +. None si alguna no está en el teclado."""
    if tecla == "nada":
        return set()
    teclas = tecla.split("+")
    return {TECLAS[t] for t in teclas if t in TECLAS} if TECLADO.issuperset(teclas) else None


def _traduce(controles):
    """Los controles de `step` con las mismas teclas que `pulsar`."""
    nombres = {P1_UP: "arriba", P1_LEFT: "izquierda", P1_DOWN: "abajo", P1_RIGHT: "derecha",
               P1_BUTTON1: "espacio", KEYBOARD_SPACE: "espacio"}
    nombres.update((KEYBOARD_A + i, letra) for i, letra in enumerate("abcdefghijklmnopqrstuvwxyz"))
    pulsados = {TECLAS.get(nombres.get(i)) for i, c in enumerate(controles) if c}
    return [int(i in pulsados) for i in range(70)]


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
TERMINADA = re.compile(rb"^\s*1\s*// haFracasado", re.M)  # así lo escribe el juego en la partida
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


def _porcentaje(estado):
    """El juego solo lo enseña al terminar la partida."""
    return estado["porcentaje"] if estado["haFracasado"] else 0


def _visible(estado):
    """Quita del estado lo que un jugador no ve nunca, sin cambiar los campos de un paso a otro."""
    visible = {k: v for k, v in estado.items() if k not in ("bonus", "numeroRomano")}
    visible["porcentaje"] = _porcentaje(estado)
    return oscuridad.recorta(visible, libAbadIA.apagada)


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
        "porcentaje": _porcentaje(estado),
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
    tecla: Annotated[str, Field(description="Cualquier tecla del Amstrad CPC: arriba, abajo, izquierda, derecha, espacio, letras, números, f0 a f9, intro, ctrl, mayus, tab, esc, del... Para pulsar varias a la vez, únelas con +, por ejemplo ctrl+f1. nada es esperar")],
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
    porcentaje es la parte resuelta de la investigación. Como en el juego, solo se sabe al terminar la
    partida: hasta entonces vale 0, aunque se haya avanzado.
    """
    tecla = "".join(tecla.lower().split())
    indices = _indices(tecla)
    if indices is None:
        return {"error": f"tecla desconocida: {tecla}", "teclas": sorted(TECLADO) + ["nada"]}
    if libAbadIA.ultimo and libAbadIA.ultimo["haFracasado"]:
        if P1_BUTTON1 not in indices:
            return {"error": "la partida ha terminado: carga una partida guardada o pulsa espacio para empezar otra",
                    "porcentaje": _porcentaje(libAbadIA.ultimo)}
        veces = 200  # el juego no empieza otra partida hasta que acaba la última frase
    controles = [int(i in indices) for i in range(70)]
    quien = "Guillermo" if P1_UP in indices else "Adso" if P1_DOWN in indices else None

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
    """Guarda la partida. Si ya existía ese nombre, conserva una copia de la anterior. Si ha terminado, no se puede."""
    ruta = _ruta_partida(nombre)
    if libAbadIA.ultimo and libAbadIA.ultimo["haFracasado"]:
        return {"error": "la partida ha terminado: ya no se puede guardar"}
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
    if TERMINADA.search(datos):
        return {"error": "esa partida ya estaba terminada; sigue la partida en curso"}
    actual = libAbadIA.save()
    if not libAbadIA.load(datos):
        libAbadIA.load(actual)  # fichero dañado: se recupera la partida en curso
        return {"error": "el fichero está dañado; sigue la partida en curso"}
    registro.archiva_partida(nombre, datos)
    return {"cargada": nombre}


if __name__ == "__main__":
    mcp.run()
