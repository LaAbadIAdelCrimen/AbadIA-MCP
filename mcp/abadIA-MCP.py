from fastmcp import FastMCP, Image
from ctypes import cdll, c_bool, c_int, c_char_p, c_size_t, c_longlong, create_string_buffer, sizeof, POINTER
import heapq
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


mcp.tool()(pulsar)  # sin decorar, para que `ir_a` también pueda llamarla


# --- Andar con el mapa de alturas de la pantalla en la que está Guillermo ---

AVANCE = [(1, 0), (0, -1), (-1, 0), (0, 1)]  # por orientación; en pantalla cambia con la cámara
LADO = 24  # la rejilla enseña las 16x16 casillas de la pantalla y 4 más por cada lado


def _rejilla():
    """Rejilla actual, con la casilla del mundo de su esquina y Guillermo. Da un paso sin tocar nada."""
    pulsar(tecla="nada", veces=1, porque="Miro el mapa de la pantalla")
    estado = libAbadIA.ultimo
    guillermo = _personaje(estado, "Guillermo")
    x0, y0 = (guillermo["posX"] & ~15) - 4, (guillermo["posY"] & ~15) - 4
    return estado["Rejilla"], x0, y0, guillermo


def _camino(rejilla, x0, y0, guillermo, destino, tapadas=()):
    """Órdenes de `pulsar` hasta el destino: el camino con menos pasos, contando los giros. None si no hay.

    Un personaje ocupa 2x2 casillas: la suya y las anteriores en x e y. Sube o baja una altura por casilla."""
    def altura(x, y):
        if not (0 < x - x0 < LADO and 0 < y - y0 < LADO) or (x, y) in tapadas:
            return None
        casillas = [rejilla[y - y0 - b][x - x0 - a] for a in (0, 1) for b in (0, 1)]
        propias = {(guillermo["posX"] - a, guillermo["posY"] - b) for a in (0, 1) for b in (0, 1)}
        for i, c in enumerate(casillas):
            if c >> 4 and (x - i // 2, y - i % 2) not in propias:
                return None  # hay otro personaje
        casillas = [c & 15 for c in casillas]
        return casillas if max(casillas) - min(casillas) <= 1 else None

    inicio = (guillermo["posX"], guillermo["posY"], guillermo["orientacion"])
    cola, vistos = [(0, inicio, ())], set()
    while cola:
        coste, (x, y, o), ordenes = heapq.heappop(cola)
        if (x, y, o) in vistos:
            continue
        vistos.add((x, y, o))
        if (x, y) == destino[:2] and destino[2] in (None, o):
            return ordenes
        for tecla, giro in (("izquierda", 1), ("derecha", -1)):
            heapq.heappush(cola, (coste + 1, (x, y, (o + giro) % 4), ordenes + ((tecla, 1),)))
        nx, ny = x + AVANCE[o][0], y + AVANCE[o][1]
        aqui = altura(x, y) or [rejilla[y - y0][x - x0] & 15]
        alli = altura(nx, ny)
        if alli and abs(max(alli) - max(aqui)) <= 1:
            if ordenes and ordenes[-1][0] == "arriba":
                siguientes = ordenes[:-1] + (("arriba", ordenes[-1][1] + 2),)
            else:
                siguientes = ordenes + (("arriba", 2),)
            heapq.heappush(cola, (coste + 2, (nx, ny, o), siguientes))
    return None


@mcp.tool()
def mapa() -> str:
    """Mapa de alturas de la pantalla actual, una letra por casilla (0-9, a-f), con G Guillermo y P otro
    personaje. Las columnas son x y las filas y; los 4 bordes de cada lado son de las pantallas vecinas.
    Se puede pasar de una casilla a otra si la altura cambia como mucho en 1. Gasta un paso."""
    rejilla, x0, y0, g = _rejilla()
    yo = {(g["posX"] - a, g["posY"] - b) for a in (0, 1) for b in (0, 1)}
    filas = ["Guillermo x=%d y=%d orientación=%d (0: x+, 1: y-, 2: x-, 3: y+; izquierda suma 1)" % (
        g["posX"], g["posY"], g["orientacion"]), "x de %d a %d" % (x0, x0 + LADO - 1)]
    for j, fila in enumerate(rejilla):
        filas.append("%3d %s" % (y0 + j, "".join(
            "G" if (x0 + i, y0 + j) in yo else "P" if c >> 4 else "%x" % (c & 15) for i, c in enumerate(fila))))
    return "\n".join(filas)


@mcp.tool()
def ir_a(
    x: Annotated[int, Field(description="Casilla x, según `mapa`. Puede ser del borde, para cambiar de pantalla")],
    y: Annotated[int, Field(description="Casilla y, según `mapa`")],
    orientacion: Annotated[int, Field(description="Hacia dónde acabar mirando (0-3), o -1 si da igual", ge=-1, le=3)] = -1,
    porque: Annotated[str, Field(description="Qué buscas con esta jugada, en una frase", max_length=300)] = ""
) -> dict:
    """
    Lleva a Guillermo a una casilla de la pantalla actual por el camino más corto, pulsando las mismas
    teclas que `pulsar`. Se detiene en cuanto cambia la pantalla, aparece una frase, cambia el obsequium o
    suena algo llamativo. Si algo le corta el paso, busca otro camino.
    """
    destino = (x, y, None if orientacion < 0 else orientacion)
    total, tapadas, resultado = 0, set(), {}
    for _ in range(6):
        rejilla, x0, y0, g = _rejilla()
        total += 1
        ordenes = _camino(rejilla, x0, y0, g, destino, tapadas)
        if ordenes is None:
            return {**resultado, "pasos": total, "motivo": "sin_camino", "x": g["posX"], "y": g["posY"]}
        for tecla, veces in ordenes:
            resultado = pulsar(tecla=tecla, veces=veces, porque=porque)
            if "error" in resultado:
                return resultado
            total += resultado["pasos"]
            if tecla != "arriba" and _personaje(libAbadIA.ultimo, "Guillermo")["orientacion"] == g["orientacion"]:
                resultado = pulsar(tecla=tecla, veces=1, porque="Repito el giro: estaba a media casilla")
                total += 1
            g = _personaje(libAbadIA.ultimo, "Guillermo")
            if resultado["motivo"] != "completado":
                break
        g = _personaje(libAbadIA.ultimo, "Guillermo")
        if resultado.get("motivo") not in (None, "completado", "bloqueado"):
            break
        if (g["posX"], g["posY"]) == (x, y) and destino[2] in (None, g["orientacion"]):
            resultado["motivo"] = "completado"
            break
        if resultado.get("motivo") == "bloqueado":
            dx, dy = AVANCE[g["orientacion"]]
            tapadas.add((g["posX"] + dx, g["posY"] + dy))
    return {**resultado, "pasos": total, "x": g["posX"], "y": g["posY"], "orientacion": g["orientacion"]}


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
