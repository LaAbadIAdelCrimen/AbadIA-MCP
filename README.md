# AbadIA-MCP

Servidor MCP para que un agente (Claude u otro cliente) juegue a **La Abadía del Crimen**, y un visor con ventana y
sonido para que una persona vea la partida.

| Fichero | Qué es |
|---|---|
| `mcp/abadIA-MCP.py` | El servidor: las herramientas que usa el agente |
| `mcp/oscuridad.py` | Lo usa el servidor para no enseñar en el JSON lo que a oscuras no se ve |
| `mcp/registro.py` | Lo usa el servidor para anotar cada jugada y publicar la página en vivo |
| `mcp/visor.py` | El visor. Es independiente: no hace falta para jugar |

El juego es una librería, `libAbadIA.so`, que se compila desde
[VigasocoSDL-AI](https://github.com/LaAbadIAdelCrimen/VigasocoSDL-AI/tree/libabadiaCLAUDE). Este repositorio es un
submódulo suyo, en `extra/mcp-server`.

## Poner en marcha el servidor

Lo más sencillo es el contenedor. La
[guía de instalación](https://github.com/LaAbadIAdelCrimen/VigasocoSDL-AI/blob/libabadiaCLAUDE/extra/Docker/mcp/README.md)
explica cómo construirlo, conectarlo a Claude Desktop y usar cada herramienta.

## Ver la partida

Hay dos formas, y ninguna afecta a la partida del agente:

- **Página web:** <http://localhost:4477/>. Enseña la última pantalla y las últimas jugadas. No tiene sonido ni hay
  que instalar nada, pero salta de una jugada a la siguiente. Con el contenedor hay que publicar el puerto (paso 2).
- **Visor:** una ventana con sonido, a la velocidad del juego original. Debajo de la pantalla escribe el motivo que ha
  dado el agente para cada jugada.

### Cómo funciona el visor

El servidor anota en un fichero, `registro-mcp.log`, cada tecla que pulsa el agente. El visor lee ese fichero y pulsa las
mismas teclas en **su propia copia del juego**. Por eso puede ir más despacio que el agente, pausarse o repetir una partida
antigua sin tocar la original.

### Instalar el visor

Hace falta Linux con escritorio, o Windows con WSL 2 (Windows 11 y las versiones recientes de WSL ya muestran ventanas y
sonido de Linux). Las órdenes son para Ubuntu:

```bash
sudo apt-get install -y git g++ make python3-venv
git clone -b libabadiaCLAUDE --recurse-submodules https://github.com/LaAbadIAdelCrimen/VigasocoSDL-AI.git
cd VigasocoSDL-AI
make -C VigasocoSDL -f Makefile.libtest libAbadIA.so
python3 -m venv ~/visor
~/visor/bin/pip install pygame==2.6.1
```

El resto de las órdenes se escriben en esa misma carpeta, `VigasocoSDL-AI`.

### Ver una partida en directo

1. Crea una carpeta para el registro:

   ```bash
   mkdir -p ~/abadia-registro && chmod 777 ~/abadia-registro
   ```

2. El servidor tiene que escribir ahí. En la configuración del cliente MCP, su orden debe ser esta:

   ```bash
   podman run -i --rm -v abadia-partidas:/partidas -p 127.0.0.1:4477:4477 \
     -v ~/abadia-registro:/registro -e ABADIA_REGISTRO=/registro abadia-mcp
   ```

   Si el cliente no entiende `~`, escribe la ruta completa de la carpeta.

3. Abre el visor, antes o después de que el agente empiece:

   ```bash
   ~/visor/bin/python extra/mcp-server/mcp/visor.py \
     --lib VigasocoSDL/libAbadIA.so --vivo ~/abadia-registro/registro-mcp.log
   ```

Es normal que vaya con retraso: el agente da veinte pasos en un instante y luego piensa. Cuando no queda nada por
enseñar, el título dice «el agente está pensando». Si acumula más de 20 segundos, acelera hasta alcanzarlo.

Los finales van siempre a velocidad normal. Si Guillermo muere o le expulsan y el agente carga otra partida, el visor
espera a que la frase termine de pasar, avisa de que la partida ha acabado y solo entonces sigue con la siguiente.

### Repetir una partida

El servidor guarda cada sesión en una carpeta `ordenes/<fecha>-<proceso>/`, dentro de la carpeta de partidas. Con el
contenedor, está en el volumen; para sacarla:

```bash
podman run --rm -v abadia-partidas:/partidas abadia-mcp tar -C /partidas -c ordenes | tar -x
```

Después, indica la carpeta de la sesión:

```bash
V="$HOME/visor/bin/python extra/mcp-server/mcp/visor.py --lib VigasocoSDL/libAbadIA.so"
$V ordenes/20261228-142500-1/               # verla
$V ordenes/20261228-142500-1/ --comprueba   # sin ventana: dice si la repetición coincide
```

### Ver la partida como un libro

Con `--libro`, el visor enseña la partida en un libro abierto: el juego en una página y los planes y notas del agente en
la otra. Con `--voces`, además, se oye una narración. Al repetir una partida, empieza en pausa: pulsa espacio.

```bash
$V ordenes/20261228-142500-1/ --libro carpeta-del-libro --voces carpeta-de-voces
```

- `carpeta-del-libro` lleva una copia de `mcp/libro/libro.py` y un `guion.json` que relaciona el motivo de una jugada con
  sus notas: `{"motivo": {"Título de la nota": "Texto"}}`. Sin él, el libro sale sin notas.
- `carpeta-de-voces` lleva los `.wav` y otro `guion.json`: `{"motivo": "voz.wav"}`.

El libro usa la letra Garamond de Windows si la encuentra en WSL; si no, la que trae pygame.

### Volver a ver un fallo

Pulsa `F` en cualquier ventana del visor: sale la lista de muertes, expulsiones y bajadas de obsequium, con la más
reciente arriba. Elige una con el ratón, o con las flechas e Intro, y se ve en la misma ventana, desde un minuto antes
hasta el final. `R` la repite y `D` vuelve al directo.

También se puede hacer desde la línea de órdenes:

```bash
$V ordenes/20261228-142500-1/ --escenas     # los lista, numerados
$V ordenes/20261228-142500-1/ --escena 3    # enseña el tercero, desde un minuto antes
```

Con `--segundos N` se elige cuánto se ve antes del fallo; con 0 empieza en la última partida cargada.

### Teclas y opciones

| Tecla | Qué hace |
|---|---|
| `F` | Lista los fallos para volver a verlos |
| `D` | Vuelve al directo |
| Espacio | Pausa y continúa |
| `+` y `-` | Doble o mitad de velocidad |
| `M` | Quita y pone el sonido |
| `R` | Repite el fallo que se está viendo |
| Esc | Cierra el visor |

| Opción | Qué hace |
|---|---|
| `--desde-el-principio` | En directo, enseña también lo ya jugado en vez de saltar al momento actual |
| `--velocidad N` | Velocidad inicial; 1 es la del juego |
| `--retraso N` | Segundos de retraso a partir de los que acelera (20) |
| `--partidas CARPETA` | Dónde buscar las partidas guardadas (`.save`) que carga el agente |
| `--sonidos CARPETA` | Dónde están los `.wav`, si no se usa el árbol de VigasocoSDL-AI |

### Si algo falla

- **No se oye nada en WSL tras suspender el portátil:** cierra el visor, ejecuta `pulseaudio -k` si tu distribución usa su
  propio PulseAudio, y vuelve a abrirlo. Si usas el sonido de WSLg y no vuelve, queda `wsl --shutdown`, pero **cierra
  también la partida del agente**: guárdala antes.
- **El título dice `NO COINCIDE`:** lo que enseña ya no es lo que jugó el agente. Casi siempre es porque cargó una partida
  que el visor no encuentra. Con el contenedor están en el volumen, no en tu carpeta: sácalas e indica dónde con
  `--partidas`. También ocurre si el visor y el servidor usan versiones distintas de `libAbadIA.so`.
- **La ventana se queda en la pantalla inicial:** el registro está vacío o es otro. Comprueba la ruta de `--vivo`.

## Código antiguo

Las versiones y pruebas de 2025 se han quitado para no confundir. Siguen en el histórico: `git log --stat -- mcp tests`.
