from fastmcp import FastMCP
from ctypes import cdll,c_int,c_char_p,c_size_t,create_string_buffer,sizeof,POINTER
import json
import os
from typing import Annotated, List, Optional, Dict, Any
from pydantic import BaseModel,Field
from datetime import datetime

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

# Descripciones para documentación (mantenidas del original)
controlesDescription = """
Una lista representado pulsaciones de teclas. 
La simulación de la abadía del crimen se basa en una simulación genérica por lo que están disponibles todas las teclas de ordenadores o máquinas recreativas, aunque muchas no son necesarias para el juego en concreto.
La lista contiene los siguientes elmentos en orden:
P1_UP , equivalente a pulsar el cursor arriba o mover un joystick arriba
P1_LEFT, equivalente a pulsar el cursor izquierda o mover un joystick a la izquierda
P1_DOWN, equivalente a pulsar el cursor abajo o mover mover un joystick abajo
P1_RIGHT, equivalente a pulsar el cursor derecha o mover un joystick a la derecha
P1_BUTTON1, equivalente a pulsar la barra espaciadora o pulsar el botón principal de un joystick o mando
P1_BUTTON2, equivalente a pulsar el botón secundario de un joystick o mando
...
Así que si en la primera posición de la lista (correspondiente a P1_UP) se indica el valor 1, la emulación interpretará que se está pulsando esa tecla en ese ciclo. Si el valor es cero, la tecla no estaría pulsada.
"""

mcpInstruction = """
Servidor MCP optimizado para La Abadía del Crimen con herramientas de alto nivel 
para navegación eficiente, seguimiento inteligente de NPCs, manejo del scroll de texto,
y sistema completo de guardado/carga de partidas. Incluye funciones de análisis automático 
y testing en escenarios reales del juego.

Versión 6: Corrige bucles infinitos, añade sistema robusto de seguimiento y guardado de partidas.
"""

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

    def load(self, input_data):
        return self.lib.LibAbadIA_load(input_data)

    def save(self, result_buffer, result_max_length):
        return self.lib.LibAbadIA_save(result_buffer, result_max_length)

# Instancia global
libAbadIA = AbadIA()

# Servidor MCP
mcp = FastMCP(name="MCP Server La Abadía del Crimen - v6", instructions=mcpInstruction)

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
    intentos = 0
    max_intentos = 4  # Evitar bucles infinitos
    
    # Calcular giros necesarios
    while orientacion_actual != orientacion and intentos < max_intentos:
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
        intentos += 1
    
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

# === SISTEMA DE GUARDADO/CARGA ===

