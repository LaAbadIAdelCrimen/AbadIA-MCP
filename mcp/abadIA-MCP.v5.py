from fastmcp import FastMCP
from ctypes import cdll,c_int,c_char_p,c_size_t,create_string_buffer,sizeof,POINTER
import json
from typing import Annotated, List, Optional, Dict, Any
from pydantic import BaseModel,Field
from datetime import datetime
import sys

# Constantes de control (copiadas del original)
(P1_UP ,
P1_LEFT,
P1_DOWN,
P1_RIGHT,
P1_BUTTON1,
P1_BUTTON2,
P2_UP,
P2_LEFT,
P2_DOWN,
P2_RIGHT,
P2_BUTTON1,
P2_BUTTON2,
START_1,
START_2,
COIN_1,
COIN_2,
SERVICE_1,
SERVICE_2,
KEYBOARD_A,
KEYBOARD_B,
KEYBOARD_C,
KEYBOARD_D,
KEYBOARD_E,
KEYBOARD_F,
KEYBOARD_G,
KEYBOARD_H,
KEYBOARD_I,
KEYBOARD_J,
KEYBOARD_K,
KEYBOARD_L,
KEYBOARD_M,
KEYBOARD_N,
KEYBOARD_O,
KEYBOARD_P,
KEYBOARD_Q,
KEYBOARD_R,
KEYBOARD_S,
KEYBOARD_T,
KEYBOARD_U,
KEYBOARD_V,
KEYBOARD_W,
KEYBOARD_X,
KEYBOARD_Y,
KEYBOARD_Z,
KEYBOARD_0,
KEYBOARD_1,
KEYBOARD_2,
KEYBOARD_3,
KEYBOARD_4,
KEYBOARD_5,
KEYBOARD_6,
KEYBOARD_7,
KEYBOARD_8,
KEYBOARD_9,
KEYBOARD_SPACE,
KEYBOARD_INTRO,
KEYBOARD_SUPR,
FUNCTION_1,
FUNCTION_2,
FUNCTION_3,
FUNCTION_4,
FUNCTION_5,
FUNCTION_6,
FUNCTION_7,
FUNCTION_8,
FUNCTION_9,
FUNCTION_10,
FUNCTION_11,
FUNCTION_12) = range(69)

Controles = c_int * 70

# Clase AbadIA original (mantenida para compatibilidad)
class AbadIA(object):
    def __init__(self):
        self.lib = cdll.LoadLibrary('./libAbadIA.so')
        self.lib.LibAbadIA_init()
        self.lib.LibAbadIA_step.restype = c_char_p
        self.lib.LibAbadIA_step.argtypes = [POINTER(c_int),c_char_p,c_size_t]
        self.lib.LibAbadIA_save.restype = c_char_p
        self.lib.LibAbadIA_save.argtypes = [c_char_p,c_size_t]
        self.lib.LibAbadIA_load.argtypes = [c_char_p]
        self.controles = Controles()

    def step(self, controles_lista=None):
        if controles_lista:
            self.controles[:] = controles_lista
        else:
            self.controles = Controles()
            
        result = create_string_buffer(10000)
        tmp = self.lib.LibAbadIA_step(self.controles,result,sizeof(result)).decode()
        self.controles = Controles()
        return json.loads(tmp)

    def load(self,input):
        return self.lib.LibAbadIA_load(input)

    def save(self,result,resultMaxLength):
        return self.lib.LibAbadIA_save(result,resultMaxLength)

# Instancia global
libAbadIA = AbadIA()

# Servidor MCP
mcp = FastMCP(
    name="MCP Server La Abadía del Crimen - v6 Optimizado", 
    instructions="""
Servidor MCP optimizado para La Abadía del Crimen con herramientas de alto nivel 
para navegación eficiente, seguimiento inteligente de NPCs y manejo del scroll de texto.
Incluye funciones de análisis automático y testing.
"""
)

# === HERRAMIENTAS BÁSICAS OPTIMIZADAS ===

