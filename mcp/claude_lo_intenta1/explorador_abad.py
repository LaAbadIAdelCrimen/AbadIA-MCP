#!/usr/bin/env python3
"""
Explorador Masivo del Comportamiento del Abad
Objetivo: Descubrir patrones para seguir correctamente al Abad
"""

import asyncio
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import mcp

# Constantes de controles
P1_UP, P1_LEFT, P1_DOWN, P1_RIGHT = 0, 1, 2, 3
P1_BUTTON1 = 4
KEYBOARD_D = 21  # Para DUMP y limpiar frases

@dataclass
class EstadoCompacto:
    """Estado mínimo relevante para análisis"""
    ciclo: int
    pantalla: int
    obsequium: int
    # Posiciones
    guillermo_pos: Tuple[int, int]
    guillermo_ori: int
    abad_pos: Tuple[int, int]
    abad_ori: int
    distancia: float
    # Eventos
    frases_nuevas: List[int]
    sonidos_nuevos: List[int]
    cambio_pantalla: bool
    # Acción ejecutada
    accion: str
    
@dataclass
class ResultadoPartida:
    """Resultado de una estrategia completa"""
    estrategia_id: str
    exito: bool
    obsequium_final: int
    obsequium_perdido: int
    pantallas_visitadas: List[int]
    ciclos_totales: int
    eventos_clave: List[Dict]
    patron_distancias: List[float]
    resumen: str

