#!/usr/bin/env python3
"""Visor con ventana y sonido: repite a velocidad de juego lo que hace el agente.

Lee el registro de texto que deja el servidor MCP (registro-mcp.log), pulsa las
mismas teclas en su propia copia de libAbadIA.so y lo enseña a 8,3 pasos por
segundo, la velocidad del juego original. No toca la partida del agente. Debajo
de la pantalla escribe el motivo que dio el agente para la jugada.

  python3 visor.py                       en vivo, desde la última partida empezada
  python3 visor.py --desde-el-principio  repite todo el registro
  python3 visor.py registro.txt          repite un registro guardado
  python3 visor.py ordenes/20261228-.../ repite la partida exacta que guardó el servidor
  python3 visor.py ordenes/.../ --escenas    lista los fallos: muertes, expulsiones y regañinas
  python3 visor.py ordenes/.../ --escena 3   vuelve a enseñar el tercero

En vivo va con algo de retraso: el agente da veinte pasos en un instante y luego
piensa. Si se acumulan más de --retraso segundos, acelera hasta ponerse al día.
Los finales no se aceleran ni se cortan: antes de cargar otra partida deja que
termine de pasar la última frase, y si Guillermo ha muerto o le han expulsado lo
dice y espera unos segundos.

Teclas: F lista los fallos (se eligen con el ratón o con flechas e Intro),
R repite el que se está viendo, D vuelve al directo, espacio pausa, + y - velocidad,
M silencio, Esc salir.
Necesita pygame y libAbadIA.so (compilada con Makefile.libtest).
"""
import argparse
import collections
import ctypes
import json
import os
import re
import shutil
import sys
import tempfile
import time

PASO = 36 / 300  # segundos: Juego::_numInterruptsPerLogicUpdate a 300 interrupciones/s
SONIDOS = "abrir aporrear campanas cerrar coger dejar espejo final fondo inicio pasos tintineo".split()
DESENLACE = 200  # pasos como mucho para que acabe de pasar la última frase
ESPERA_FIN = 3  # segundos con la última imagen tras el fin de una partida
FRANJA = 76  # píxeles bajo la pantalla para el motivo de la jugada
CONTINUOS = {"final", "fondo", "inicio"}  # suenan en bucle hasta que el juego los para
# mismos índices que en abadIA-MCP.py
TECLAS = {"arriba": [0], "izquierda": [1], "derecha": [3], "abajo": [2], "espacio": [4],
          "a": [0], "l": [1], "k": [3], "z": [2], "s": [36], "n": [31], "q": [34], "r": [35],
          "qr": [34, 35]}  # "qr" es de las grabaciones antiguas
MOMENTOS = ["NOCHE", "PRIMA", "TERCIA", "SEXTA", "NONA", "VISPERAS", "COMPLETAS"]
LINEA = re.compile(r"^\S+ \S+ \[(\d+)\] (\w+) ?(.*?) -> (.*) \(\d+ ms\)$")


class Juego:
    def __init__(self, ruta):
        self.lib = ctypes.CDLL(os.path.abspath(ruta))
        self.lib.LibAbadIA_step.restype = ctypes.c_char_p
        self.lib.LibAbadIA_step.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_char_p, ctypes.c_size_t]
        self.lib.LibAbadIA_save.restype = ctypes.c_char_p
        self.lib.LibAbadIA_save.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
        self.lib.LibAbadIA_load.restype = ctypes.c_bool
        self.lib.LibAbadIA_load.argtypes = [ctypes.c_char_p]
        self.lib.LibAbadIA_pantalla.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        try:
            self.lib.LibAbadIA_semilla.restype = None
            self.lib.LibAbadIA_semilla.argtypes = [ctypes.c_longlong]
            self.semilla = self.lib.LibAbadIA_semilla
        except AttributeError:
            self.semilla = None
        self.lib.LibAbadIA_init()
        self.nueva = self.guarda()

    def paso(self, indices):
        controles = (ctypes.c_int * 70)()
        for i in indices:
            controles[i] = 1
        r = ctypes.create_string_buffer(65536)
        return json.loads(self.lib.LibAbadIA_step(controles, r, len(r)).decode())

    def guarda(self):
        datos = ctypes.create_string_buffer(200000)
        return self.lib.LibAbadIA_save(datos, len(datos))

    def carga(self, datos):
        return self.lib.LibAbadIA_load(datos)

    def pantalla(self):
        pixeles = ctypes.create_string_buffer(640 * 200)
        paleta = ctypes.create_string_buffer(768)
        self.lib.LibAbadIA_pantalla(pixeles, paleta)
        return pixeles.raw, paleta.raw


