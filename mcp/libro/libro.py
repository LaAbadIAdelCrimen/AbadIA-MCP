"""Aspecto de libro abierto para el visor.

En unas páginas, la partida y lo que voy aprendiendo; en otras, el mapa de lo que conozco. Se pasa de unas a
otras girando la hoja, y mientras se mira el mapa la partida espera."""
import json, math, os, random, time
import pygame

ANCHO, ALTO = 1920, 1080
PAPEL, TINTA, ROJO = (236, 222, 190), (58, 38, 24), (150, 34, 26)
SUELOS = ((224, 204, 164), (206, 182, 138), (214, 192, 150))
MURO = (150, 112, 74)
DIAS = "primero segundo tercero cuarto quinto sexto séptimo".split()
MAPA = pygame.Rect(100, 150, 1720, 640)
GIRO = 1.3  # segundos que tarda la hoja en girar
NOTAS = 378  # donde empiezan las notas, bajo el plan
UTIL = 1030 - NOTAS  # alto que queda para ellas
LECTURA = 4  # segundos para mirar el mapa con el texto ya escrito
LETRAS_S = 45  # letras por segundo al escribirse un comentario


def fuente(nombre, tam):
    ruta = "/mnt/c/Windows/Fonts/" + nombre
    return pygame.font.Font(ruta if os.path.exists(ruta) else None, tam)


def renglones(texto, letra, ancho):
    lineas = [""]
    for palabra in texto.split():
        junta = (lineas[-1] + " " + palabra).strip()
        if lineas[-1] and letra.size(junta)[0] > ancho:
            lineas.append(palabra)
        else:
            lineas[-1] = junta
    return lineas


def iso(x, y):
    return x - y, (x + y) / 2


