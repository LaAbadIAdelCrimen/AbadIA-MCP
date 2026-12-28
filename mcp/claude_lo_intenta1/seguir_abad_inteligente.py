"""
Herramienta MCP optimizada para seguir al Abad
Basada en los patrones descubiertos por el explorador masivo
"""

from typing import Dict, Tuple, List, Optional
import math

class SeguidorAbadInteligente:
    """
    Implementa la lógica óptima para seguir al Abad
    basándose en los patrones descubiertos
    """
    
    def __init__(self):
        # Parámetros óptimos (a actualizar con resultados reales)
        self.DISTANCIA_OPTIMA = 4  # píxeles
        self.DISTANCIA_MAXIMA = 8
        self.DISTANCIA_MINIMA = 2
        
        # Timing de frases (ciclos aproximados)
        self.TIMING_FRASES = {
            1: 10,   # "BIENVENIDO..."
            2: 20,   # "TEMO QUE UNO..."
            8: 5,    # "OS ORDENO..."
        }
        
        # Estado interno
        self.estado_seguimiento = "iniciando"  # iniciando, siguiendo, esperando_scroll, recuperando
        self.ciclos_esperando = 0
        self.ultima_frase_vista = None
        self.ciclos_desde_frase = 0
        
    def calcular_distancia(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calcula distancia Manhattan"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
        
    def determinar_orientacion_hacia(self, desde: Tuple[int, int], hacia: Tuple[int, int]) -> int:
        """Determina la orientación necesaria para ir de 'desde' a 'hacia'"""
        dx = hacia[0] - desde[0]
        dy = hacia[1] - desde[1]
        
        if abs(dx) > abs(dy):
            # Movimiento principal en X
            return 0 if dx > 0 else 2
        else:
            # Movimiento principal en Y
            return 3 if dy > 0 else 1
            
    def analizar_situacion(self, estado: Dict) -> Dict:
        """Analiza el estado actual y determina la situación"""
        # Buscar personajes
        guillermo = next((p for p in estado['personajes'] if p['nombre'] == 'Guillermo'), None)
        abad = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
        
        if not guillermo:
            return {'error': 'No se encuentra Guillermo'}
            
        if not abad:
            return {
                'situacion': 'abad_no_visible',
                'accion_recomendada': 'buscar_abad',
                'guillermo': guillermo
            }
            
        # Calcular métricas
        pos_guillermo = (guillermo['posX'], guillermo['posY'])
        pos_abad = (abad['posX'], abad['posY'])
        distancia = self.calcular_distancia(pos_guillermo, pos_abad)
        orientacion_optima = self.determinar_orientacion_hacia(pos_guillermo, pos_abad)
        
        # Detectar frases activas
        frases_activas = estado.get('frases', [])
        nueva_frase = False
        
        if frases_activas and frases_activas != self.ultima_frase_vista:
            nueva_frase = True
            self.ultima_frase_vista = frases_activas
            self.ciclos_desde_frase = 0
        else:
            self.ciclos_desde_frase += 1
            
        return {
            'situacion': 'normal',
            'guillermo': guillermo,
            'abad': abad,
            'distancia': distancia,
            'orientacion_optima': orientacion_optima,
            'frases_activas': frases_activas,
            'nueva_frase': nueva_frase,
            'obsequium': estado['obsequium']
        }
        
    def decidir_accion(self, analisis: Dict) -> Tuple[str, List[int]]:
        """
        Decide la mejor acción basándose en el análisis
        Retorna (descripcion_accion, array_controles)
        """
        controles = [0] * 70
        
        # Caso 1: Abad no visible
        if analisis.get('situacion') == 'abad_no_visible':
            # Explorar cautelosamente
            if self.ciclos_esperando < 5:
                self.ciclos_esperando += 1
                return ("esperar_abad", controles)
            else:
                # Avanzar un poco
                controles[0] = 1  # P1_UP
                self.ciclos_esperando = 0
                return ("buscar_abad_avanzando", controles)
                
        # Caso 2: Error o situación anómala
        if 'error' in analisis:
            return ("error", controles)
            
        # Extraer información del análisis
        distancia = analisis['distancia']
        guillermo = analisis['guillermo']
        orientacion_actual = guillermo['orientacion']
        orientacion_optima = analisis['orientacion_optima']
        frases_activas = analisis['frases_activas']
        nueva_frase = analisis['nueva_frase']
        
        # Caso 3: Nueva frase detectada - esperar scroll
        if nueva_frase and frases_activas:
            frase_id = frases_activas[0]  # Asumimos que la primera es la importante
            self.estado_seguimiento = "esperando_scroll"
            self.ciclos_esperando = self.TIMING_FRASES.get(frase_id, 15)
            
        # Caso 4: Esperando que termine el scroll
        if self.estado_seguimiento == "esperando_scroll":
            if self.ciclos_esperando > 0:
                self.ciclos_esperando -= 1
                return ("esperando_scroll", controles)
            else:
                self.estado_seguimiento = "siguiendo"
                
        # Caso 5: Frase 8 activa - acercarse urgentemente
        if 8 in frases_activas:  # "OS ORDENO QUE VENGAIS"
            self.estado_seguimiento = "recuperando"
            # Acercarse sin importar la distancia óptima
            if orientacion_actual != orientacion_optima:
                # Girar hacia el Abad
                diff = (orientacion_optima - orientacion_actual) % 4
                if diff == 1 or diff == -3:
                    controles[3] = 1  # P1_RIGHT
                    return ("girar_derecha_urgente", controles)
                else:
                    controles[1] = 1  # P1_LEFT
                    return ("girar_izquierda_urgente", controles)
            else:
                # Avanzar hacia el Abad
                controles[0] = 1  # P1_UP
                return ("avanzar_urgente", controles)
                
        # Caso 6: Seguimiento normal
        if self.estado_seguimiento == "siguiendo" or self.estado_seguimiento == "recuperando":
            # Verificar si recuperamos la distancia óptima
            if self.estado_seguimiento == "recuperando" and distancia <= self.DISTANCIA_OPTIMA:
                self.estado_seguimiento = "siguiendo"
                
            # Lógica de distancia
            if distancia > self.DISTANCIA_MAXIMA:
                # Muy lejos, acercarse
                if orientacion_actual != orientacion_optima:
                    # Girar
                    diff = (orientacion_optima - orientacion_actual) % 4
                    if diff == 1 or diff == -3:
                        controles[3] = 1  # P1_RIGHT
                        return ("girar_derecha", controles)
                    else:
                        controles[1] = 1  # P1_LEFT
                        return ("girar_izquierda", controles)
                else:
                    # Avanzar
                    controles[0] = 1  # P1_UP
                    return ("avanzar", controles)
                    
            elif distancia < self.DISTANCIA_MINIMA:
                # Muy cerca, no hacer nada o alejarse
                return ("mantener_distancia", controles)
                
            else:
                # Distancia óptima, solo observar
                return ("observar", controles)
                
        # Caso por defecto
        return ("esperar", controles)
        
    def seguir_abad_paso(self, estado: Dict) -> Dict:
        """
        Función principal que determina el siguiente paso para seguir al Abad
        Retorna un diccionario con la acción recomendada y información de debug
        """
        # Analizar situación actual
        analisis = self.analizar_situacion(estado)
        
        # Decidir acción
        accion, controles = self.decidir_accion(analisis)
        
        # Preparar respuesta
        return {
            'controles': controles,
            'accion': accion,
            'estado_interno': self.estado_seguimiento,
            'analisis': {
                'distancia': analisis.get('distancia', -1),
                'obsequium': analisis.get('obsequium', -1),
                'frases_activas': analisis.get('frases_activas', []),
                'abad_visible': analisis.get('situacion') != 'abad_no_visible'
            },
            'debug': {
                'ciclos_esperando': self.ciclos_esperando,
                'ciclos_desde_frase': self.ciclos_desde_frase
            }
        }

# Función para integrar con MCP
def seguir_abad_completo(max_ciclos: int = 100, npc_nombre: str = "Abad") -> Dict:
    """
    Función minimalista para seguir a un NPC.
    Sin arquitecturas complejas, sin análisis sofisticados.
    Solo funcionalidad básica que DEBE funcionar.
    """
    # Esta sería la implementación real que se conecta con el servidor MCP
    # Por ahora es un placeholder que muestra la estructura
    
    seguidor = SeguidorAbadInteligente()
    historial = []
    
    for ciclo in range(max_ciclos):
        # Obtener estado actual (llamada MCP real)
        # estado = step([0] * 70)
        
        # Decidir siguiente acción
        # decision = seguidor.seguir_abad_paso(estado)
        
        # Ejecutar acción si es necesaria
        # if any(c != 0 for c in decision['controles']):
        #     estado = step(decision['controles'])
        
        # Registrar para análisis
        # historial.append({
        #     'ciclo': ciclo,
        #     'accion': decision['accion'],
        #     'analisis': decision['analisis']
        # })
        
        # Condiciones de término
        # if estado['numPantalla'] > 25:  # Llegamos lejos
        #     break
        # if decision['analisis']['obsequium'] < 20:  # Perdimos mucho obsequium
        #     break
        
        pass
    
    return {
        'exito': True,
        'ciclos_totales': max_ciclos,
        'historial_resumido': historial
    }
