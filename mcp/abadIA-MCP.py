from fastmcp import FastMCP, Image
from ctypes import cdll, c_bool, c_int, c_char_p, c_size_t, create_string_buffer, sizeof, POINTER
import json
import struct
import zlib
from typing import Annotated, List
from pydantic import Field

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

# Servidor MCP básico
mcp = FastMCP(name="MCP Abadía - Mínimo Funcional")

@mcp.tool()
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
def ejecutar_comando_alto_nivel(
    comando: Annotated[str, Field(description="'seguir_abad'")] = "seguir_abad"
) -> dict:
    """Comando simple"""
    if comando == "seguir_abad":
        return seguir_npc_completo("Abad", 100)
    else:
        return {"error": "comando no reconocido"}

@mcp.tool()
def step(controles: Annotated[List[int], Field(description="Lista de 70 controles")]) -> dict:
    """Step básico"""
    return libAbadIA.step(controles)

# --- Herramientas para jugar viendo solo lo que ve un humano ---

@mcp.tool()
def ver_pantalla() -> Image:
    """Devuelve la pantalla actual del juego como imagen, sin avanzar la simulación."""
    pixeles, paleta = libAbadIA.pantalla()
    filas = []
    for y in range(200):
        fila = pixeles[y * 640:(y + 1) * 640]
        doble = bytearray(1280)
        doble[0::2] = fila
        doble[1::2] = fila
        filas.append((b"\0" + bytes(doble)) * 4)  # 640x200 -> 1280x800

    def trozo(tipo, datos):
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))

    png = (b"\x89PNG\r\n\x1a\n"
           + trozo(b"IHDR", struct.pack(">IIBBBBB", 1280, 800, 8, 3, 0, 0, 0))
           + trozo(b"PLTE", paleta)
           + trozo(b"IDAT", zlib.compress(b"".join(filas)))
           + trozo(b"IEND", b""))
    return Image(data=png, format="png")


if __name__ == "__main__":
    mcp.run()
