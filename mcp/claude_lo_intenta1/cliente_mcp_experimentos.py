#!/usr/bin/env python3
"""
Cliente MCP para ejecutar experimentos masivos con La Abadía del Crimen
Objetivo: Descubrir los patrones exactos para seguir al Abad
"""

import asyncio
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import mcp.client
from mcp.client.stdio import StdioTransport
import subprocess
import sys

# Constantes de controles
P1_UP, P1_LEFT, P1_DOWN, P1_RIGHT = 0, 1, 2, 3
KEYBOARD_D = 21  # Para DUMP

class ClienteMCPAbadia:
    def __init__(self):
        self.client = None
        self.transport = None
        
    async def conectar(self):
        """Conecta con el servidor MCP de La Abadía"""
        # Iniciar el servidor MCP
        server_params = [
            sys.executable,
            "mcp/abadIA-MCP.py"
        ]
        
        self.transport = StdioTransport(
            subprocess.Popen(
                server_params,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
        )
        
        # Conectar cliente
        self.client = mcp.client.Client("cliente_abadia", "1.0")
        await self.client.connect(self.transport)
        
        print("Conectado al servidor MCP")
        
    async def step(self, controles: List[int]) -> Dict:
        """Ejecuta un paso en la simulación"""
        result = await self.client.call_tool("step", {"controles": controles})
        return result
        
    async def multistep(self, lista_controles: List[List[int]]) -> List[Dict]:
        """Ejecuta múltiples pasos"""
        result = await self.client.call_tool("multistep", {"listaControlesxPaso": lista_controles})
        return result
        
    def calcular_distancia(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calcula distancia Manhattan"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
        
    async def experimento_basico_seguimiento(self) -> Dict:
        """
        Experimento básico: simplemente observar qué hace el Abad
        sin intervención durante los primeros ciclos
        """
        print("\n=== EXPERIMENTO 1: Observación Pasiva ===")
        resultados = {
            'tipo': 'observacion_pasiva',
            'movimientos_abad': [],
            'frases_aparecidas': {},
            'cambios_pantalla': []
        }
        
        # Hacer DUMP inicial para limpiar
        await self.step([0] * 21 + [1] + [0] * 48)
        
        posicion_abad_anterior = None
        pantalla_anterior = 23
        
        for ciclo in range(100):
            # Solo observar, no mover
            estado = await self.step([0] * 70)
            
            # Buscar Abad
            abad = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
            if abad:
                pos_actual = (abad['posX'], abad['posY'])
                if posicion_abad_anterior and pos_actual != posicion_abad_anterior:
                    resultados['movimientos_abad'].append({
                        'ciclo': ciclo,
                        'de': posicion_abad_anterior,
                        'a': pos_actual,
                        'pantalla': estado['numPantalla']
                    })
                posicion_abad_anterior = pos_actual
                
            # Registrar frases
            for frase_id in estado.get('frases', []):
                if frase_id not in resultados['frases_aparecidas']:
                    resultados['frases_aparecidas'][frase_id] = {
                        'ciclo_aparicion': ciclo,
                        'pantalla': estado['numPantalla']
                    }
                    
            # Cambios de pantalla
            if estado['numPantalla'] != pantalla_anterior:
                resultados['cambios_pantalla'].append({
                    'ciclo': ciclo,
                    'de': pantalla_anterior,
                    'a': estado['numPantalla']
                })
                pantalla_anterior = estado['numPantalla']
                
            # Si perdemos mucho obsequium, parar
            if estado['obsequium'] < 25:
                print(f"Obsequium bajo ({estado['obsequium']}), terminando observación")
                break
                
        return resultados
        
    async def experimento_distancias(self, distancias: List[int] = [2, 4, 6, 8, 10]) -> Dict:
        """
        Experimento: Probar diferentes distancias fijas del Abad
        """
        print("\n=== EXPERIMENTO 2: Distancias Fijas ===")
        resultados_por_distancia = {}
        
        for distancia_objetivo in distancias:
            print(f"\nProbando distancia: {distancia_objetivo} píxeles")
            
            # Reiniciar juego (F10)
            await self.step([0] * 66 + [1] + [0] * 3)
            await asyncio.sleep(0.1)
            
            resultado = await self._probar_distancia_fija(distancia_objetivo)
            resultados_por_distancia[distancia_objetivo] = resultado
            
        return {
            'tipo': 'distancias_fijas',
            'resultados': resultados_por_distancia,
            'mejor_distancia': self._encontrar_mejor_distancia(resultados_por_distancia)
        }
        
    async def _probar_distancia_fija(self, distancia_objetivo: int, max_ciclos: int = 200) -> Dict:
        """Prueba una distancia específica"""
        # Hacer DUMP inicial
        await self.step([0] * 21 + [1] + [0] * 48)
        
        obsequium_inicial = 31
        pantallas_visitadas = [23]
        obsequium_minimo = 31
        perdidas_obsequium = []
        distancias_reales = []
        
        for ciclo in range(max_ciclos):
            estado = await self.step([0] * 70)
            
            # Buscar personajes
            guillermo = next((p for p in estado['personajes'] if p['nombre'] == 'Guillermo'), None)
            abad = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
            
            if not guillermo or not abad:
                continue
                
            # Calcular distancia actual
            pos_g = (guillermo['posX'], guillermo['posY'])
            pos_a = (abad['posX'], abad['posY'])
            distancia_actual = self.calcular_distancia(pos_g, pos_a)
            distancias_reales.append(distancia_actual)
            
            # Registrar pérdida de obsequium
            if estado['obsequium'] < obsequium_minimo:
                perdidas_obsequium.append({
                    'ciclo': ciclo,
                    'perdido': obsequium_minimo - estado['obsequium'],
                    'distancia': distancia_actual,
                    'frases': estado.get('frases', [])
                })
                obsequium_minimo = estado['obsequium']
                
            # Registrar nuevas pantallas
            if estado['numPantalla'] not in pantallas_visitadas:
                pantallas_visitadas.append(estado['numPantalla'])
                
            # Decidir acción basada en distancia
            controles = [0] * 70
            
            if distancia_actual > distancia_objetivo + 2:
                # Acercarse
                dx = pos_a[0] - pos_g[0]
                dy = pos_a[1] - pos_g[1]
                
                # Determinar orientación necesaria
                if abs(dx) > abs(dy):
                    orientacion_deseada = 0 if dx > 0 else 2
                else:
                    orientacion_deseada = 3 if dy > 0 else 1
                    
                # Girar si es necesario
                if guillermo['orientacion'] != orientacion_deseada:
                    diff = (orientacion_deseada - guillermo['orientacion']) % 4
                    if diff == 1 or diff == -3:
                        controles[P1_RIGHT] = 1
                    else:
                        controles[P1_LEFT] = 1
                else:
                    # Avanzar
                    controles[P1_UP] = 1
                    
                # Ejecutar movimiento
                estado = await self.step(controles)
                
            # Condiciones de término
            if estado['obsequium'] < 20:
                break
            if len(pantallas_visitadas) >= 5:
                break
                
        return {
            'distancia_objetivo': distancia_objetivo,
            'obsequium_final': estado['obsequium'],
            'obsequium_perdido': obsequium_inicial - estado['obsequium'],
            'pantallas_visitadas': pantallas_visitadas,
            'ciclos_totales': ciclo,
            'perdidas_obsequium': perdidas_obsequium,
            'distancia_promedio': sum(distancias_reales) / len(distancias_reales) if distancias_reales else 0,
            'distancia_desviacion': self._calcular_desviacion(distancias_reales)
        }
        
    def _calcular_desviacion(self, valores: List[float]) -> float:
        """Calcula la desviación estándar"""
        if not valores:
            return 0
        promedio = sum(valores) / len(valores)
        varianza = sum((x - promedio) ** 2 for x in valores) / len(valores)
        return varianza ** 0.5
        
    def _encontrar_mejor_distancia(self, resultados: Dict) -> int:
        """Encuentra la distancia óptima basándose en los resultados"""
        mejor_distancia = None
        mejor_puntaje = -999
        
        for distancia, resultado in resultados.items():
            # Puntaje: más pantallas visitadas, menos obsequium perdido
            puntaje = (
                len(resultado['pantallas_visitadas']) * 10 -
                resultado['obsequium_perdido'] * 2 -
                resultado['distancia_desviacion']
            )
            
            if puntaje > mejor_puntaje:
                mejor_puntaje = puntaje
                mejor_distancia = distancia
                
        return mejor_distancia
        
    async def experimento_timing_frases(self) -> Dict:
        """
        Experimento: Medir el timing exacto de las frases
        """
        print("\n=== EXPERIMENTO 3: Timing de Frases ===")
        
        # Hacer DUMP inicial
        await self.step([0] * 21 + [1] + [0] * 48)
        
        timing_frases = {}
        frase_activa = None
        inicio_frase = None
        
        for ciclo in range(150):
            estado = await self.step([0] * 70)
            frases = estado.get('frases', [])
            
            # Detectar nueva frase
            if frases and not frase_activa:
                frase_activa = frases[0]
                inicio_frase = ciclo
                print(f"Ciclo {ciclo}: Inicia frase {frase_activa}")
                
            # Detectar fin de frase
            elif frase_activa and frase_activa not in frases:
                duracion = ciclo - inicio_frase
                timing_frases[frase_activa] = duracion
                print(f"Ciclo {ciclo}: Termina frase {frase_activa} (duración: {duracion} ciclos)")
                frase_activa = None
                
        return {
            'tipo': 'timing_frases',
            'duraciones': timing_frases
        }
        
    async def experimento_reaccion_rapida(self) -> Dict:
        """
        Experimento: Reaccionar inmediatamente a "OS ORDENO QUE VENGAIS"
        """
        print("\n=== EXPERIMENTO 4: Reacción Rápida ===")
        
        # Hacer DUMP inicial
        await self.step([0] * 21 + [1] + [0] * 48)
        
        eventos = []
        obsequium_inicial = 31
        reacciones = []
        
        for ciclo in range(200):
            estado = await self.step([0] * 70)
            
            # Si aparece frase 8, reaccionar inmediatamente
            if 8 in estado.get('frases', []):
                print(f"Ciclo {ciclo}: ¡Abad llama! Obsequium: {estado['obsequium']}")
                
                # Buscar personajes
                guillermo = next((p for p in estado['personajes'] if p['nombre'] == 'Guillermo'), None)
                abad = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
                
                if guillermo and abad:
                    distancia_inicial = self.calcular_distancia(
                        (guillermo['posX'], guillermo['posY']),
                        (abad['posX'], abad['posY'])
                    )
                    
                    # Acercarse agresivamente durante 10 ciclos
                    ciclos_acercamiento = 0
                    while ciclos_acercamiento < 10:
                        # Recalcular posiciones
                        guillermo = next((p for p in estado['personajes'] if p['nombre'] == 'Guillermo'), None)
                        abad = next((p for p in estado['personajes'] if p['nombre'] == 'Abad'), None)
                        
                        if not guillermo or not abad:
                            break
                            
                        pos_g = (guillermo['posX'], guillermo['posY'])
                        pos_a = (abad['posX'], abad['posY'])
                        
                        # Orientarse hacia el Abad
                        dx = pos_a[0] - pos_g[0]
                        dy = pos_a[1] - pos_g[1]
                        
                        if abs(dx) > abs(dy):
                            orientacion_deseada = 0 if dx > 0 else 2
                        else:
                            orientacion_deseada = 3 if dy > 0 else 1
                            
                        controles = [0] * 70
                        
                        if guillermo['orientacion'] != orientacion_deseada:
                            diff = (orientacion_deseada - guillermo['orientacion']) % 4
                            if diff == 1 or diff == -3:
                                controles[P1_RIGHT] = 1
                            else:
                                controles[P1_LEFT] = 1
                        else:
                            controles[P1_UP] = 1
                            
                        estado = await self.step(controles)
                        ciclos_acercamiento += 1
                        
                    distancia_final = self.calcular_distancia(
                        (guillermo['posX'], guillermo['posY']),
                        (abad['posX'], abad['posY'])
                    )
                    
                    reacciones.append({
                        'ciclo_llamada': ciclo,
                        'distancia_inicial': distancia_inicial,
                        'distancia_final': distancia_final,
                        'obsequium_antes': estado['obsequium'],
                        'ciclos_acercamiento': ciclos_acercamiento
                    })
                    
            # Continuar comportamiento normal
            # ... (agregar lógica de seguimiento normal aquí)
            
        return {
            'tipo': 'reaccion_rapida',
            'reacciones': reacciones,
            'obsequium_final': estado['obsequium'],
            'obsequium_perdido': obsequium_inicial - estado['obsequium']
        }
        
    async def ejecutar_todos_experimentos(self) -> Dict:
        """Ejecuta todos los experimentos y genera informe completo"""
        print("=== INICIANDO BATERÍA COMPLETA DE EXPERIMENTOS ===")
        print(f"Hora inicio: {datetime.now()}")
        
        resultados = {
            'timestamp': datetime.now().isoformat(),
            'experimentos': {}
        }
        
        try:
            # Conectar al servidor
            await self.conectar()
            
            # Experimento 1: Observación pasiva
            resultados['experimentos']['observacion'] = await self.experimento_basico_seguimiento()
            
            # Experimento 2: Distancias fijas
            resultados['experimentos']['distancias'] = await self.experimento_distancias()
            
            # Experimento 3: Timing de frases
            resultados['experimentos']['timing'] = await self.experimento_timing_frases()
            
            # Experimento 4: Reacción rápida
            resultados['experimentos']['reaccion'] = await self.experimento_reaccion_rapida()
            
            # Generar conclusiones
            resultados['conclusiones'] = self._generar_conclusiones(resultados['experimentos'])
            
        finally:
            # Cerrar conexión
            if self.client:
                await self.client.close()
                
        return resultados
        
    def _generar_conclusiones(self, experimentos: Dict) -> Dict:
        """Genera conclusiones basadas en todos los experimentos"""
        conclusiones = {
            'distancia_optima': None,
            'timing_frases': {},
            'estrategia_recomendada': [],
            'patrones_obsequium': []
        }
        
        # Analizar distancias
        if 'distancias' in experimentos:
            conclusiones['distancia_optima'] = experimentos['distancias']['mejor_distancia']
            
        # Analizar timing
        if 'timing' in experimentos:
            conclusiones['timing_frases'] = experimentos['timing']['duraciones']
            
        # Analizar pérdidas de obsequium
        if 'distancias' in experimentos:
            for dist, resultado in experimentos['distancias']['resultados'].items():
                if resultado['perdidas_obsequium']:
                    conclusiones['patrones_obsequium'].append({
                        'distancia': dist,
                        'perdidas': resultado['perdidas_obsequium']
                    })
                    
        # Generar estrategia recomendada
        if conclusiones['distancia_optima']:
            conclusiones['estrategia_recomendada'].append(
                f"Mantener distancia de {conclusiones['distancia_optima']} píxeles del Abad"
            )
            
        if conclusiones['timing_frases']:
            conclusiones['estrategia_recomendada'].append(
                f"Esperar {conclusiones['timing_frases'].get(1, 10)} ciclos cuando aparezca frase 1"
            )
            conclusiones['estrategia_recomendada'].append(
                f"Esperar {conclusiones['timing_frases'].get(2, 20)} ciclos cuando aparezca frase 2"
            )
            
        if 'reaccion' in experimentos:
            if experimentos['reaccion']['obsequium_perdido'] < 5:
                conclusiones['estrategia_recomendada'].append(
                    "Reaccionar inmediatamente a 'OS ORDENO QUE VENGAIS' funciona bien"
                )
                
        return conclusiones

async def main():
    """Función principal"""
    cliente = ClienteMCPAbadia()
    
    # Ejecutar todos los experimentos
    resultados = await cliente.ejecutar_todos_experimentos()
    
    # Guardar resultados
    with open('resultados_experimentos_abad.json', 'w', encoding='utf-8') as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)
        
    # Mostrar resumen
    print("\n=== RESUMEN DE CONCLUSIONES ===")
    conclusiones = resultados['conclusiones']
    print(f"Distancia óptima: {conclusiones['distancia_optima']} píxeles")
    print(f"Timing de frases: {conclusiones['timing_frases']}")
    print("\nEstrategia recomendada:")
    for estrategia in conclusiones['estrategia_recomendada']:
        print(f"  - {estrategia}")
        
    print(f"\nResultados completos guardados en 'resultados_experimentos_abad.json'")
    print(f"Hora fin: {datetime.now()}")

if __name__ == "__main__":
    asyncio.run(main())

