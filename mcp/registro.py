"""Registro en vivo de la partida, para seguirla desde fuera.

- Texto: una línea por llamada en registro-mcp.log (con rotación).
- Órdenes: el mismo texto, completo y sin rotación, en ordenes/<fecha>-<proceso>/
  dentro de la carpeta de partidas, con las partidas que se cargan. Con esa carpeta,
  visor.py repite la partida exacta.
- Capturas: solo momentos clave en capturas/, y como mucho MAX_CAPTURAS en total.
- Imagen en vivo: nunca va a disco. La última pantalla se deja sin comprimir en
  /dev/shm (memoria) y una página en http://localhost:4477/ la convierte a PNG
  solo cuando alguien la mira.

Puede haber varios servidores MCP a la vez: comparten registro y página, y la
página enseña la última partida que se ha movido.

No escribe nunca en stdout (es el canal del protocolo MCP) y, si algo falla, el
juego sigue. Variables de entorno:
  ABADIA_REGISTRO  carpeta del registro; vacía lo desactiva. Por defecto
                   /tmp/abadiaFB si existe
  ABADIA_ORDENES   carpeta de las órdenes; vacía lo desactiva. Por defecto
                   ordenes/ dentro de ABADIA_PARTIDAS
  ABADIA_VIVO      dirección:puerto de la página; vacía la desactiva. Por defecto
                   puerto 4477, accesible desde fuera solo si es un contenedor
"""
import fcntl
import functools
import http.server
import json
import os
import struct
import threading
import time
import zlib

MAX_LOG = 1_000_000  # al superarlo se guarda como .1 y se empieza otro
MAX_CAPTURAS = 50
MOTIVOS_CLAVE = {"cambio_pantalla", "frase", "cambio_obsequium", "fin_partida", "partida_nueva"}
EN_CONTENEDOR = os.path.exists("/run/.containerenv") or os.path.exists("/.dockerenv")

CARPETA = os.environ.get("ABADIA_REGISTRO", "/tmp/abadiaFB" if os.path.isdir("/tmp/abadiaFB") else "")
VIVO = os.environ.get("ABADIA_VIVO", ("0.0.0.0" if EN_CONTENEDOR else "127.0.0.1") + ":4477")
PARTIDAS = os.environ.get("ABADIA_PARTIDAS", os.path.expanduser("~/partidas-abadia"))
ORDENES = os.environ.get("ABADIA_ORDENES", os.path.join(PARTIDAS, "ordenes"))
if ORDENES:
    ORDENES = os.path.join(ORDENES, "%s-%d" % (time.strftime("%Y%m%d-%H%M%S"), os.getpid()))
fallo = None  # por qué no se han podido guardar las órdenes
LOG = os.path.join(CARPETA, "registro-mcp.log")
CAPTURAS = os.path.join(CARPETA, "capturas")
MEMORIA = "/dev/shm/abadia-vivo.%d" % os.getuid()

PAGINA = """<!doctype html><html lang="es"><meta charset="utf-8"><title>AbadIA en vivo</title>
<style>body{margin:0;padding:12px;background:#111;color:#ddd;font:14px/1.45 system-ui}
img{display:block;width:min(100%,960px);image-rendering:pixelated;background:#000}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.5 monospace}</style>
<img id="i" alt="Pantalla del juego"><p id="e"></p><pre id="t"></pre><script>
let v='';const $=i=>document.getElementById(i);
async function mira(){
  if(!document.hidden)try{
    const r=await(await fetch('estado')).json();
    if(r.version!==v){v=r.version;if(v)$('i').src='imagen.png?'+v}
    $('e').textContent=v?'Última jugada: '+r.hora:'Todavía no se ha jugado';
    $('t').textContent=r.lineas.reverse().join('\\n');
  }catch(e){$('e').textContent='Sin conexión con el servidor MCP'}
  setTimeout(mira,500)}
mira()</script></html>"""


def png(pixeles, paleta):
    """640x200 indexados -> PNG de 1280x800."""
    filas = []
    for y in range(200):
        fila = pixeles[y * 640:(y + 1) * 640]
        doble = bytearray(1280)
        doble[0::2] = fila
        doble[1::2] = fila
        filas.append((b"\0" + bytes(doble)) * 4)

    def trozo(tipo, datos):
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))

    return (b"\x89PNG\r\n\x1a\n"
            + trozo(b"IHDR", struct.pack(">IIBBBBB", 1280, 800, 8, 3, 0, 0, 0))
            + trozo(b"PLTE", paleta)
            + trozo(b"IDAT", zlib.compress(b"".join(filas)))
            + trozo(b"IEND", b""))


def _anota(linea):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    if os.path.getsize(LOG) > MAX_LOG:
        with open(LOG + ".lock", "w") as cerrojo:  # puede haber varios servidores
            fcntl.flock(cerrojo, fcntl.LOCK_EX)
            if os.path.getsize(LOG) > MAX_LOG:
                os.replace(LOG, LOG + ".1")


def _archiva(nombre, datos, modo):
    """Al contrario que el resto del registro, si falla se avisa a quien juega."""
    global fallo
    if not ORDENES:
        return
    try:
        os.makedirs(ORDENES, exist_ok=True)
        with open(os.path.join(ORDENES, nombre), modo) as f:
            f.write(datos)
    except FileExistsError:
        pass  # la primera copia es la que necesita el visor: las demás salen de repetir la partida
    except OSError as e:
        fallo = str(e)


def archiva_partida(nombre, datos):
    _archiva(nombre + ".save", datos, "xb")