class ExploradorAbad:
    def __init__(self):
        self.client = None
        self.estado_anterior = None
        self.eventos_partida = []
        
    async def conectar(self):
        """Conecta con el servidor MCP"""
        # Aquí iría la conexión real al servidor MCP
        # Por ahora es un placeholder
        pass
        
    async def step(self, controles: List[int]) -> Dict:
        """Ejecuta un paso en la simulación"""
        # Llamada al servidor MCP
        # return await self.client.call_tool("step", {"controles": controles})
        pass
        
    def calcular_distancia(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calcula distancia Manhattan entre dos posiciones"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
        
    def extraer_estado_compacto(self, estado: Dict, ciclo: int, accion: str) -> EstadoCompacto:
        """Extrae solo la información relevante del estado"""
        guillermo = next(p for p in estado['personajes'] if p['nombre'] == 'Guillermo')
        abad = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
        
        if not abad:
            # Si no hay Abad, usar valores dummy
            abad_pos = (0, 0)
            abad_ori = 0
            distancia = 999
        else:
            abad_pos = (abad['posX'], abad['posY'])
            abad_ori = abad['orientacion']
            distancia = self.calcular_distancia(
                (guillermo['posX'], guillermo['posY']),
                abad_pos
            )
            
        # Detectar cambios respecto al estado anterior
        frases_nuevas = []
        sonidos_nuevos = []
        cambio_pantalla = False
        
        if self.estado_anterior:
            frases_anteriores = set(self.estado_anterior.get('frases', []))
            frases_actuales = set(estado.get('frases', []))
            frases_nuevas = list(frases_actuales - frases_anteriores)
            
            sonidos_anteriores = self.estado_anterior.get('sonidos', [])
            sonidos_actuales = estado.get('sonidos', [])
            sonidos_nuevos = [i for i, s in enumerate(sonidos_actuales) 
                            if s and not (i < len(sonidos_anteriores) and sonidos_anteriores[i])]
            
            cambio_pantalla = self.estado_anterior['numPantalla'] != estado['numPantalla']
            
        return EstadoCompacto(
            ciclo=ciclo,
            pantalla=estado['numPantalla'],
            obsequium=estado['obsequium'],
            guillermo_pos=(guillermo['posX'], guillermo['posY']),
            guillermo_ori=guillermo['orientacion'],
            abad_pos=abad_pos,
            abad_ori=abad_ori,
            distancia=distancia,
            frases_nuevas=frases_nuevas,
            sonidos_nuevos=sonidos_nuevos,
            cambio_pantalla=cambio_pantalla,
            accion=accion
        )
        
    async def ejecutar_estrategia_distancia_fija(self, distancia_objetivo: int, max_ciclos: int = 300) -> ResultadoPartida:
        """Estrategia: Mantener distancia fija del Abad"""
        estrategia_id = f"distancia_fija_{distancia_objetivo}"
        eventos = []
        obsequium_inicial = 31
        pantallas_visitadas = [23]
        patron_distancias = []
        
        for ciclo in range(max_ciclos):
            # Obtener estado actual
            estado = await self.step([0] * 70)  # No pulsar nada
            ec = self.extraer_estado_compacto(estado, ciclo, "observar")
            
            if not any(p['nombre'] == 'Abad' for p in estado['personajes']):
                # No hay Abad en pantalla
                eventos.append({
                    'ciclo': ciclo,
                    'evento': 'abad_no_visible',
                    'pantalla': ec.pantalla
                })
                continue
                
            patron_distancias.append(ec.distancia)
            
            # Registrar eventos importantes
            if ec.frases_nuevas:
                eventos.append({
                    'ciclo': ciclo,
                    'evento': 'frases',
                    'frases': ec.frases_nuevas,
                    'obsequium': ec.obsequium
                })
                
            if ec.cambio_pantalla:
                pantallas_visitadas.append(ec.pantalla)
                eventos.append({
                    'ciclo': ciclo,
                    'evento': 'cambio_pantalla',
                    'de': self.estado_anterior['numPantalla'],
                    'a': ec.pantalla
                })
                
            # Decidir acción basada en distancia
            accion = "esperar"
            controles = [0] * 70
            
            if ec.distancia > distancia_objetivo + 2:
                # Muy lejos, acercarse
                dx = ec.abad_pos[0] - ec.guillermo_pos[0]
                dy = ec.abad_pos[1] - ec.guillermo_pos[1]
                
                if abs(dx) > abs(dy):
                    # Mover en X
                    orientacion_deseada = 0 if dx > 0 else 2
                else:
                    # Mover en Y
                    orientacion_deseada = 3 if dy > 0 else 1
                    
                if ec.guillermo_ori != orientacion_deseada:
                    # Girar
                    diff = (orientacion_deseada - ec.guillermo_ori) % 4
                    if diff == 1 or diff == -3:
                        controles[P1_RIGHT] = 1
                        accion = "girar_derecha"
                    else:
                        controles[P1_LEFT] = 1
                        accion = "girar_izquierda"
                else:
                    # Avanzar
                    controles[P1_UP] = 1
                    accion = "avanzar"
                    
            elif ec.distancia < distancia_objetivo - 2:
                # Muy cerca, alejarse un poco
                accion = "alejarse"
                # Implementar lógica de alejarse
                
            # Ejecutar acción
            self.estado_anterior = estado
            if any(c != 0 for c in controles):
                estado = await self.step(controles)
                ec = self.extraer_estado_compacto(estado, ciclo, accion)
                
            # Verificar condiciones de término
            if ec.obsequium < 15:
                # Obsequium muy bajo, terminar
                break
                
            if len(pantallas_visitadas) > 5:
                # Ya visitamos muchas pantallas
                break
                
        # Calcular métricas finales
        obsequium_perdido = obsequium_inicial - ec.obsequium
        exito = len(pantallas_visitadas) > 3 and obsequium_perdido < 10
        
        return ResultadoPartida(
            estrategia_id=estrategia_id,
            exito=exito,
            obsequium_final=ec.obsequium,
            obsequium_perdido=obsequium_perdido,
            pantallas_visitadas=pantallas_visitadas,
            ciclos_totales=ciclo,
            eventos_clave=eventos,
            patron_distancias=patron_distancias[-50:],  # Últimos 50 valores
            resumen=f"Distancia objetivo: {distancia_objetivo}, Pantallas: {len(pantallas_visitadas)}, Obsequium perdido: {obsequium_perdido}"
        )
        
    async def ejecutar_estrategia_reactiva(self, max_ciclos: int = 300) -> ResultadoPartida:
        """Estrategia: Reaccionar a frases del Abad"""
        estrategia_id = "reactiva_frases"
        eventos = []
        estado_seguimiento = "esperando"  # esperando, siguiendo, acercandose
        ciclos_sin_abad = 0
        
        for ciclo in range(max_ciclos):
            estado = await self.step([0] * 70)
            ec = self.extraer_estado_compacto(estado, ciclo, "observar")
            
            # Cambiar estado según frases
            if 8 in ec.frases_nuevas:  # "OS ORDENO QUE VENGAIS"
                estado_seguimiento = "acercandose"
                eventos.append({
                    'ciclo': ciclo,
                    'evento': 'abad_llama',
                    'distancia': ec.distancia
                })
                
            # Lógica según estado
            if estado_seguimiento == "acercandose":
                # Ir hacia el Abad rápidamente
                # ... implementar lógica de acercamiento
                if ec.distancia < 4:
                    estado_seguimiento = "siguiendo"
                    
            elif estado_seguimiento == "siguiendo":
                # Mantener distancia moderada
                # ... implementar lógica de seguimiento
                pass
                
            # Más lógica aquí...
            
        # Retornar resultado
        return ResultadoPartida(
            estrategia_id=estrategia_id,
            # ... completar campos
        )
        
    async def ejecutar_experimento_timing(self, max_ciclos: int = 100) -> Dict:
        """Experimento: Analizar timing de frases y esperas"""
        timing_data = {
            'scroll_duraciones': {},
            'esperas_abad': [],
            'patrones_movimiento': []
        }
        
        frase_inicio = None
        abad_quieto_desde = None
        
        for ciclo in range(max_ciclos):
            estado = await self.step([0] * 70)
            ec = self.extraer_estado_compacto(estado, ciclo, "observar")
            
            # Detectar inicio de frase
            if ec.frases_nuevas and frase_inicio is None:
                frase_inicio = (ciclo, ec.frases_nuevas[0])
                
            # Detectar fin de scroll (frase desaparece)
            if frase_inicio and frase_inicio[1] not in estado.get('frases', []):
                duracion = ciclo - frase_inicio[0]
                timing_data['scroll_duraciones'][frase_inicio[1]] = duracion
                frase_inicio = None
                
            # Detectar Abad quieto
            if self.estado_anterior:
                abad_anterior = next((p for p in self.estado_anterior['personajes'] if p['nombre'] == 'Abad'), None)
                abad_actual = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
                
                if abad_anterior and abad_actual:
                    if (abad_anterior['posX'], abad_anterior['posY']) == (abad_actual['posX'], abad_actual['posY']):
                        if abad_quieto_desde is None:
                            abad_quieto_desde = ciclo
                    else:
                        if abad_quieto_desde is not None:
                            duracion_quieto = ciclo - abad_quieto_desde
                            if duracion_quieto > 3:  # Solo si estuvo quieto más de 3 ciclos
                                timing_data['esperas_abad'].append({
                                    'inicio': abad_quieto_desde,
                                    'duracion': duracion_quieto,
                                    'pantalla': ec.pantalla,
                                    'frases_activas': estado.get('frases', [])
                                })
                            abad_quieto_desde = None
                            
            self.estado_anterior = estado
            
        return timing_data
        
    async def ejecutar_todas_estrategias(self) -> Dict:
        """Ejecuta múltiples estrategias y compara resultados"""
        resultados = {
            'timestamp': datetime.now().isoformat(),
            'estrategias': [],
            'timing': None,
            'mejor_estrategia': None
        }
        
        # 1. Probar diferentes distancias fijas
        for distancia in [2, 4, 6, 8, 10]:
            print(f"Probando distancia fija: {distancia}")
            resultado = await self.ejecutar_estrategia_distancia_fija(distancia)
            resultados['estrategias'].append(asdict(resultado))
            
        # 2. Probar estrategia reactiva
        print("Probando estrategia reactiva")
        resultado = await self.ejecutar_estrategia_reactiva()
        resultados['estrategias'].append(asdict(resultado))
        
        # 3. Análisis de timing
        print("Analizando timing")
        resultados['timing'] = await self.ejecutar_experimento_timing()
        
        # 4. Determinar mejor estrategia
        mejor = max(resultados['estrategias'], 
                   key=lambda x: (x['exito'], -x['obsequium_perdido'], len(x['pantallas_visitadas'])))
        resultados['mejor_estrategia'] = mejor['estrategia_id']
        
        # 5. Generar resumen condensado
        resultados['resumen_ejecutivo'] = self.generar_resumen_ejecutivo(resultados)
        
        return resultados
        
    def generar_resumen_ejecutivo(self, resultados: Dict) -> Dict:
        """Genera un resumen conciso de los hallazgos"""
        resumen = {
            'distancia_optima': None,
            'timing_frases': {},
            'patrones_clave': [],
            'reglas_descubiertas': []
        }
        
        # Analizar distancias
        estrategias_distancia = [e for e in resultados['estrategias'] if e['estrategia_id'].startswith('distancia_fija')]
        if estrategias_distancia:
            mejor_distancia = min(estrategias_distancia, key=lambda x: x['obsequium_perdido'])
            resumen['distancia_optima'] = int(mejor_distancia['estrategia_id'].split('_')[-1])
            
        # Analizar timing
        if resultados['timing']:
            resumen['timing_frases'] = resultados['timing']['scroll_duraciones']
            
            # Detectar patrones en esperas del Abad
            esperas = resultados['timing']['esperas_abad']
            if esperas:
                esperas_con_frases = [e for e in esperas if e['frases_activas']]
                if esperas_con_frases:
                    resumen['patrones_clave'].append(
                        f"El Abad espera {sum(e['duracion'] for e in esperas_con_frases)/len(esperas_con_frases):.1f} ciclos durante scroll de frases"
                    )
                    
        # Extraer reglas
        for estrategia in resultados['estrategias']:
            if estrategia['exito']:
                if estrategia['obsequium_perdido'] < 5:
                    resumen['reglas_descubiertas'].append(
                        f"Estrategia '{estrategia['estrategia_id']}' mantiene obsequium con {estrategia['obsequium_perdido']} puntos perdidos"
                    )
                    
        return resumen

async def main():
    """Función principal"""
    print("=== EXPLORADOR DEL COMPORTAMIENTO DEL ABAD ===")
    print("Iniciando análisis masivo...")
    
    explorador = ExploradorAbad()
    await explorador.conectar()
    
    # Ejecutar todas las estrategias
    resultados = await explorador.ejecutar_todas_estrategias()
    
    # Guardar resultados
    with open('resultados_abad.json', 'w') as f:
        json.dump(resultados, f, indent=2)
        
    # Mostrar resumen
    print("\n=== RESUMEN EJECUTIVO ===")
    resumen = resultados['resumen_ejecutivo']
    print(f"Distancia óptima: {resumen['distancia_optima']} píxeles")
    print(f"Timing de frases: {resumen['timing_frases']}")
    print(f"Patrones clave: {resumen['patrones_clave']}")
    print(f"Reglas descubiertas: {resumen['reglas_descubiertas']}")
    print(f"\nMejor estrategia: {resultados['mejor_estrategia']}")
    
    print("\nResultados completos guardados en 'resultados_abad.json'")

if __name__ == "__main__":
    asyncio.run(main())