class Registro:
    """Órdenes del registro; en vivo sigue el fichero aunque rote."""
    def __init__(self, ruta):
        self.ruta = ruta
        self.f = None
        self.resto = b""

    def nuevas(self):
        ordenes = []
        while True:
            if self.f is None:
                try:
                    self.f = open(self.ruta, "rb")
                except FileNotFoundError:
                    return ordenes
            self.resto += self.f.read()
            *lineas, self.resto = self.resto.split(b"\n")
            ordenes += filter(None, map(orden, lineas))
            try:
                if os.stat(self.ruta).st_ino == os.fstat(self.f.fileno()).st_ino:
                    return ordenes
            except FileNotFoundError:
                return ordenes
            # ha rotado: por si se escribió algo entre la lectura y el cambio
            self.resto += self.f.read()
            *lineas, self.resto = self.resto.split(b"\n")
            ordenes += filter(None, map(orden, lineas))
            self.f.close()
            self.f = None


def orden(linea):
    m = LINEA.match(linea.decode("utf-8", "replace").strip())
    if not m or m[4].startswith("ERROR"):
        return None
    pid, nombre, args, r = m.groups()
    semilla = re.search(r"\bsemilla=(\d+)", args)
    semilla = int(semilla[1]) if semilla else 0
    if nombre == "pulsar":
        tecla = re.search(r"tecla=(.+?)(?= (?:veces|semilla|porque)=|$)", args)
        pasos = re.search(r"\bpasos=(\d+)", r)
        if not tecla or not pasos:
            return None
        tecla = "".join(tecla[1].lower().split())
        # varias a la vez van unidas con +; las que el juego no atiende solo dejan pasar el tiempo
        controles = sorted({c for t in tecla.split("+") for c in TECLAS.get(t, [])})
        porque = re.search(r'\bporque=(".*")$', args)
        try:
            porque = json.loads(porque[1]) if porque else ""
        except ValueError:
            porque = ""
        return pid, "pasos", controles, int(pasos[1]), r, tecla, semilla, porque
    if nombre == "step":
        return pid, "pasos", [int(n) for n in re.findall(r"\d+", args.split("]")[0])], 1, r, "step", semilla
    if nombre in ("guardar_partida", "cargar_partida"):
        partida = re.search(r'\b(?:guardada|cargada)="([\w-]+)"', r)
        return partida and (pid, nombre, partida[1], 0, r, nombre)
    if nombre in ("seguir_npc_completo", "ejecutar_comando_alto_nivel"):
        return pid, "desconocida", None, 0, r, nombre  # no se sabe qué teclas pulsó
    return None


def difiere(antes, estado, r):
    """Compara lo que ve el visor con lo que anotó el servidor."""
    cambia = bool(antes) and antes["numPantalla"] != estado["numPantalla"]
    if antes and "motivo=" in r and "fin_partida" not in r and "partida_nueva" not in r \
            and cambia != ('motivo="cambio_pantalla"' in r):
        return "cambio de pantalla"
    ve = {"dia": str(estado["dia"]), "obsequium": str(estado["obsequium"]),
          "momento": MOMENTOS[estado["momentoDia"]]}
    for campo, valor in ve.items():
        m = re.search(r'\b%s="?(\w+)' % campo, r)
        if m and m[1] != valor:
            return "%s: visor %s, partida %s" % (campo, valor, m[1])
    return None