@mcp.tool()
def obtener_estado_esencial() -> dict:
    """Obtiene solo la información esencial del estado actual del juego"""
    estado = libAbadIA.step()  # Paso sin acción para obtener estado
    
    # Extraer información de Guillermo y Adso
    personajes = estado.get('Personajes', estado.get('personajes', []))
    guillermo_pos = [136, 168]  # Posición por defecto
    guillermo_orientacion = 0
    guillermo_objetos = 0
    adso_pos = None
    adso_objetos = None
    otros_personajes = []
    
    for personaje in personajes:
        if personaje['nombre'] == 'Guillermo':
            guillermo_pos = [personaje['posX'], personaje['posY']]
            guillermo_orientacion = personaje['orientacion']
            guillermo_objetos = personaje['objetos']
        elif personaje['nombre'] == 'Adso':
            adso_pos = [personaje['posX'], personaje['posY']]
            adso_objetos = personaje['objetos']
        else:
            otros_personajes.append(personaje['nombre'])
    
    # Filtrar sonidos activos
    sonidos = estado.get('sonidos', estado.get('Sonidos', []))
    sonidos_activos = [i for i, sonido in enumerate(sonidos) if sonido == 1] if sonidos else []
    
    return {
        "dia": estado.get('dia', estado.get('Dia', 1)),
        "momento_dia": estado.get('momentoDia', estado.get('MomentoDia', 0)),
        "obsequium": estado.get('obsequium', estado.get('Obsequium', 0)),
        "ha_fracasado": estado.get('haFracasado', estado.get('HaFracasado', False)),
        "investigacion_completa": estado.get('investigacionCompleta', estado.get('InvestigacionCompleta', False)),
        "porcentaje": estado.get('porcentaje', estado.get('Porcentaje', 0)),
        "num_pantalla": estado.get('numPantalla', estado.get('NumPantalla', 23)),
        "planta": estado.get('planta', estado.get('Planta', 0)),
        "guillermo_pos": guillermo_pos,
        "guillermo_orientacion": guillermo_orientacion,
        "guillermo_objetos": guillermo_objetos,
        "adso_pos": adso_pos,
        "adso_objetos": adso_objetos,
        "sonidos_activos": sonidos_activos,
        "frases_activas": estado.get('frases', estado.get('Frases', [])),
        "otros_personajes": otros_personajes,
        "objetos_visibles": estado.get('objetos', estado.get('Objetos', []))
    }

@mcp.tool()
def ejecutar_accion(
    accion: Annotated[str, Field(description="Acción a ejecutar: 'avanzar', 'girar_derecha', 'girar_izquierda', 'controlar_adso', 'dejar_objeto', 'esperar'")],
    duracion: Annotated[int, Field(description="Número de ciclos para ejecutar la acción (por defecto 1)")] = 1
) -> dict:
    """Ejecuta una acción simple y devuelve el estado esencial resultante"""
    controles_base = [0] * 70
    
    if accion == "avanzar":
        controles_base[P1_UP] = 1
    elif accion == "girar_derecha":
        controles_base[P1_RIGHT] = 1
    elif accion == "girar_izquierda":
        controles_base[P1_LEFT] = 1
    elif accion == "controlar_adso":
        controles_base[P1_DOWN] = 1
    elif accion == "dejar_objeto":
        controles_base[P1_BUTTON1] = 1
    elif accion == "esperar":
        controles_base = [0] * 70  # Sin acción
    else:
        raise ValueError(f"Acción '{accion}' no válida")
    
    # Ejecutar la acción por la duración especificada
    for _ in range(duracion):
        libAbadIA.step(controles_base)
    
    return obtener_estado_esencial()

@mcp.tool()
def girar_hacia_orientacion(
    orientacion: Annotated[int, Field(description="Orientación objetivo: 0=Derecha, 1=Abajo, 2=Izquierda, 3=Arriba")]
) -> dict:
    """Gira Guillermo hacia la orientación especificada de la forma más eficiente"""
    if orientacion not in [0, 1, 2, 3]:
        raise ValueError(f"Orientación '{orientacion}' no válida. Valores válidos: 0-3")
    
    estado = obtener_estado_esencial()
    orientacion_actual = estado["guillermo_orientacion"]
    
    # Calcular giros necesarios (CORREGIDO)
    while orientacion_actual != orientacion:
        # Determinar la dirección más eficiente
        diff = (orientacion - orientacion_actual) % 4
        if diff <= 2:
            # Girar a la derecha es más eficiente
            ejecutar_accion("girar_derecha", 2)
            orientacion_actual = (orientacion_actual + 1) % 4
        else:
            # Girar a la izquierda es más eficiente
            ejecutar_accion("girar_izquierda", 2)
            orientacion_actual = (orientacion_actual - 1) % 4
        
        # Verificar orientación real después del giro
        estado_actual = obtener_estado_esencial()
        orientacion_actual = estado_actual["guillermo_orientacion"]
        
        # Evitar bucles infinitos
        if orientacion_actual == orientacion:
            break
    
    return obtener_estado_esencial()

