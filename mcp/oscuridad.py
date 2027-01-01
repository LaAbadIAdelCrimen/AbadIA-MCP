"""Recorta el estado del juego en las salas a oscuras a lo que alumbra la lámpara.

La librería devuelve toda la sala aunque en la pantalla no se vea nada. Aquí se repiten las cuentas
con las que el juego coloca la luz (SpriteLuz.cpp) y cada casilla en la pantalla (MotorGrafico.cpp).
"""
NO_SE_VE = -1  # en la Rejilla; las alturas del juego van de 0 a 255

# Salas a oscuras de la segunda planta (MotorGrafico::plantas): pantalla -> posición de su esquina
SALAS = {0x66: (0x20, 0x20), 0x65: (0x40, 0x20), 0x64: (0x50, 0x20),
         0x6a: (0x20, 0x30), 0x69: (0x30, 0x30), 0x68: (0x40, 0x30),
         0x6c: (0x20, 0x40), 0x6b: (0x40, 0x40),
         0x6f: (0x20, 0x50), 0x6e: (0x30, 0x50), 0x6d: (0x40, 0x50),
         0x71: (0x40, 0x60), 0x70: (0x50, 0x60)}
SEGUNDA_PLANTA = 2
ALTURA_BASE = 0x16
ALTURA_MINIMA = 0x18  # por debajo, ya es otra planta
LAMPARA = 0x01
# SpriteLuz::rellenoLuz: cada bit es un cuadro de 4x4 puntos. El juego solo dibuja 15 filas
LUZ = [0x00e0, 0x03f8, 0x07fc, 0x07fc, 0x0ffe, 0x0ffe, 0x1fff, 0x1fff,
       0x1fff, 0x1fff, 0x0ffe, 0x0ffe, 0x07fc, 0x07fc, 0x03f8]


def en_pantalla(sala, x, y, altura=0):
    """Dónde cae en la pantalla una posición del juego: columna (de 4 puntos) y línea.
    La zona de juego empieza en la línea 40 de estas cuentas."""
    x, y = x - sala[0] + 12, y - sala[1] + 12
    a, b = sala[0] >> 4 & 1, sala[1] >> 4 & 1
    x, y = [(x, y), (40 - y, x), (40 - x, 40 - y), (y, 40 - x)][a << 1 | a ^ b]
    return 2 * (x - y) + 40, 4 * (x + y - altura - 5)


def en_la_sala(sala, p):
    """Si un personaje está en la parte de la sala que se dibuja (MotorGrafico::actualizaCoordCamara).
    A oscuras no basta con que la librería lo dé: si Adso se marcha, lo sigue dando por visible."""
    if p["altura"] < ALTURA_MINIMA or not (0 <= p["posX"] - sala[0] + 12 < 40 and 0 <= p["posY"] - sala[1] + 12 < 40):
        return False
    columna, linea = en_pantalla(sala, p["posX"], p["posY"], p["altura"] - ALTURA_BASE)
    return 0 <= columna < 80 and 36 <= linea < 236


def circulo(sala, adso):
    """Función que dice si un punto de la pantalla cae dentro de la luz que rodea a Adso."""
    columna, linea = en_pantalla(sala, adso["posX"], adso["posY"], adso["altura"] - ALTURA_BASE)
    columna, linea = columna - 2, linea - 32  # esquina del dibujo de Adso
    izquierda = columna - 8 + (columna < 8) * (8 - (columna & ~3))
    arriba = max(0, (linea & ~7) - 24) + (12 if linea & 7 >= 4 else 8)

    def alumbra(punto):
        c, f = punto[0] - izquierda, (punto[1] - arriba) // 4
        return 40 <= punto[1] < 200 and 0 <= c < 16 and 0 <= f < len(LUZ) and bool(LUZ[f] & 0x8000 >> c)
    return alumbra


def recorta(estado, apagada):
    """`apagada` mira la pantalla y dice si está casi toda negra: la sala del espejo puede quedarse sin luz."""
    if estado["planta"] != SEGUNDA_PLANTA:
        return estado
    sala = SALAS.get(estado["numPantalla"])
    if not sala and not apagada():
        return estado
    adso = next((p for p in estado["Personajes"] if p["nombre"] == "Adso"), None)
    if sala and adso and adso["objetos"] & LAMPARA and en_la_sala(sala, adso):
        alumbra = circulo(sala, adso)
    else:
        sala, alumbra = sala or (0, 0), lambda punto: False

    def se_ve(x, y, desde, hasta):
        return any(alumbra(en_pantalla(sala, x, y, h)) for h in range(desde, hasta + 1))

    def ve_a(p, alto):
        suelo = p["altura"] - ALTURA_BASE
        return en_la_sala(sala, p) and se_ve(p["posX"], p["posY"], suelo, suelo + alto)

    return {
        **estado,
        # Guillermo va siempre: sin su posición no se sabe a qué sitio corresponde la rejilla
        "Personajes": [p for p in estado["Personajes"] if p["nombre"] == "Guillermo" or ve_a(p, 8)],
        "Objetos": [o for o in estado["Objetos"] if ve_a(o, 2)],
        "Rejilla": [[v if se_ve(sala[0] - 4 + i, sala[1] - 4 + j, 0, v & 15) else NO_SE_VE
                     for i, v in enumerate(fila)] for j, fila in enumerate(estado["Rejilla"])],
    }