class Libro:
    def __init__(self, guion):
        self.ruta, self.guion, self.leido = guion, {}, None
        self.relee()
        self.titulo = fuente("GARABD.TTF", 46)
        self.accion = [fuente("GARAIT.TTF", t) for t in (36, 32, 28, 24)]
        self.cabeza = fuente("GARABD.TTF", 30)
        self.normal = fuente("GARA.TTF", 34)
        self.nota = fuente("GARAIT.TTF", 26)
        self.diario = fuente("GARA.TTF", 38)
        self.fondo = self.paginas()
        self.sombra = self.lomo()
        self.hoja, self.otra, self.final = (pygame.Surface((ANCHO, ALTO)) for _ in range(3))
        self.alturas, self.rutas = {}, {}
        self.planta, self.gente, self.dia, self.momento = 0, {}, 0, ""
        self.plan = ["plan", "", 0]  # lo que busco ahora: siempre a la vista, encima de las notas
        self.visto, self.visto_desde = "", 0
        self.motivo, self.entradas = None, []  # [cabecera, texto, cuándo empezó a escribirse]
        self.pagina, self.reloj, self.explica, self.motivo_girado = "juego", 0, [], None
        self.duras, self.espera, self.llena = {}, 0, []  # duras: segundos de voz de cada motivo

    def relee(self):
        """En directo las notas se van añadiendo mientras se juega."""
        try:
            cuando = os.stat(self.ruta).st_mtime_ns
            if cuando != self.leido:
                with open(self.ruta, encoding="utf-8") as f:
                    self.guion, self.leido = json.load(f), cuando
        except (OSError, ValueError):
            pass

    def paginas(self):
        azar = random.Random(4)
        s = pygame.Surface((ANCHO, ALTO))
        s.fill((24, 17, 12))
        pygame.draw.rect(s, (70, 36, 20), (14, 14, 1892, 1052), border_radius=16)
        for k in range(5, 0, -1):
            pygame.draw.rect(s, (200 - k * 8, 186 - k * 8, 154 - k * 8), (36 - k * 3, 30 + k * 2, 1848 + k * 6, 1020), border_radius=8)
        pygame.draw.rect(s, PAPEL, (36, 30, 1848, 1020))
        m = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        for _ in range(9000):
            m.fill((110, 76, 34, azar.randint(5, 22)), (azar.randint(36, 1880), azar.randint(30, 1048), azar.randint(1, 3), 1))
        s.blit(m, (0, 0))
        return s

    @staticmethod
    def lomo():
        m = pygame.Surface((180, 1020), pygame.SRCALPHA)
        for d in range(90):
            c = (60, 34, 14, int(95 * (1 - d / 90) ** 2))
            m.fill(c, (90 - d, 0, 1, 1020))
            m.fill(c, (89 + d, 0, 1, 1020))
        return m

    @staticmethod
    def filete(s, x, y, w):
        pygame.draw.line(s, ROJO, (x, y), (x + w, y), 2)
        c = x + w // 2
        pygame.draw.polygon(s, ROJO, [(c - 9, y), (c, y - 7), (c + 9, y), (c, y + 7)])

    @staticmethod
    def escribe(s, texto, letra, color, x, y, ancho, centro=False, letras=None):
        """letras: cuántas se ven ya; los renglones se parten como si estuviera entero."""
        for linea in renglones(texto, letra, ancho):
            ve = linea if letras is None else linea[:max(0, letras)]
            if ve:
                im = letra.render(ve, True, color)
                s.blit(im, (x + (ancho - letra.size(linea)[0]) // 2 if centro else x, y))
            if letras is not None:
                letras -= len(linea) + 1
            y += int(letra.get_height() * 1.1)

    def mira(self, e, momentos):
        """Apunta en el mapa lo que se ve en este paso."""
        self.gente = {p["nombre"]: p for p in e["Personajes"]}
        g = self.gente.get("Guillermo")
        self.dia, self.momento, self.planta = e["dia"], momentos[e["momentoDia"]], e["planta"]
        if not g:
            return
        a = self.alturas.setdefault(self.planta, {})
        x0, y0 = (g["posX"] & ~15) - 4, (g["posY"] & ~15) - 4
        for j, fila in enumerate(e["Rejilla"] or []):
            for i, v in enumerate(fila):
                a[(x0 + i, y0 + j)] = v & 15
        r = self.rutas.setdefault(self.planta, [])
        if not r or r[-1] != (g["posX"], g["posY"]):
            r.append((g["posX"], g["posY"]))

    @staticmethod
    def parte(motivo):
        """«acción | plan: texto | Cabecera: texto»: lo que va detrás de la barra es para el cuaderno."""
        accion, *notas = motivo.split(" | ")
        return accion, [(c.strip(), t.strip()) for c, _, t in (n.partition(": ") for n in notas) if t]

    def notas(self, motivo):
        accion, notas = self.parte(motivo)
        return list(self.guion.get(accion, {}).items()) + notas

    def motiva(self, motivo):
        if motivo == self.motivo:
            return
        self.motivo = motivo
        self.relee()
        for clave, texto in self.notas(motivo):
            if clave == "plan":
                self.plan = [clave, texto, time.monotonic()]
                continue
            if clave == "mapa":
                if isinstance(texto, str):
                    texto = texto.split(" // ")
                self.explica, self.espera = texto, self.duras.get(motivo, 0) + 1
                self.pagina, self.reloj = "va", time.monotonic()
                continue
            nueva = [clave, texto, time.monotonic()]
            if sum(map(self.alto, self.entradas + [nueva])) > UTIL and self.entradas:
                nueva[2] += GIRO  # no cabe: se pasa la hoja y se escribe en una limpia
                self.llena, self.entradas = self.entradas, [nueva]
                self.pagina, self.reloj = "hoja", time.monotonic()
            else:
                self.entradas.append(nueva)

    def alto(self, entrada):
        return 74 + int(self.diario.get_height() * 1.1) * len(renglones(entrada[1], self.diario, 815))

    def letra_accion(self, texto):
        """La letra más grande con la que la acción cabe en dos renglones."""
        for letra in self.accion:
            if len(renglones(texto, letra, 812)) <= 2:
                break
        return letra

    def revisa(self, motivos):
        """Lista lo que no cabría, para arreglarlo antes de grabar."""
        mal = [m for m in (self.parte(m)[0] for m in motivos) if len(renglones(m, self.accion[-1], 812)) > 2]
        for notas in [n.items() for n in self.guion.values()] + [self.parte(m)[1] for m in motivos]:
            for clave, texto in notas:
                if clave == "plan":
                    mal += [texto] if len(renglones(texto, self.diario, 815)) > 3 else []
                    continue
                if clave == "mapa":
                    texto = texto.split(" // ") if isinstance(texto, str) else texto
                    mal += [t for t in texto if len(renglones(t, self.diario, 815)) > 4]
                elif self.alto((clave, texto)) > UTIL or self.cabeza.size(clave)[0] > 810:
                    mal.append(texto)
        return mal

    def ocupado(self):
        """Mientras se mira el mapa la partida espera."""
        return self.pagina != "juego"

    def animado(self):
        ahora = time.monotonic()
        return self.ocupado() or any(ahora - d < len(t) / LETRAS_S + 0.2 for _, t, d in [self.plan] + self.entradas[-2:])

    def mapa(self, s, parte):
        """parte: de 0 a 1, cuánto se ha dibujado ya del camino."""
        a = self.alturas.get(self.planta)
        if not a:
            return
        q = [iso(*c) for c in a]
        x1, x2 = min(v[0] for v in q), max(v[0] for v in q)
        y1, y2 = min(v[1] for v in q), max(v[1] for v in q)
        meta = ((x1 + x2) / 2, (y1 + y2) / 2, min(18, MAPA.w / (x2 - x1 + 6), MAPA.h / (y2 - y1 + 6)))
        cx, cy, u = meta

        def pt(x, y, h=0):
            i, j = iso(x, y)
            return MAPA.centerx + (i - cx) * u, MAPA.centery + (j - cy) * u - h * u * 0.45
        s.set_clip(MAPA.inflate(60, 40))
        for (x, y) in sorted(a, key=lambda c: c[0] + c[1]):
            h = a[(x, y)]
            alto = min(h, 5)
            color = MURO if h >= 3 else SUELOS[h]
            n, e = pt(x - .5, y - .5, alto), pt(x + .5, y - .5, alto)
            d, o = pt(x + .5, y + .5, alto), pt(x - .5, y + .5, alto)
            if alto and min(a.get((x, y + 1), 0), 5) < alto:
                pygame.draw.polygon(s, [int(c * .72) for c in color], [o, d, pt(x + .5, y + .5), pt(x - .5, y + .5)])
            if alto and min(a.get((x + 1, y), 0), 5) < alto:
                pygame.draw.polygon(s, [int(c * .6) for c in color], [d, e, pt(x + .5, y - .5), pt(x + .5, y + .5)])
            pygame.draw.polygon(s, color, [n, e, d, o])

        def suelo(c):
            return a.get(c, 0) if a.get(c, 0) < 3 else 0
        r = self.rutas[self.planta]
        for c in r[:max(1, int(len(r) * parte)):2]:
            pygame.draw.circle(s, ROJO, pt(*c, suelo(c)), max(3, u * .24))
        z = pt(*r[0], suelo(r[0]))
        im = self.nota.render("llegada", True, ROJO)
        s.blit(im, (z[0] - im.get_width() // 2, z[1] + u * 7.5))
        if parte < 1:
            s.set_clip(None)
            return
        for quien, color, dx, dy in (("Abad", (30, 30, 40), 14, -28), ("Guillermo", ROJO, -14, 8)):
            p = self.gente.get(quien)
            if p:
                c = (p["posX"], p["posY"])
                z = pt(*c, suelo(c))
                pygame.draw.circle(s, PAPEL, z, 11)
                pygame.draw.circle(s, color, z, 8)
                im = self.nota.render("yo" if quien == "Guillermo" else quien, True, color)
                fondo = self.nota.render("yo" if quien == "Guillermo" else quien, True, PAPEL)
                x, y = z[0] + dx - (im.get_width() if dx < 0 else 0), z[1] + dy
                for i, j in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    s.blit(fondo, (x + i, y + j))
                s.blit(im, (x, y))
        s.set_clip(None)

    def spread_juego(self, s, imagen, motivo):
        s.blit(self.fondo, (0, 0))
        self.filete(s, 236, 112, 520)
        self.filete(s, 1170, 112, 520)
        if self.dia:
            self.escribe(s, "Día %s · %s" % (DIAS[(self.dia - 1) % 7], self.momento.capitalize()), self.titulo, ROJO, 76, 46, 840, True)
        self.escribe(s, "Cuaderno de Guillermo", self.titulo, ROJO, 1010, 46, 840, True)
        pygame.draw.rect(s, TINTA, (70, 150, 852, 645))
        s.blit(pygame.transform.scale(imagen.subsurface((64, 0, 512, 193)), (840, 633)), (76, 156))
        self.escribe(s, motivo, self.letra_accion(motivo), TINTA, 90, 830, 812, True)
        ahora = time.monotonic()
        self.escribe(s, "Lo que busco ahora", self.cabeza, ROJO, 1020, 146, 810)
        self.escribe(s, self.plan[1], self.diario, TINTA, 1020, 186, 815, letras=int((ahora - self.plan[2]) * LETRAS_S))
        self.filete(s, 1170, 352, 520)
        y = NOTAS
        for cabeza, texto, desde in self.entradas:
            if ahora < desde:
                break
            self.escribe(s, cabeza, self.cabeza, ROJO, 1020, y, 810)
            self.escribe(s, texto, self.diario, TINTA, 1020, y + 40, 815, letras=int((ahora - desde) * LETRAS_S))
            y += self.alto((cabeza, texto))
        s.blit(self.sombra, (870, 30))

    def spread_mapa(self, s, t):
        s.blit(self.fondo, (0, 0))
        self.filete(s, 236, 112, 520)
        self.filete(s, 1170, 112, 520)
        self.escribe(s, "Cómo me oriento", self.titulo, ROJO, 76, 46, 840, True)
        self.escribe(s, "El camino de hoy", self.titulo, ROJO, 1010, 46, 840, True)
        self.mapa(s, max(0, min(1, t / 3)))
        letras = int(max(0, t) * LETRAS_S)
        for x, texto in zip((90, 1020), self.explica):
            self.escribe(s, texto, self.diario, TINTA, x, 830, 815, letras=letras)
            letras = max(0, letras - len(texto))
        s.blit(self.sombra, (870, 30))

    def gira(self, s, de, a, f, avanza):
        """Hoja a medio girar: f de 0 a 1. Al avanzar, la hoja derecha se levanta y cae a la izquierda."""
        if not avanza:
            de, a, f = a, de, 1 - f
        giro = math.pi * f
        s.blit(de, (0, 0), (0, 0, 960, ALTO))
        s.blit(a, (960, 0), (960, 0, 960, ALTO))
        ancho = 924 * abs(math.cos(giro))
        alza = math.sin(giro)
        derecha = f < 0.5
        velo = pygame.Surface((924, 1020), pygame.SRCALPHA)  # sombra de la hoja sobre lo que tapa y destapa
        velo.fill((30, 18, 8, int(110 * alza)))
        s.blit(velo, (960 if derecha else 36, 30))
        tiras = 77
        for k in range(tiras):
            u1, u2 = k / tiras, (k + 1) / tiras
            curva = lambda u: ancho * (u + 0.10 * alza * math.sin(math.pi * u))
            x1, x2 = curva(u1), curva(u2)
            w = max(1, int(x2) - int(x1) + 1)
            crece = 1 + 0.10 * alza * math.sin(math.pi * u2 / 2)
            h = int(1020 * crece)
            origen = (960 + int(924 * u1), 30, 12, 1020) if derecha else (960 - int(924 * u2), 30, 12, 1020)
            tira = pygame.transform.scale((de if derecha else a).subsurface(origen), (w, h))
            luz = int(255 - 95 * alza * (1 - 0.55 * math.sin(math.pi * u1)))
            tira.fill((luz, luz, luz), special_flags=pygame.BLEND_RGB_MULT)
            s.blit(tira, (960 + int(x1) if derecha else 960 - int(x1) - w, 540 - h // 2))

    def dibuja(self, ventana, imagen, motivo):
        self.motiva(motivo)
        ahora = time.monotonic()
        motivo = self.parte(motivo)[0]
        if motivo != self.visto and ahora - self.visto_desde > 1.4:  # que dé tiempo a leerlo
            self.visto, self.visto_desde = motivo, ahora
        motivo = self.visto
        t = ahora - self.reloj
        fin_mapa = max(max(3, sum(map(len, self.explica)) / LETRAS_S) + LECTURA, self.espera)
        if self.pagina == "va" and t >= GIRO:
            self.pagina, self.reloj, t = "mapa", ahora, 0
        elif self.pagina == "mapa" and t >= fin_mapa:
            self.pagina, self.reloj, t = "vuelve", ahora, 0
        elif self.pagina in ("vuelve", "hoja") and t >= GIRO:
            self.pagina = "juego"
        s = self.final
        if self.pagina == "juego":
            self.spread_juego(s, imagen, motivo)
        elif self.pagina == "mapa":
            self.spread_mapa(s, t)
        else:
            if self.motivo_girado != (motivo, self.pagina):  # las dos dobles páginas no cambian mientras gira la hoja
                self.motivo_girado = (motivo, self.pagina)
                self.spread_juego(self.otra if self.pagina == "hoja" else self.hoja, imagen, motivo)
                if self.pagina == "hoja":
                    limpia, self.entradas = self.entradas, self.llena
                    self.spread_juego(self.hoja, imagen, motivo)
                    self.entradas = limpia
                else:
                    self.spread_mapa(self.otra, 0 if self.pagina == "va" else 99)
            f = t / GIRO
            f = f * f * (3 - 2 * f)
            va = self.pagina != "vuelve"
            self.gira(s, self.hoja if va else self.otra, self.otra if va else self.hoja, f, va)
        w, h = ventana.get_size()
        k = min(w / ANCHO, h / ALTO)
        t = (int(ANCHO * k), int(ALTO * k))
        ventana.fill((24, 17, 12))
        ventana.blit(s if t == (ANCHO, ALTO) else pygame.transform.smoothscale(s, t), ((w - t[0]) // 2, (h - t[1]) // 2))