@mcp.tool()
def avanzar_pasos(
    pasos: Annotated[int, Field(description="Número de pasos a avanzar en la dirección actual")]
) -> dict:
    """Avanza el número especificado de pasos en la dirección actual"""
    if pasos <= 0:
        raise ValueError("El número de pasos debe ser positivo")
    if pasos > 10:
        raise ValueError("Máximo 10 pasos por llamada para evitar problemas")
    
    for _ in range(pasos):
        # Avanzar requiere aproximadamente 3-4 ciclos por paso
        ejecutar_accion("avanzar", 4)
    
    return obtener_estado_esencial()

@mcp.tool()
def mover_a_orientacion_y_avanzar(
    orientacion: Annotated[int, Field(description="Orientación objetivo: 0=Derecha, 1=Abajo, 2=Izquierda, 3=Arriba")],
    pasos: Annotated[int, Field(description="Número de pasos a avanzar")]
) -> dict:
    """Comando compuesto: gira hacia una orientación y luego avanza los pasos especificados"""
    if pasos <= 0 or pasos > 10:
        raise ValueError("El número de pasos debe estar entre 1 y 10")
    
    # Girar primero
    girar_hacia_orientacion(orientacion)
    # Luego avanzar
    avanzar_pasos(pasos)
    
    return obtener_estado_esencial()

@mcp.tool()
def ejecutar_secuencia_acciones(
    secuencia: Annotated[List[str], Field(description="Lista de acciones a ejecutar en orden")]
) -> dict:
    """Ejecuta una secuencia de acciones simples"""
    if len(secuencia) > 20:
        raise ValueError("Máximo 20 acciones por secuencia")
    
    acciones_validas = ["avanzar", "girar_derecha", "girar_izquierda", "controlar_adso", "dejar_objeto", "esperar"]
    
    for accion_str in secuencia:
        if accion_str not in acciones_validas:
            raise ValueError(f"Acción '{accion_str}' no válida en la secuencia")
        ejecutar_accion(accion_str, 1)
    
    return obtener_estado_esencial()

@mcp.tool()
def obtener_mapa_rejilla() -> List[List[int]]:
    """Obtiene la rejilla de la pantalla actual para análisis de navegación"""
    estado = libAbadIA.step()  # Paso en vacío para obtener estado actual
    return estado.get('rejilla', estado.get('Rejilla', []))

@mcp.tool()
def analizar_objetos_guillermo() -> Dict[str, bool]:
    """Analiza qué objetos tiene Guillermo actualmente"""
    estado = obtener_estado_esencial()
    objetos = estado["guillermo_objetos"]
    
    return {
        "libro": bool(objetos & 0x80),
        "guantes": bool(objetos & 0x40),
        "gafas": bool(objetos & 0x20),
        "pergamino": bool(objetos & 0x10),
        "llave1": bool(objetos & 0x08),
        "llave2": bool(objetos & 0x04),
        "llave3": bool(objetos & 0x02),
        "lampara": bool(objetos & 0x01)
    }

# === HERRAMIENTAS NUEVAS INTELIGENTES ===

@mcp.tool()
def analizar_situacion_npc() -> dict:
    """
    Analiza la situación actual con NPCs para determinar la mejor estrategia.
    Identifica si hay regaños, información, o movimiento libre.
    """
    estado = obtener_estado_esencial()
    
    analisis = {
        "frases_activas": estado["frases_activas"],
        "npcs_presentes": [],
        "recomendacion": "observar",
        "justificacion": ""
    }
    
    # Identificar NPCs (obtener información completa)
    estado_completo = libAbadIA.step()
    personajes = estado_completo.get('Personajes', estado_completo.get('personajes', []))
    
    for personaje in personajes:
        if personaje["nombre"] not in ["Guillermo", "Adso"]:
            analisis["npcs_presentes"].append({
                "nombre": personaje["nombre"],
                "posicion": [personaje["posX"], personaje["posY"]],
                "orientacion": personaje["orientacion"],
                "altura": personaje["altura"]
            })
    
    frases = estado["frases_activas"]
    
    # Análisis de frases
    if 8 in frases:
        analisis["recomendacion"] = "quedarse_quieto"
        analisis["justificacion"] = "Frase 8 (OS ORDENO QUE VENGAIS) detectada - el Abad nos regaña"
    elif 1 in frases or 2 in frases:
        analisis["recomendacion"] = "seguir_informacion"
        analisis["justificacion"] = "Frases informativas activas - seguir mientras habla"
    elif not frases:
        analisis["recomendacion"] = "seguir_libremente"
        analisis["justificacion"] = "No hay frases activas - seguir movimiento del NPC"
    else:
        analisis["recomendacion"] = "esperar_scroll"
        analisis["justificacion"] = f"Frases desconocidas activas: {frases} - esperar a ver qué sucede"
    
    return analisis