class Partida:
    """Aplica las órdenes, paso a paso."""
    def __init__(self, juego, carpeta, enseña=True):
        self.juego = juego
        self.enseña = enseña  # False: solo repite, sin entretenerse en los finales
        self.carpeta = carpeta
        self.guardadas = {}
        self.pid = None
        self.ultimo = None  # último estado, como en el servidor
        self.aviso = None
        self.texto = ""
        self.porque = ""  # el último motivo que dio el agente
        self.fin = ""  # aviso mientras se enseña un final
        self.cierre = False  # es una escena suelta: no hay nada después
        self.paso_extra = False  # el paso no es del agente
        self.en_vivo = False  # enseña el final en cuanto llega, sin esperar a otra carga
        self.acabada = None  # estado cuyo final ya se ha enseñado
        self.completa = False

    def desenlace(self):
        """Generador: lo que le falta por enseñar a la partida antes de dejarla.

        El servidor para en cuanto Guillermo muere, pero la frase tarda unos ochenta
        pasos en cruzar el marcador. Son pasos de más: solo valen si después se carga
        otra partida, que borra lo que hayan cambiado."""
        e = self.ultimo
        if not e:
            return
        if self.acabada is e:  # ya se enseñó entero al terminar
            self.fin, self.acabada = "", None
            return
        self.completa = bool(e.get("investigacionCompleta"))
        if self.completa:
            self.fin = "INVESTIGACIÓN COMPLETA. Guillermo ha resuelto el misterio de la abadía el día %s, con %s de obsequium." % (
                e["dia"], e["obsequium"])
        elif e["haFracasado"]:
            self.fin = "FIN DE LA PARTIDA: día %s, %s.%s" % (
                e["dia"], MOMENTOS[e["momentoDia"]].lower(),
                "" if self.cierre else " Después, el agente carga otra.")
        self.paso_extra = True
        for _ in range(DESENLACE):
            if e["estado_scroll"] != "activo":
                break
            e = self.juego.paso([])
            yield e
        if self.fin:
            for _ in range(int(ESPERA_FIN / PASO)):
                yield None
        self.paso_extra = False
        if self.en_vivo:
            self.acabada = self.ultimo  # se queda el aviso hasta que haya algo nuevo que enseñar
        elif not self.cierre:
            self.fin = ""

    def salta(self, ordenes):
        """Aplica las órdenes de golpe, sin enseñarlas."""
        self.enseña = False
        for o in ordenes:
            for _ in self.aplica(o):
                pass
        self.enseña = True

    def lee(self, nombre):
        """La partida que guardó el servidor, o None si no está."""
        try:
            with open(os.path.join(self.carpeta, nombre + ".save"), "rb") as f:
                return f.read()
        except OSError:
            return None

    def aplica(self, o):
        """Generador: un estado por paso."""
        pid, que, dato, pasos, r, nombre, *extra = o
        if self.enseña and not self.en_vivo and (que == "cargar_partida" or pid != self.pid):
            yield from self.desenlace()
        if self.en_vivo and que != "guardar_partida":  # en vivo el final ya se enseñó al llegar: con la primera orden nueva deja sitio a las acciones
            self.fin, self.acabada, self.completa = "", None, False
        if pid != self.pid:  # otro servidor: empieza una partida nueva
            if self.pid is not None:
                self.juego.carga(self.juego.nueva)
            self.pid = pid
            self.ultimo = self.aviso = None
            self.porque = ""
        if len(extra) > 1 and extra[1]:
            self.porque = extra[1]
        if extra and self.juego.semilla:
            self.juego.semilla(extra[0])
        self.texto = nombre + (" x%d" % pasos if pasos else " " + str(dato))
        if que == "guardar_partida":
            if not self.aviso:
                self.guardadas[dato] = self.juego.guarda()
            else:  # se había desviado: sigue desde la partida que acaba de guardar el agente
                datos = self.lee(dato)
                if datos and self.juego.carga(datos):
                    self.guardadas[dato] = datos
                    self.ultimo = self.aviso = None
                    yield None
        elif que == "cargar_partida":
            datos = self.guardadas.get(dato) or self.lee(dato)
            self.ultimo = None
            if datos and self.juego.carga(datos):
                self.aviso = None
            else:
                self.aviso = "falta la partida " + dato
            yield None
        elif que == "desconocida":
            self.aviso = "no se puede repetir " + nombre
        else:
            estado = antes = None
            for _ in range(pasos):
                antes, estado = estado or self.ultimo, self.juego.paso(dato)
                yield estado
            if estado and not self.aviso:
                self.aviso = difiere(antes, estado, r)
            self.ultimo = estado or self.ultimo