def _captura(motivo, pixeles, paleta):
    os.makedirs(CAPTURAS, exist_ok=True)
    nombre = "%s-%03d-%d-%s.png" % (time.strftime("%Y%m%d-%H%M%S"), time.time() * 1000 % 1000, os.getpid(), motivo)
    with open(os.path.join(CAPTURAS, nombre), "wb") as f:
        f.write(png(pixeles, paleta))
    for vieja in sorted(f for f in os.listdir(CAPTURAS) if f.endswith(".png"))[:-MAX_CAPTURAS]:
        try:
            os.remove(os.path.join(CAPTURAS, vieja))
        except FileNotFoundError:
            pass  # la ha borrado otro servidor


def _a_memoria(pixeles, paleta):
    provisional = "%s.%d" % (MEMORIA, os.getpid())
    with open(provisional, "wb") as f:
        f.write(pixeles + paleta)
    os.replace(provisional, MEMORIA)


def _resumen_args(args, semilla=None):
    if "controles" in args:  # step: solo los controles pulsados
        texto = "controles=" + str([i for i, c in enumerate(args["controles"]) if c])
        return texto + (" semilla=%d" % semilla if semilla else "")
    texto = " ".join("%s=%s" % par for par in args.items() if par[0] != "porque")
    if semilla:
        texto += " semilla=%d" % semilla
    if args.get("porque"):  # al final y sin " -> ", que separa la orden de su resultado
        texto += " porque=" + json.dumps(args["porque"].replace("->", "=>"), ensure_ascii=False)
    return texto


def _resumen(r):
    if not isinstance(r, dict):
        return "imagen"
    r = r.get("estado_final") or r
    if "Personajes" in r:  # estado interno: solo lo que también se ve en el marcador
        return "obsequium=%s dia=%s" % (r.get("obsequium"), r.get("dia"))
    return " ".join("%s=%s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in r.items() if v not in (None, []))


class _Pagina(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        # solo este equipo: rechaza otros nombres (DNS rebinding)
        if self.headers.get("Host", "").rsplit(":", 1)[0] not in ("localhost", "127.0.0.1"):
            return self.send_error(403)
        ruta = self.path.split("?")[0]
        try:
            if ruta == "/":
                self._envia("text/html; charset=utf-8", PAGINA.encode())
            elif ruta == "/imagen.png":
                with open(MEMORIA, "rb") as f:
                    datos = f.read()
                self._envia("image/png", png(datos[:128000], datos[128000:]))
            elif ruta == "/estado":
                self._envia("application/json", json.dumps(self._estado()).encode())
            else:
                self.send_error(404)
        except FileNotFoundError:
            self.send_error(404)
        except ConnectionError:
            pass

    @staticmethod
    def _estado():
        lineas = []
        if CARPETA and os.path.exists(LOG):
            with open(LOG, "rb") as f:
                f.seek(max(0, os.path.getsize(LOG) - 12000))
                lineas = f.read().decode("utf-8", "replace").splitlines()[-25:]
        try:
            s = os.stat(MEMORIA)
        except FileNotFoundError:
            return {"version": "", "hora": "", "lineas": lineas}
        return {"version": str(s.st_mtime_ns), "hora": time.strftime("%H:%M:%S", time.localtime(s.st_mtime)),
                "lineas": lineas}

    def _envia(self, tipo, datos):
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *a):
        pass


_servidor = None


def _sirve():
    """Abre la página si nadie la tiene abierta. Se reintenta en cada llamada:
    si se cierra el servidor MCP que la servía, la recoge el que esté jugando."""
    global _servidor
    if _servidor or not VIVO:
        return
    direccion, puerto = VIVO.rsplit(":", 1)
    try:
        _servidor = http.server.ThreadingHTTPServer((direccion, int(puerto)), _Pagina)
    except OSError:
        return  # la sirve otro
    _servidor.daemon_threads = True
    threading.Thread(target=_servidor.serve_forever, daemon=True).start()


def _intenta(f, *args):
    try:
        f(*args)
    except Exception:
        pass  # el registro nunca debe parar el juego


_dentro = False


def registrada(pantalla, siembra=None):
    """Decorador para las herramientas. `pantalla` devuelve (píxeles, paleta).
    `siembra` fija la semilla de cada orden, que se anota para poder repetirla."""
    def decora(f):
        @functools.wraps(f)
        def envuelta(*args, **kwargs):
            global _dentro
            if _dentro:  # una herramienta que llama a otra se anota una sola vez
                return f(*args, **kwargs)
            _dentro = True
            inicio = time.time()
            r = None
            error = ""
            semilla = int(inicio * 1000) if siembra and f.__name__ in ("pulsar", "step") else None
            if semilla:
                siembra(semilla)
            try:
                r = f(*args, **kwargs)
                return r
            except Exception as e:
                error = "ERROR %s" % e
                raise
            finally:
                _dentro = False
                _intenta(_apunta, f.__name__, kwargs, semilla, r, error, time.time() - inicio, pantalla)
        return envuelta
    return decora


def _apunta(nombre, kwargs, semilla, r, error, duracion, pantalla):
    _intenta(_sirve)
    linea = " ".join(("%s [%d] %s %s -> %s (%.0f ms)" % (
        time.strftime("%Y-%m-%d %H:%M:%S"), os.getpid(), nombre, _resumen_args(kwargs, semilla),
        error or _resumen(r), duracion * 1000)).split())
    _archiva("ordenes.txt", (linea + "\n").encode(), "ab")
    if CARPETA:
        _intenta(_anota, linea)
    if nombre in ("ver_pantalla", "guardar_partida"):
        return  # no cambian la pantalla
    imagen = pantalla()
    if VIVO:
        _intenta(_a_memoria, *imagen)
    motivo = r.get("motivo") if isinstance(r, dict) else None
    if CARPETA and motivo in MOTIVOS_CLAVE:
        _intenta(_captura, motivo, *imagen)