@mcp.tool()
def esperar_scroll_completo(
    verificar_frases: Annotated[bool, Field(description="Si debe verificar que no hay frases activas antes de continuar")] = True,
    max_espera: Annotated[int, Field(description="Máximo de ciclos a esperar")] = 25
) -> dict:
    """
    Espera hasta que el scroll de texto se complete.
    Útil para no interrumpir diálogos importantes.
    """
    resultado = {
        "ciclos_esperados": 0,
        "frases_inicial": [],
        "frases_final": [],
        "scroll_completado": False
    }
    
    # Obtener estado inicial
    estado_inicial = obtener_estado_esencial()
    resultado["frases_inicial"] = estado_inicial["frases_activas"]
    
    if verificar_frases:
        # Modo 1: Esperar hasta que no haya frases activas
        for ciclo in range(max_espera):
            ejecutar_accion("esperar", 1)
            estado = obtener_estado_esencial()
            resultado["ciclos_esperados"] = ciclo + 1
            
            frases_actuales = estado["frases_activas"]
            resultado["frases_final"] = frases_actuales
            
            # Si no hay frases, el scroll terminó
            if not frases_actuales:
                resultado["scroll_completado"] = True
                break
    else:
        # Modo 2: Espera fija
        for ciclo in range(max_espera):
            ejecutar_accion("esperar", 1)
            resultado["ciclos_esperados"] = ciclo + 1
        
        estado_final = obtener_estado_esencial()
        resultado["frases_final"] = estado_final["frases_activas"]
        resultado["scroll_completado"] = True
    
    return resultado

@mcp.tool()
def seguir_npc_inteligente(
    npc_nombre: Annotated[str, Field(description="Nombre del NPC a seguir (ej: 'Abad', 'Severino')")],
    distancia_optima: Annotated[int, Field(description="Distancia óptima en píxeles")] = 4,
    max_ciclos: Annotated[int, Field(description="Máximo número de ciclos a seguir")] = 10
) -> dict:
    """
    Sigue inteligentemente a un NPC manteniendo distancia óptima.
    Distingue entre scroll de información y regaño.
    """
    resultado = {
        "ciclos_ejecutados": 0,
        "npc_encontrado": False,
        "comportamiento_detectado": "desconocido",
        "razon_parada": "desconocida",
        "estado_final": None
    }
    
    sys.stderr.write("EMPIENZO A SEGUIR\n")
    for ciclo in range(max_ciclos):
        # Analizar situación actual
        analisis = analizar_situacion_npc()
       
        sys.stderr.write("el analisis recomienda "+analisis["recomendacion"]+"\n")
        resultado["ciclos_ejecutados"] = ciclo + 1
        
        # Buscar el NPC
        npc = None
        for npc_info in analisis["npcs_presentes"]:
            if npc_info["nombre"] == npc_nombre:
                npc = npc_info
                resultado["npc_encontrado"] = True
                break
        
        if not npc:
            resultado["razon_parada"] = "npc_no_encontrado"
            break
        
        # Obtener posición de Guillermo
        estado = obtener_estado_esencial()
        guillermo_pos = estado["guillermo_pos"]
        
        # Verificar recomendación del análisis
        if analisis["recomendacion"] == "quedarse_quieto":
            resultado["comportamiento_detectado"] = "regano"
            resultado["razon_parada"] = "regano_detectado"
            break
        elif analisis["recomendacion"] == "esperar_scroll":
            # Esperar un poco más para que termine el scroll
            ejecutar_accion("esperar", 3)
            continue
        
        # Calcular distancia al NPC
        dx = npc["posicion"][0] - guillermo_pos[0]
        dy = npc["posicion"][1] - guillermo_pos[1]
        distancia = (dx**2 + dy**2)**0.5
        
        # Si estamos muy lejos, acercarse
        if distancia > distancia_optima + 2:
            # Determinar dirección (CORREGIDO según orientaciones aprendidas)
            if abs(dx) > abs(dy):
                # Moverse horizontalmente
                if dx > 0:
                    orientacion_objetivo = 0  # Derecha (Este)
                else:
                    orientacion_objetivo = 2  # Izquierda (Oeste)
            else:
                # Moverse verticalmente
                if dy > 0:
                    orientacion_objetivo = 3  # Arriba (Norte - Y aumenta)
                else:
                    orientacion_objetivo = 1  # Abajo (Sur - Y disminuye)
            
            # Girar y avanzar
            girar_hacia_orientacion(orientacion_objetivo)
            ejecutar_accion("avanzar", 2)
        
        # Si estamos muy cerca, alejarse un poco
        elif distancia < distancia_optima - 1:
            # Orientación opuesta
            orientacion_actual = estado["guillermo_orientacion"]
            orientacion_opuesta = (orientacion_actual + 2) % 4
            
            girar_hacia_orientacion(orientacion_opuesta)
            ejecutar_accion("avanzar", 1)
            # Volver a orientación hacia el NPC
            if abs(dx) > abs(dy):
                orientacion_npc = 0 if dx > 0 else 2
            else:
                orientacion_npc = 3 if dy > 0 else 1
            girar_hacia_orientacion(orientacion_npc)
        
        # Si la distancia es óptima, solo observar
        else:
            resultado["razon_parada"] = "distancia_optima_mantenida"
            ejecutar_accion("esperar", 1)
        
        # Verificar si cambió de pantalla
        estado_nuevo = obtener_estado_esencial()
        if estado_nuevo["num_pantalla"] != estado["num_pantalla"]:
            resultado["razon_parada"] = "cambio_pantalla"
            break
    
    if ciclo >= max_ciclos - 1:
        resultado["razon_parada"] = "max_ciclos_alcanzado"
    
    resultado["estado_final"] = obtener_estado_esencial()
    sys.stderr.write("ACABE DE SEGUIR\n")
    return resultado