def ultima_partida(ordenes):
    """Posición de la última partida empezada (servidor nuevo)."""
    inicio = 0
    for i in range(1, len(ordenes)):
        if ordenes[i][0] != ordenes[i - 1][0]:
            inicio = i
    return inicio


def escenas(ordenes, segundos):
    """Los fallos del agente: (primera orden, última orden, descripción).

    Cada escena empieza `segundos` antes del fallo, sin pasar de la carga anterior."""
    lista = []
    corte = 0  # donde empieza la partida en curso
    obsequium = None
    for i, (pid, que, dato, pasos, r, nombre, *_) in enumerate(ordenes):
        if que == "cargar_partida" or i and pid != ordenes[i - 1][0] or "partida_nueva" in r:
            corte, obsequium = i, None
        m = re.search(r"\bobsequium=(\d+)", r)
        if not m:
            continue
        antes, obsequium = obsequium, int(m[1])
        fin = 'motivo="fin_partida"' in r
        if not fin and (antes is None or obsequium >= antes):
            continue
        inicio, quedan = i, segundos / PASO
        while inicio > corte and (not segundos or quedan > 0):
            inicio -= 1
            quedan -= ordenes[inicio][3]
        campo = {c: re.search(r'\b%s="?([^"]*?)"?(?= \w+=|$)' % c, r) for c in ("dia", "momento", "frase")}
        campo = {c: m[1] if m else "" for c, m in campo.items()}
        lista.append((inicio, i, "día %s, %s: %s%s" % (
            campo["dia"], campo["momento"].lower(),
            "FIN DE LA PARTIDA" if fin else "obsequium de %d a %d" % (antes, obsequium),
            ". «%s»" % campo["frase"] if campo["frase"] else "")))
    return lista


def cambia(a, *que):
    """Vuelve a empezar el visor con otra cosa: la librería solo sabe llevar una partida."""
    import pygame
    pygame.quit()
    os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), *que, "--vivo", a.vivo, "--lib", a.lib,
                              "--sonidos", a.sonidos, "--partidas", a.partidas, "--velocidad", str(a.velocidad),
                              "--retraso", str(a.retraso)])


