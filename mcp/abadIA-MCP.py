from fastmcp import FastMCP
from ctypes import cdll, c_int, c_char_p, c_size_t, create_string_buffer, sizeof, POINTER
import json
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
        self.controles = Controles()

    def step(self, controles_lista=None):
        if controles_lista:
            self.controles[:] = controles_lista
        else:
            self.controles = Controles()
            
        result = create_string_buffer(10000)
        tmp = self.lib.LibAbadIA_step(self.controles, result, sizeof(result)).decode()
        self.controles = Controles()
        return json.loads(tmp)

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

if __name__ == "__main__":
    mcp.run()