# === HERRAMIENTAS DE TESTING ===

@mcp.tool()
def ejecutar_test_automatico(
    tipo_test: Annotated[str, Field(description="Tipo de test: 'seguimiento', 'scroll', 'analisis', 'completo'")]
) -> dict:
    """Ejecuta tests automáticos de las funciones MCP"""
    resultados = {
        "timestamp": datetime.now().isoformat(),
        "tipo_test": tipo_test,
        "tests_ejecutados": [],
        "tests_exitosos": 0,
        "tests_fallidos": 0
    }
    
    def ejecutar_test(nombre, funcion_test):
        try:
            resultado = funcion_test()
            if isinstance(resultado, dict) and len(resultado) > 0:
                resultados["tests_exitosos"] += 1
                resultados["tests_ejecutados"].append({"nombre": nombre, "exito": True, "resultado": "OK"})
            else:
                resultados["tests_fallidos"] += 1
                resultados["tests_ejecutados"].append({"nombre": nombre, "exito": False, "error": "resultado_vacio"})
        except Exception as e:
            resultados["tests_fallidos"] += 1
            resultados["tests_ejecutados"].append({"nombre": nombre, "exito": False, "error": str(e)})
    
    # Tests básicos
    ejecutar_test("obtener_estado_esencial", lambda: obtener_estado_esencial())
    ejecutar_test("obtener_mapa_rejilla", lambda: obtener_mapa_rejilla())
    ejecutar_test("analizar_objetos_guillermo", lambda: analizar_objetos_guillermo())
    
    if tipo_test in ["analisis", "completo"]:
        ejecutar_test("analizar_situacion_npc", lambda: analizar_situacion_npc())
    
    if tipo_test in ["scroll", "completo"]:
        ejecutar_test("esperar_scroll_1_ciclo", lambda: esperar_scroll_completo(max_espera=1))
    
    if tipo_test in ["seguimiento", "completo"]:
        ejecutar_test("seguimiento_corto", lambda: seguir_npc_inteligente("Abad", max_ciclos=2))
    
    total = resultados["tests_exitosos"] + resultados["tests_fallidos"]
    resultados["porcentaje_exito"] = round((resultados["tests_exitosos"] / total) * 100, 2) if total > 0 else 0
    
    return resultados

# === HERRAMIENTAS ORIGINALES (COMPATIBILIDAD) ===

@mcp.tool()
def multistep(listaControlesxPaso: Annotated[List[List[int]], Field(description="lista de lista de controles")]) -> List[dict]:
    """Avanza n pasos en la simulación (compatibilidad con versión original)"""
    resultados = []
    for sublist in listaControlesxPaso:
        resultado = step(sublist)
        resultados.append(resultado)
    return resultados

@mcp.tool()
def step(controles: Annotated[List[int], Field(description="Lista de 70 controles")]) -> dict:
    """Avanza un paso en la simulación (compatibilidad con versión original)"""
    return libAbadIA.step(controles)

@mcp.tool()
def paso_raw_compatible(
    controles: Annotated[List[int], Field(description="Lista de 70 controles (compatibilidad con MCP original)")]
) -> dict:
    """Herramienta de compatibilidad con el MCP original para casos especiales"""
    return libAbadIA.step(controles)

if __name__ == "__main__":
    mcp.run()