class Menu:
    """La lista de fallos, sobre la imagen. El más reciente, arriba."""
    ALTO = 30  # de cada renglón
    ARRIBA = 60

    def __init__(self, a):
        self.a = a
        self.ruta = a.registro
        self.carpeta = None
        if not self.ruta:  # en vivo: una copia, porque el registro sigue creciendo y rota
            self.carpeta = tempfile.mkdtemp(prefix="visor-")
            self.ruta = os.path.join(self.carpeta, "registro.txt")
            with open(self.ruta, "wb") as copia:
                for parte in (a.vivo + ".1", a.vivo):
                    if os.path.exists(parte):
                        with open(parte, "rb") as f:
                            shutil.copyfileobj(f, copia)
        lista = escenas(Registro(self.ruta).nuevas(), a.segundos)
        self.lista = [(n, texto) for n, (_, _, texto) in enumerate(lista, 1)][::-1]
        self.elegida = self.primera = 0

    def mueve(self, cuanto):
        self.elegida = max(0, min(len(self.lista) - 1, self.elegida + cuanto))

    def en(self, y):
        """Elige el renglón que hay a esa altura de la ventana."""
        n = self.primera + (y - self.ARRIBA) // self.ALTO
        if y < self.ARRIBA or n >= len(self.lista):
            return False
        self.elegida = n
        return True

    def abre(self):
        """Enseña el fallo elegido, en lugar de lo que se estaba viendo."""
        if self.lista:
            carpeta, nombre = os.path.split(self.ruta)
            cambia(self.a, carpeta if nombre == "ordenes.txt" else self.ruta, "--escena", str(self.lista[self.elegida][0]), "--segundos", str(self.a.segundos))

    def cierra(self):
        if self.carpeta:
            shutil.rmtree(self.carpeta, ignore_errors=True)

    def dibuja(self, ventana, letra):
        ancho, alto = ventana.get_size()
        ventana.fill((20, 16, 12))
        ventana.blit(letra.render("Mis fallos: elige uno con el ratón o con flechas e Intro.  F: volver", True, (240, 200, 90)), (16, 18))
        caben = max(1, (alto - self.ARRIBA) // self.ALTO)
        self.primera = max(min(self.primera, self.elegida), self.elegida - caben + 1)
        for i, (n, texto) in enumerate(self.lista[self.primera:self.primera + caben]):
            y = self.ARRIBA + i * self.ALTO
            if self.primera + i == self.elegida:
                ventana.fill((90, 40, 30), (8, y, ancho - 16, self.ALTO))
            color = (255, 140, 110) if "FIN DE LA PARTIDA" in texto else (235, 225, 190)
            ventana.blit(letra.render("%d. %s" % (n, texto), True, color), (16, y + 5))
        if not self.lista:
            ventana.blit(letra.render("Todavía no hay ninguno en este registro.", True, (235, 225, 190)), (16, self.ARRIBA))


def renglones(texto, mide, ancho):
    """Parte el texto por palabras para que quepa a lo ancho."""
    lineas = [""]
    for palabra in texto.split():
        junta = (lineas[-1] + " " + palabra).strip()
        if lineas[-1] and mide(junta) > ancho:
            lineas.append(palabra)
        else:
            lineas[-1] = junta
    return lineas


def calla_a_la_libreria():
    """La librería escribe en stderr en cada paso: se separa de los errores de Python."""
    sys.stderr = os.fdopen(os.dup(2), "w", buffering=1)
    nulo = os.open(os.devnull, os.O_WRONLY)
    os.dup2(nulo, 2)
    os.close(nulo)


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("registro", nargs="?", help="registro guardado, o carpeta de órdenes; sin él, en vivo")
    p.add_argument("--vivo", default="/tmp/abadiaFB/registro-mcp.log", help="registro que se sigue en vivo")
    p.add_argument("--lib", default=os.path.join(aqui, "libAbadIA.so"))
    p.add_argument("--sonidos", default=os.path.join(aqui, "../../../VigasocoSDL/roms/abadia"), help="carpeta de los .wav")
    p.add_argument("--libro", help="carpeta con libro.py y guion.json: enseña la partida como un libro abierto")
    p.add_argument("--voces", help="carpeta con guion.json (motivo de la jugada: .wav) para narrar mientras se ve")
    p.add_argument("--partidas", default=os.path.expanduser("~/partidas-abadia"), help="carpeta de los .save")
    p.add_argument("--desde-el-principio", action="store_true")
    p.add_argument("--velocidad", type=float, default=1)
    p.add_argument("--retraso", type=float, default=20, help="segundos acumulados a partir de los que acelera en vivo")
    p.add_argument("--comprueba", action="store_true", help="sin ventana: repite el registro y dice si coincide")
    p.add_argument("--escenas", action="store_true", help="sin ventana: lista los fallos del registro, numerados")
    p.add_argument("--escena", type=int, metavar="N", help="enseña solo el fallo N de esa lista")
    p.add_argument("--segundos", type=float, default=60, help="cuánto enseña antes del fallo; 0, desde la última carga")
    a = p.parse_args()
    if (a.escenas or a.escena is not None) and not a.registro:
        p.error("para las escenas hay que indicar un registro o una carpeta de órdenes")

    partidas = a.partidas
    if a.registro and os.path.isdir(a.registro):
        partidas = a.registro
        a.registro = os.path.join(a.registro, "ordenes.txt")
    calla_a_la_libreria()
    registro = Registro(a.registro or a.vivo)
    vivo = not a.registro
    cola = collections.deque(registro.nuevas())
    if vivo and os.path.exists(a.vivo + ".1"):  # la partida pudo empezar antes de que rotara el registro
        cola.extendleft(reversed(Registro(a.vivo + ".1").nuevas()))
    if not cola and not vivo:
        sys.exit("No hay órdenes en " + a.registro)
    escena = None
    if a.escenas or a.escena is not None:
        cola = list(cola)
        lista = escenas(cola, a.segundos)
        if a.escenas:
            for n, (_, _, texto) in enumerate(lista, 1):
                print("%3d. %s" % (n, texto))
            sys.exit(0 if lista else "No hay fallos en " + a.registro)
        if not 1 <= a.escena <= len(lista):
            sys.exit("No existe la escena %d: hay %d" % (a.escena, len(lista)))
        escena = lista[a.escena - 1]
    partida = Partida(Juego(a.lib), partidas, enseña=not a.comprueba)

    if escena:  # lo anterior se repite de golpe, para llegar a la escena exacta
        inicio = escena[0] + (cola[escena[0]][1] == "cargar_partida")
        carga = max((i for i in range(inicio) if cola[i][1] == "cargar_partida"), default=0)
        partida.salta(cola[:inicio])
        previas = cola[carga:inicio]  # para repetirla: una partida guardada a medias no sigue igual
        cola = collections.deque(cola[inicio:escena[1] + 1])
        if partida.aviso:
            print("Ojo, la repetición no coincide con la partida:", partida.aviso, file=sys.stderr)
        partida.cierre = True
        toda = list(cola)

    if a.comprueba:
        total = pasos = 0
        malas = []
        for o in cola:
            pasos += sum(1 for e in partida.aplica(o) if e)
            total += 1
            if partida.aviso and (not malas or malas[-1][1] != partida.aviso):
                malas.append((total, partida.aviso))
        for n, aviso in malas:
            print("orden %d: %s" % (n, aviso))
        print("%d órdenes, %d pasos (%d s de juego): %s" % (
            total, pasos, pasos * PASO, "NO coincide" if malas else "coincide"))
        sys.exit(1 if malas else 0)

    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame
    pygame.display.init()
    ventana = pygame.display.set_mode((1280, 800 + FRANJA), pygame.RESIZABLE)
    pygame.font.init()
    libro = None
    if a.libro:
        sys.path.insert(0, a.libro)
        from libro import Libro
        ventana = pygame.display.set_mode((1920, 1080), pygame.RESIZABLE)
        libro = Libro(os.path.join(a.libro, "guion.json"))
    letra = pygame.font.Font(None, 28)
    sonidos, voces, voz, dicho = {}, {}, None, None
    try:
        pygame.mixer.init(22050, -16, 2, 2048)  # con 512 (23 ms) puede haber cortes en WSLg
        for i, nombre in enumerate(SONIDOS):
            ruta = os.path.join(a.sonidos, nombre + ".wav")
            if os.path.exists(ruta):
                sonidos[i] = pygame.mixer.Sound(ruta)
        if a.voces:
            with open(os.path.join(a.voces, "guion.json"), encoding="utf-8") as f:
                voces = {m: pygame.mixer.Sound(os.path.join(a.voces, v)) for m, v in json.load(f).items()}
            pygame.mixer.set_reserved(1)  # la voz tiene su propio canal
            voz = pygame.mixer.Channel(0)
            if libro:
                libro.duras = {m: v.get_length() for m, v in voces.items()}
    except pygame.error as e:
        print("Sin sonido:", e, file=sys.stderr)

    def dibuja():
        if menu:
            menu.dibuja(ventana, letra)
            pygame.display.flip()
            return
        pixeles, paleta = partida.juego.pantalla()
        imagen = pygame.image.frombuffer(pixeles, (640, 200), "P")
        imagen.set_palette([tuple(paleta[i:i + 3]) for i in range(0, 768, 3)])
        if libro:
            libro.dibuja(ventana, imagen, partida.fin or partida.porque if empezado else "Pulsa la barra espaciadora para empezar")
            pygame.display.flip()
            return
        ancho, alto = ventana.get_size()
        alto = max(1, alto - FRANJA)
        escala = min(ancho / 1280, alto / 800)
        w, h = int(1280 * escala), int(800 * escala)
        ventana.fill((0, 0, 0))
        ventana.blit(pygame.transform.scale(imagen, (w, h)), ((ancho - w) // 2, (alto - h) // 2))
        for n, linea in enumerate(renglones(partida.fin or partida.porque, lambda t: letra.size(t)[0], ancho - 24)[:3]):
            ventana.blit(letra.render(linea, True, (235, 225, 190)), (12, alto + 6 + n * 22))
        ayuda = letra.render("F: ver fallos" + ("   R: repetir" if escena else "") + ("" if vivo else "   D: directo"), True, (240, 200, 90), (0, 0, 0))
        ventana.blit(ayuda, (ancho - ayuda.get_width() - 12, alto + FRANJA - 24))
        pygame.display.flip()

    menu = None
    sonando = set()

    def suena(estado):
        if voz:  # los pasos bajan mientras habla el narrador
            for s in sonidos.values():
                s.set_volume(0.45 if voz.get_busy() else 1)
        for i, s in sonidos.items():
            activo = bool(estado["sonidos"][i])
            if SONIDOS[i] not in CONTINUOS:
                if activo and not mudo:
                    s.play()
            elif activo and not mudo and i not in sonando:
                s.play(-1)
                sonando.add(i)
            elif i in sonando and (mudo or not activo):
                s.stop()
                sonando.discard(i)

    partida.en_vivo = vivo
    mudo = False
    pausa = bool(libro and (not vivo or a.desde_el_principio))  # el libro espera a que se pulse espacio
    empezado = not pausa
    velocidad = a.velocidad
    if vivo and not a.desde_el_principio:  # lo ya jugado, de golpe
        for _ in range(ultima_partida(cola)):
            cola.popleft()
        partida.salta(cola)
        cola.clear()
    pendientes = sum(o[3] for o in cola)
    actual = None
    por_cerrar = bool(escena)  # falta enseñar cómo acaba la escena
    es_final = False  # la jugada en curso acaba la partida
    toca = mira = time.monotonic()
    titulo = None
    pinta = 0
    callado = False
    luego = None  # voz que espera a que se vea el mapa
    redibuja = True
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE and not menu:
                return
            if e.type == pygame.KEYDOWN and (e.key == pygame.K_f or e.key == pygame.K_ESCAPE):
                if menu:
                    menu.cierra()
                menu = None if menu else Menu(a)
                redibuja = True
            elif menu:
                abre = False
                if e.type == pygame.KEYDOWN:
                    menu.mueve({pygame.K_UP: -1, pygame.K_DOWN: 1, pygame.K_PAGEUP: -15, pygame.K_PAGEDOWN: 15}.get(e.key, 0))
                    abre = e.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                elif e.type == pygame.MOUSEWHEEL:
                    menu.mueve(-e.y)
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    abre = menu.en(e.pos[1])
                if abre:
                    menu.abre()
                redibuja = True
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    pausa, empezado, redibuja = not pausa, True, True
                elif e.unicode == "+":
                    velocidad = min(16, velocidad * 2)
                elif e.unicode == "-":
                    velocidad = max(0.25, velocidad / 2)
                elif e.key == pygame.K_r and libro and not vivo:
                    os.execv(sys.executable, [sys.executable] + sys.argv)
                elif e.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                    redibuja = True
                elif e.key == pygame.K_m:
                    mudo = not mudo
                elif e.key == pygame.K_d and not vivo:
                    if os.path.basename(os.path.dirname(a.registro)).startswith("visor-"):  # la copia del menú
                        shutil.rmtree(os.path.dirname(a.registro), ignore_errors=True)
                    cambia(a)
                elif e.key == pygame.K_r and escena:
                    partida.juego.carga(partida.juego.nueva)
                    partida.ultimo = partida.aviso = None
                    partida.porque = partida.fin = ""
                    partida.salta(previas)
                    partida.paso_extra, por_cerrar = False, True
                    cola, actual = collections.deque(toda), None
                    pendientes = sum(o[3] for o in cola)
            if e.type in (pygame.VIDEORESIZE, pygame.VIDEOEXPOSE):
                redibuja = True
        ahora = time.monotonic()
        if vivo and ahora >= mira:
            nuevas = registro.nuevas()
            cola.extend(nuevas)
            pendientes += sum(o[3] for o in nuevas)
            mira = ahora + 0.1
        if por_cerrar and not actual and not cola:
            actual = partida.desenlace()
            por_cerrar = False
        ritmo = velocidad
        if vivo and pendientes * PASO > a.retraso and not es_final and not partida.paso_extra:
            ritmo *= min(8, pendientes * PASO / a.retraso + 1)
        if luego and ahora >= luego[0]:
            voz.play(voces[luego[1]])
            luego = None
        if libro and callado != libro.ocupado():  # mientras se mira el mapa solo se oye al narrador
            callado = libro.ocupado()
            for x in sonidos.values():
                x.set_volume(0 if callado else 1)
        if not pausa and ahora >= toca and (actual or cola) and not (libro and libro.ocupado()):
            while actual or cola:
                if actual is None:
                    es_final = 'motivo="fin_partida"' in cola[0][4]
                    o = cola.popleft()
                    actual = partida.aplica(o)
                    motivo = o[7] if len(o) > 7 else ""
                    if motivo in voces and motivo != dicho and not mudo:
                        if libro and "mapa" in dict(libro.notas(motivo)):
                            luego = (ahora + 1.4, motivo)  # cuando la hoja haya caído
                        else:
                            voz.play(voces[motivo])
                    dicho = motivo or dicho
                try:
                    estado = next(actual)
                except StopIteration:
                    actual = None
                    if vivo and es_final and partida.ultimo and partida.acabada is not partida.ultimo:
                        actual = partida.desenlace()
                    continue
                if estado:
                    if not partida.paso_extra:
                        pendientes -= 1
                    suena(estado)
                    if libro:
                        libro.mira(estado, MOMENTOS)
                redibuja = True
                break
            # sin prisas atrasadas: tras una espera no se dan pasos de golpe
            toca = max(toca + PASO / ritmo, ahora)
        if libro and libro.animado() and ahora >= pinta:  # los comentarios se escriben poco a poco
            redibuja = True
        if redibuja:
            pinta = ahora + 0.04
            dibuja()
            redibuja = False
        if pausa:
            que = "en pausa"
        elif actual or cola or por_cerrar:
            que = "%s   x%.3g   faltan %d s" % (partida.texto, ritmo, pendientes * PASO)
        else:
            que = "el agente está pensando" if vivo else "R para verlo otra vez, D para el directo" if escena else "fin de la partida"
        nuevo = "AbadIA - " + que + ("   [NO COINCIDE: %s]" % partida.aviso if partida.aviso else "")
        if nuevo != titulo:
            pygame.display.set_caption(nuevo)
            if vivo:  # para que el agente sepa por dónde va la imagen antes de contar nada
                try:
                    with open("/dev/shm/visor-estado", "w") as f:
                        f.write(nuevo)
                except OSError:
                    pass
            titulo = nuevo
        time.sleep(0.005)


if __name__ == "__main__":
    main()