@mcp.tool()
def guardar_partida(
    nombre_partida: Annotated[str, Field(description="Nombre identificativo de la partida (ej: 'abad_encontrado', 'pantalla25_severino')")]
) -> dict:
    """Guarda la partida actual con un nombre identificativo"""
    # Crear directorio si no existe
    save_dir = "/tmp/abadia_saves"
    os.makedirs(save_dir, exist_ok=True)
    
    # Nombre del archivo
    filename = f"{nombre_partida}.sav"
    filepath = os.path.join(save_dir, filename)
    
    try:
        # Usar la función de guardado nativa
        result = create_string_buffer(50000)  # Buffer más grande para datos de guardado
        saved_data = libAbadIA.save(result, sizeof(result))
        
        # Escribir a archivo
        with open(filepath, 'wb') as f:
            f.write(saved_data)
        
        # Obtener estado actual para logging
        estado = obtener_estado_esencial()
        
        return {
            "exito": True,
            "archivo": filepath,
            "estado_guardado": {
                "pantalla": estado["num_pantalla"],
                "obsequium": estado["obsequium"],
                "guillermo_pos": estado["guillermo_pos"],
                "otros_personajes": estado["otros_personajes"]
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "exito": False,
            "error": str(e),
            "archivo": filepath
        }

@mcp.tool()
def cargar_partida(
    nombre_partida: Annotated[str, Field(description="Nombre de la partida a cargar")]
) -> dict:
    """Carga una partida previamente guardada"""
    save_dir = "/tmp/abadia_saves"
    filename = f"{nombre_partida}.sav"
    filepath = os.path.join(save_dir, filename)
    
    if not os.path.exists(filepath):
        return {
            "exito": False,
            "error": f"Partida '{nombre_partida}' no encontrada",
            "archivo": filepath
        }
    
    try:
        # Leer archivo
        with open(filepath, 'rb') as f:
            save_data = f.read()
        
        # Cargar en el juego
        libAbadIA.load(save_data)
        
        # Verificar estado después de cargar
        estado = obtener_estado_esencial()
        
        return {
            "exito": True,
            "archivo": filepath,
            "estado_cargado": {
                "pantalla": estado["num_pantalla"],
                "obsequium": estado["obsequium"],
                "guillermo_pos": estado["guillermo_pos"],
                "otros_personajes": estado["otros_personajes"]
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "exito": False,
            "error": str(e),
            "archivo": filepath
        }

@mcp.tool()
def listar_partidas_guardadas() -> dict:
    """Lista todas las partidas guardadas disponibles"""
    save_dir = "/tmp/abadia_saves"
    partidas = []
    
    if os.path.exists(save_dir):
        for filename in os.listdir(save_dir):
            if filename.endswith('.sav'):
                filepath = os.path.join(save_dir, filename)
                stat = os.stat(filepath)
                
                partidas.append({
                    "nombre": filename[:-4],  # Sin extensión .sav
                    "archivo": filename,
                    "tamaño_kb": round(stat.st_size / 1024, 2),
                    "fecha_modificacion": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
    
    return {
        "directorio": save_dir,
        "total_partidas": len(partidas),
        "partidas": sorted(partidas, key=lambda x: x["fecha_modificacion"], reverse=True)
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
def seguir_npc_robusto(
    npc_nombre: Annotated[str, Field(description="Nombre del NPC a seguir")],
    max_movimientos: Annotated[int, Field(description="Máximo número de movimientos permitidos")] = 5,
    distancia_min: Annotated[int, Field(description="Distancia mínima al NPC")] = 2,
    distancia_max: Annotated[int, Field(description="Distancia máxima al NPC")] = 8
) -> dict:
    """
    Sigue a un NPC de forma robusta con múltiples condiciones de salida.
    Evita bucles infinitos limitando movimientos y detectando bloqueos.
    """
    resultado = {
        "inicio": datetime.now().isoformat(),
        "npc_objetivo": npc_nombre,
        "movimientos_realizados": 0,
        "max_movimientos": max_movimientos,
        "historial_posiciones": [],
        "estado_final": None,
        "razon_parada": "no_iniciado",
        "exito": False
    }
    
    # Estado inicial
    estado_inicial = obtener_estado_esencial()
    pos_inicial = tuple(estado_inicial["guillermo_pos"])
    resultado["historial_posiciones"].append(pos_inicial)
    
    # Buscar NPC inicial
    analisis_inicial = analizar_situacion_npc()
    npc_encontrado = None
    for npc in analisis_inicial["npcs_presentes"]:
        if npc["nombre"] == npc_nombre:
            npc_encontrado = npc
            break
    
    if not npc_encontrado:
        resultado["razon_parada"] = "npc_no_encontrado"
        resultado["estado_final"] = estado_inicial
        return resultado
    
    resultado["npc_posicion_inicial"] = npc_encontrado["posicion"]
    
    # Bucle principal de seguimiento
    for movimiento in range(max_movimientos):
        # Analizar situación actual
        analisis = analizar_situacion_npc()
        estado_actual = obtener_estado_esencial()
        pos_actual = tuple(estado_actual["guillermo_pos"])
        
        # Buscar NPC actual
        npc_actual = None
        for npc in analisis["npcs_presentes"]:
            if npc["nombre"] == npc_nombre:
                npc_actual = npc
                break
        
        if not npc_actual:
            resultado["razon_parada"] = "npc_desaparecido"
            break
        
        # CONDICIÓN 1: Si nos regañan, parar inmediatamente
        if analisis["recomendacion"] == "quedarse_quieto":
            resultado["razon_parada"] = "regano_detectado"
            resultado["exito"] = True  # Detectamos regaño correctamente
            break
        
        # CONDICIÓN 2: Calcular distancia
        dx = npc_actual["posicion"][0] - pos_actual[0]
        dy = npc_actual["posicion"][1] - pos_actual[1]
        distancia = (dx**2 + dy**2)**0.5
        
        # CONDICIÓN 3: Si estamos en rango óptimo, solo observar
        if distancia_min <= distancia <= distancia_max:
            # Estamos bien posicionados, solo observar
            ejecutar_accion("esperar", 2)
            resultado["razon_parada"] = "distancia_optima"
            resultado["exito"] = True
            break
        
        # CONDICIÓN 4: Detectar si nos hemos movido (evitar bloqueos)
        if movimiento > 0 and pos_actual == resultado["historial_posiciones"][-1]:
            # No nos movimos en el último intento
            resultado["razon_parada"] = "bloqueado_sin_movimiento"
            break
        
        # CONDICIÓN 5: Detectar bucle de posiciones
        if pos_actual in resultado["historial_posiciones"][:-1]:
            resultado["razon_parada"] = "bucle_posiciones_detectado"
            break
        
        # Registrar posición actual
        resultado["historial_posiciones"].append(pos_actual)
        resultado["movimientos_realizados"] = movimiento + 1
        
        # MOVIMIENTO: Solo si necesitamos acercarnos o alejarnos
        if distancia > distancia_max:
            # Muy lejos, acercarse
            if abs(dx) > abs(dy):
                # Movimiento horizontal predominante
                orientacion = 0 if dx > 0 else 2  # Derecha o Izquierda
            else:
                # Movimiento vertical predominante  
                orientacion = 3 if dy > 0 else 1  # Arriba o Abajo
            
            # Intentar girar y avanzar
            try:
                girar_hacia_orientacion(orientacion)
                ejecutar_accion("avanzar", 2)
            except Exception as e:
                resultado["razon_parada"] = f"error_movimiento: {str(e)}"
                break
                
        elif distancia < distancia_min:
            # Muy cerca, alejarse un poco
            ejecutar_accion("esperar", 3)  # Dar tiempo al NPC para moverse
            
        # Verificar cambio de pantalla
        if estado_actual["num_pantalla"] != estado_inicial["num_pantalla"]:
            resultado["razon_parada"] = "cambio_pantalla"
            resultado["exito"] = True
            break
    
    # Si llegamos al máximo de movimientos
    if movimiento >= max_movimientos - 1:
        resultado["razon_parada"] = "max_movimientos_alcanzado"
    
    # Estado final
    resultado["estado_final"] = obtener_estado_esencial()
    resultado["fin"] = datetime.now().isoformat()
    
    return resultado

# === FUNCIONES DE TESTING Y DEBUG ===

@mcp.tool()
def test_seguimiento_real(
    npc_nombre: Annotated[str, Field(description="NPC a seguir para test")] = "Abad",
    guardar_antes: Annotated[bool, Field(description="Guardar partida antes del test")] = True
) -> dict:
    """
    Test real de seguimiento en escenario actual del juego.
    No es unitario - usa el estado real del juego.
    """
    resultado_test = {
        "inicio": datetime.now().isoformat(),
        "test_tipo": "seguimiento_real",
        "npc_objetivo": npc_nombre,
        "partida_guardada": None,
        "estado_inicial": None,
        "resultado_seguimiento": None,
        "analisis_resultado": {}
    }
    
    # Guardar estado antes del test si se solicita
    if guardar_antes:
        save_result = guardar_partida(f"test_backup_{datetime.now().strftime('%H%M%S')}")
        resultado_test["partida_guardada"] = save_result
    
    # Estado inicial
    resultado_test["estado_inicial"] = obtener_estado_esencial()
    
    # Ejecutar seguimiento robusto
    resultado_seguimiento = seguir_npc_robusto(
        npc_nombre=npc_nombre,
        max_movimientos=3,  # Límite bajo para testing
        distancia_min=2,
        distancia_max=6
    )
    resultado_test["resultado_seguimiento"] = resultado_seguimiento
    
    # Análisis del resultado
    analisis = {
        "exito_seguimiento": resultado_seguimiento["exito"],
        "razon_parada": resultado_seguimiento["razon_parada"],
        "movimientos_realizados": resultado_seguimiento["movimientos_realizados"],
        "cambio_pantalla": False,
        "npc_encontrado": False
    }
    
    # Verificar si cambió de pantalla
    if resultado_seguimiento["estado_final"]["num_pantalla"] != resultado_test["estado_inicial"]["num_pantalla"]:
        analisis["cambio_pantalla"] = True
    
    # Verificar si encontró el NPC
    if resultado_seguimiento.get("npc_posicion_inicial"):
        analisis["npc_encontrado"] = True
    
    analisis["recomendacion"] = "continuar_seguimiento" if resultado_seguimiento["exito"] else "revisar_algoritmo"
    
    resultado_test["analisis_resultado"] = analisis
    resultado_test["fin"] = datetime.now().isoformat()
    
    return resultado_test

@mcp.tool()
def debug_posicion_npcs() -> dict:
    """Debug: Muestra posiciones exactas de todos los NPCs para análisis"""
    estado_completo = paso_raw_compatible([0] * 70)  # Paso en vacío para obtener todo
    
    debug_info = {
        "timestamp": datetime.now().isoformat(),
        "num_pantalla": estado_completo.get("numPantalla", "desconocido"),
        "personajes_detectados": [],
        "rejilla_resumen": {},
        "frases_activas": estado_completo.get("frases", [])
    }
    
    # Analizar todos los personajes
    for personaje in estado_completo.get("Personajes", estado_completo.get("personajes", [])):
        info_personaje = {
            "nombre": personaje["nombre"],
            "posicion": [personaje["posX"], personaje["posY"]],
            "orientacion": personaje["orientacion"],
            "altura": personaje["altura"],
            "objetos": personaje.get("objetos", 0)
        }
        debug_info["personajes_detectados"].append(info_personaje)
    
    # Análisis rápido de rejilla
    rejilla = estado_completo.get("rejilla", estado_completo.get("Rejilla", []))
    valores_unicos = set()
    if rejilla:
        for fila in rejilla:
            valores_unicos.update(fila)
        
        debug_info["rejilla_resumen"] = {
            "dimensiones": f"{len(rejilla)}x{len(rejilla[0]) if rejilla else 0}",
            "valores_unicos": sorted(list(valores_unicos)),
            "tiene_npcs": any(v > 16 for v in valores_unicos)
        }
    
    return debug_info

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
    
    # Tests básicos (siempre se ejecutan)
    ejecutar_test("obtener_estado_esencial", lambda: obtener_estado_esencial())
    ejecutar_test("obtener_mapa_rejilla", lambda: obtener_mapa_rejilla())
    ejecutar_test("analizar_objetos_guillermo", lambda: analizar_objetos_guillermo())
    
    if tipo_test in ["analisis", "completo"]:
        ejecutar_test("analizar_situacion_npc", lambda: analizar_situacion_npc())
        ejecutar_test("debug_posicion_npcs", lambda: debug_posicion_npcs())
    
    if tipo_test in ["scroll", "completo"]:
        ejecutar_test("esperar_scroll_1_ciclo", lambda: esperar_scroll_completo(max_espera=1))
    
    if tipo_test in ["seguimiento", "completo"]:
        ejecutar_test("seguimiento_corto", lambda: seguir_npc_robusto("Abad", max_movimientos=2))
    
    if tipo_test in ["guardado", "completo"]:
        # Test de guardado/carga
        ejecutar_test("listar_partidas", lambda: listar_partidas_guardadas())
    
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
def step(controles: Annotated[List[int], Field(description=controlesDescription)]) -> dict:
    """Avanza un paso en la simulación (compatibilidad con versión original)"""
    return libAbadIA.step(controles)

@mcp.tool()
def paso_raw_compatible(
    controles: Annotated[List[int], Field(description="Lista de 70 controles (compatibilidad con MCP original)")]
) -> dict:
    """Herramienta de compatibilidad con el MCP original para casos especiales"""
    return libAbadIA.step(controles)

# === HERRAMIENTAS ADICIONALES ÚTILES ===

@mcp.tool()
def limpiar_frases_dump() -> dict:
    """Ejecuta DUMP (tecla D) para limpiar frases acumuladas"""
    controles = [0] * 70
    controles[KEYBOARD_D] = 1  # Tecla D
    libAbadIA.step(controles)
    return obtener_estado_esencial()

@mcp.tool()
def orientacion_hacia_posicion(
    x_objetivo: Annotated[int, Field(description="Coordenada X objetivo")],
    y_objetivo: Annotated[int, Field(description="Coordenada Y objetivo")]
) -> dict:
    """Calcula qué orientación necesita Guillermo para moverse hacia una posición específica"""
    estado = obtener_estado_esencial()
    pos_actual = estado["guillermo_pos"]
    
    dx = x_objetivo - pos_actual[0]
    dy = y_objetivo - pos_actual[1]
    
    # Determinar orientación principal
    orientacion_recomendada = None
    if abs(dx) > abs(dy):
        # Movimiento horizontal predominante
        orientacion_recomendada = 0 if dx > 0 else 2  # Derecha o Izquierda
        direccion = "derecha" if dx > 0 else "izquierda"
    else:
        # Movimiento vertical predominante
        orientacion_recomendada = 3 if dy > 0 else 1  # Arriba o Abajo
        direccion = "arriba" if dy > 0 else "abajo"
    
    return {
        "posicion_actual": pos_actual,
        "posicion_objetivo": [x_objetivo, y_objetivo],
        "diferencia": [dx, dy],
        "distancia": round((dx**2 + dy**2)**0.5, 2),
        "orientacion_actual": estado["guillermo_orientacion"],
        "orientacion_recomendada": orientacion_recomendada,
        "direccion_recomendada": direccion,
        "necesita_giro": estado["guillermo_orientacion"] != orientacion_recomendada
    }

@mcp.tool()
def ejecutar_comando_inteligente(
    comando: Annotated[str, Field(description="Comando: 'seguir_abad', 'ir_a_X_Y', 'limpiar_pantalla', 'guardar_checkpoint'")]
) -> dict:
    """Ejecuta comandos inteligentes de alto nivel"""
    resultado = {
        "comando": comando,
        "timestamp": datetime.now().isoformat(),
        "exito": False,
        "resultado": None
    }
    
    try:
        if comando == "seguir_abad":
            resultado["resultado"] = seguir_npc_robusto("Abad", max_movimientos=8)
            resultado["exito"] = resultado["resultado"]["exito"]
            
        elif comando == "limpiar_pantalla":
            resultado["resultado"] = limpiar_frases_dump()
            resultado["exito"] = True
            
        elif comando == "guardar_checkpoint":
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            resultado["resultado"] = guardar_partida(f"checkpoint_{timestamp}")
            resultado["exito"] = resultado["resultado"]["exito"]
            
        elif comando.startswith("ir_a_"):
            # Parsear coordenadas del comando (ej: "ir_a_140_150")
            partes = comando.split("_")
            if len(partes) >= 4:
                x = int(partes[2])
                y = int(partes[3])
                
                # Calcular orientación y moverse
                orientacion_info = orientacion_hacia_posicion(x, y)
                if orientacion_info["necesita_giro"]:
                    girar_hacia_orientacion(orientacion_info["orientacion_recomendada"])
                
                # Avanzar hacia la posición (máximo 3 pasos para seguridad)
                pasos = min(3, int(orientacion_info["distancia"] / 8))
                if pasos > 0:
                    avanzar_pasos(pasos)
                
                resultado["resultado"] = {
                    "orientacion_calculada": orientacion_info,
                    "pasos_dados": pasos,
                    "estado_final": obtener_estado_esencial()
                }
                resultado["exito"] = True
            else:
                resultado["resultado"] = {"error": "Formato incorrecto. Usar: ir_a_X_Y"}
                
        else:
            resultado["resultado"] = {"error": f"Comando '{comando}' no reconocido"}
            
    except Exception as e:
        resultado["resultado"] = {"error": str(e)}
    
    return resultado

if __name__ == "__main__":
    mcp.run()
