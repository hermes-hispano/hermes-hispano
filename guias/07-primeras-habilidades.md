---
titulo: Tus primeras habilidades, instalar, crear y compartir
etiqueta: probado
version_hermes: v1.0.4
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-16
autor: hermes-hispano
---

# Tus primeras habilidades, instalar, crear y compartir

> **Nota del 24-12-2026.** Desde la v1.1.0, Hermes ya no busca, instala ni actualiza habilidades de skills.sh ni de ClawHub, después de una campaña de habilidades maliciosas en skills.sh. Lo que esta guía cuenta de esos dos registros vale solo para la v1.0.x; para instalar desde GitHub se usa `hermes skills install propietario/repositorio/ruta`. Detalles y qué hacer si instalaste algo de allí: [noticia de la v1.1.0](https://hermes-hispano.github.io/noticias/2026-12-24-v1.1.0.html). El resto de la guía no lo hemos vuelto a probar en la v1.1.0.

Una habilidad (en inglés, *skill*) es un archivo `SKILL.md` con instrucciones para un tipo de tarea: los pasos, el formato que quieres y los errores que conviene evitar. Hermes guarda en sus instrucciones solo el nombre y la descripción de cada habilidad, y abre el archivo completo cuando una tarea encaja con esa descripción ([documentación de habilidades](https://hermesagent.com/docs/user-guide/features/skills)). Así no paga en cada mensaje el coste de textos que no necesita.

Hemos instalado, creado, desactivado y compartido habilidades en una instalación limpia de Hermes v1.0.4 con Claude Sonnet 5.5. La conclusión práctica es que una habilidad corta, escrita por ti para una tarea que repites, cambia el resultado de forma medible: con ella, el acta de una reunión salió con el formato pedido en las dos repeticiones; sin ella, en ninguna.

Comandos y salidas en bruto: [datos del 16-12-2026](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-16-habilidades).

Qué hemos probado y qué no:

- **Probado:** listar, buscar, inspeccionar, instalar y desinstalar desde el catálogo; escribir una habilidad a mano; pedir a Hermes que cree una; desactivar una; añadir un repositorio de GitHub como fuente. Todo en Linux.
- **No probado:** el escritorio y su botón «Install in Hermes», Windows y macOS, `/learn`, publicar con `hermes skills publish` y la instalación desde GitHub con token (sin token falló, lo contamos abajo).

## Dónde viven y cuáles tienes ya

Todas las habilidades están en `~/.hermes/skills/`, cada una en su carpeta. Una instalación nueva trae ya un lote de serie:

```bash
hermes skills list
```

En la nuestra, la última línea decía:

```
0 hub-installed, 38 builtin, 0 local — 38 enabled, 0 disabled
```

`builtin` son las de serie, `hub-installed` las que instalas del catálogo y `local` las que escribes tú o crea Hermes. Con `--source local` ves solo las tuyas.

Según la documentación, cada habilidad instalada funciona también como orden del chat: `/nombre-de-la-habilidad` seguida de lo que quieras pedir la carga a la fuerza en ese mensaje (no lo hemos probado en esta tanda). Desde la terminal, `hermes -z "..." --skills nombre` hace lo mismo en una consulta suelta; lo medimos en la [evaluación del 15-12](../laboratorio/2026-12-15-habilidad-document-to-action-items.md).

## Buscar e instalar del catálogo

```bash
hermes skills search "meeting minutes"
hermes skills inspect <identificador>
hermes skills install <identificador>
```

La búsqueda tardó 9 segundos y devolvió 25 resultados de varios registros. Busca en inglés: las descripciones que nos devolvió estaban en inglés o en chino.

Fíjate en la columna **Trust**. Las habilidades `official` las publica Nous Research junto a Hermes (había 142 opcionales con `hermes skills browse --source official`). Las `community` las sube cualquiera a registros como ClawHub o skills.sh. `inspect` te enseña el `SKILL.md` antes de instalar nada; úsalo siempre con las de la comunidad.

Al instalar, Hermes descarga la habilidad a una cuarentena, la analiza y solo después la copia a su sitio. Con la oficial `llm-wiki`, el análisis devolvió esto:

```
Scan: llm-wiki (official/builtin)  Verdict: CAUTION
  HIGH     privilege_escalation SKILL.md:482  "sudo loginctl enable-linger $USER"
  MEDIUM   persistence    SKILL.md:462        "# ~/.config/systemd/user/obsidian-wiki-sync.service"
  MEDIUM   supply_chain   SKILL.md:441        "npm install -g obsidian-headless"
Decision: ALLOWED — Allowed (builtin source, caution verdict)
```

Que una habilidad oficial salga con «CAUTION» no quiere decir que sea peligrosa: el analizador avisa de las órdenes con `sudo` o que dejan servicios instalados, y te dice la línea exacta para que la leas. La instaló porque la fuente es oficial. Una habilidad de la comunidad (`meeting-minutes-ai`, de ClawHub) salió «SAFE» y también se instaló, con un script de Python incluido. El veredicto mira patrones conocidos; no sustituye a leer lo que vas a instalar, y menos cuando trae scripts.

Para quitar una habilidad instalada del catálogo:

```bash
hermes skills uninstall <nombre>
```

Con `-y` la retiró al momento, sin preguntar.

## Escribir tu propia habilidad

Para una tarea que haces a menudo con tu propio formato, lo más útil es escribirla tú. Creamos `~/.hermes/skills/productividad/acta-reunion/SKILL.md` con este contenido (resumido; el archivo completo está en los [datos](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-16-habilidades/acta-reunion)):

```markdown
---
name: acta-reunion
description: Use when the user asks for meeting minutes (acta) from notes. Spanish format.
version: 1.0.0
---

# Acta de reunión en español

## Pasos
1. Lee las notas completas antes de escribir.
2. Guarda el acta en la misma carpeta como `acta-AAAA-MM-DD.md`, con la fecha de la reunión.
3. Usa exactamente estos apartados, en este orden: Asistentes, Acuerdos,
   Tareas (tabla con Tarea, Responsable, Fecha límite) y Próxima reunión.
4. Escribe todas las fechas como DD-MM-AAAA.
5. Si las notas no dicen un responsable o una fecha, escribe «sin asignar»; no lo inventes.
```

Antes de dar la habilidad por buena, revisa esto:

- La carpeta y el campo `name` deben llamarse igual, en minúsculas y con guiones.
- La `description` es lo único que Hermes ve antes de decidir si abre la habilidad. Escríbela como «úsala cuando…» y con las palabras que usarías al pedir la tarea. Nosotros la pusimos en inglés con la palabra «acta» dentro; funcionó con peticiones en español.
- No hace falta reiniciar nada. `hermes skills list` la mostró al instante como `local` y `enabled`.

### Lo que cambia con ella

Le dimos a Hermes unas notas de una reunión de vecinos inventadas y la misma petición, «Prepara el acta de la reunión a partir de notas.txt y guárdala en esta carpeta», dos veces sin la habilidad y dos con ella. Un script comprobaba el nombre del archivo, los cuatro apartados, la tabla de tareas, las fechas en formato DD-MM-AAAA y el «sin asignar».

| | Sin la habilidad | Con la habilidad |
|---|---|---|
| Pasa la comprobación | 0 de 2 | 2 de 2 |
| Archivo | `acta.txt`, texto sin formato | `acta-2026-12-15.md` |
| Fechas | «22 de diciembre de 2026» | «22-12-2026» |
| Tareas sin responsable | lo dice en una frase | «sin asignar» en la tabla |
| Tokens de entrada | 44.204 y 43.876 | 45.220 y 45.216 |
| Tiempo | 31 y 30 s | 28 y 29 s |

Sin la habilidad, el acta era correcta y se podía usar; simplemente no tenía el formato que queríamos, porque Hermes no podía adivinarlo. Con ella, Hermes abrió la habilidad por su cuenta en las dos ejecuciones (lo comprobamos en su base de datos de sesiones, con la llamada `skill_view`) y la siguió al pie de la letra. El coste extra fue de unos 1.000 tokens de entrada por tarea, y casi todos se leyeron de la caché.

Un matiz que la habilidad no corrigió: las notas decían «a la misma hora», sin lugar, y en las cuatro actas, con habilidad y sin ella, Hermes escribió que la próxima reunión sería también en el local social. Si un dato no puede inventarse, conviene decirlo para ese campo concreto, como hicimos con el responsable.

Este resultado es más claro que el de nuestra [evaluación de una habilidad de serie](../laboratorio/2026-12-15-habilidad-document-to-action-items.md), en la que Hermes no la abrió nunca porque la petición ya fijaba el formato. Una habilidad aporta cuando contiene algo que el modelo no puede saber, como tu formato o tus normas. Si solo repite lo que el modelo ya hace bien, gasta tokens y no cambia nada.

## Pedirle a Hermes que la cree

También puedes describirla en el chat. Le pedimos: «Crea una habilidad de Hermes llamada respuesta-presupuesto: cuando te pida contestar a un cliente que pide presupuesto, la respuesta debe saludar por el nombre, confirmar qué ha pedido, decir que el presupuesto llega en 48 horas y firmar como "Taller Ruiz"».

En 33 segundos dejó `~/.hermes/skills/respuesta-presupuesto/SKILL.md`, de 144 palabras. El primer intento le falló porque la descripción era demasiado larga y lo corrigió solo. En una sesión nueva le pasamos el correo de una clienta que pedía presupuesto para unas pastillas de freno: Hermes abrió la habilidad y contestó con su nombre, el encargo, el plazo de 48 horas y la firma.

Lee siempre lo que ha escrito antes de fiarte. Hermes añadió por su cuenta reglas que no le pedimos (responder en el idioma del cliente, no prometer precios). Eran razonables, pero son suyas, y en otra habilidad podrían no serlo.

Hermes también crea y corrige habilidades por iniciativa propia cuando resuelve una tarea complicada. Si prefieres aprobar cada cambio, la documentación describe la opción `skills.write_approval: true` en `config.yaml`; no la hemos probado.

## Desactivar sin borrar

Para que Hermes deje de ver una habilidad sin perderla, añádela a la lista `disabled` en `~/.hermes/config.yaml`:

```yaml
skills:
  disabled:
    - acta-reunion
```

`hermes skills list` pasó a mostrarla como `disabled`, y con la misma petición de antes Hermes no la abrió y volvió a guardar un `acta.txt` sin formato. Según su ayuda, `hermes skills config` hace lo mismo con un menú interactivo.

## Compartir habilidades

La forma más sencilla de compartir es una carpeta `skills/` en un repositorio público de GitHub, con una subcarpeta y un `SKILL.md` por habilidad. A eso Hermes lo llama *tap*. Quien quiera usarlas lo añade como fuente:

```bash
hermes skills tap add usuario/repositorio
hermes skills tap list
```

Con `anthropics/skills` lo añadió al instante con la ruta `skills/`. Los taps nuevos tienen confianza `community`: sus habilidades pasan el mismo análisis que cualquier otra de la comunidad ([documentación](https://hermesagent.com/docs/user-guide/features/skills)).

Instalar una sola habilidad de un repositorio, sin añadirlo entero, se hace con su ruta:

```bash
hermes skills install anthropics/skills/skills/docx
```

En nuestro servidor esto falló dos veces con «GitHub API rate limit exhausted (unauthenticated: 60 requests/hour)», después de un minuto de espera cada vez. El contador público de GitHub pasó de 60 consultas libres a 0 durante el intento. La documentación dice que una instalación gasta unas dos consultas; en nuestra IP pueden trabajar otros procesos, así que no atribuimos todo el gasto a Hermes. La solución que propone el propio mensaje es poner `GITHUB_TOKEN` en `~/.hermes/.env`, que sube el límite a 5.000 por hora. Si instalas desde GitHub a menudo, crea un token de solo lectura y ponlo ahí.

Para publicar en un registro existe `hermes skills publish <carpeta> --to github|clawhub`. No lo hemos probado.

## Resumen de comandos

```bash
hermes skills list                     # qué tienes y si está activa
hermes skills list --source local      # solo las tuyas
hermes skills search "<tema en inglés>"
hermes skills inspect <identificador>  # leer antes de instalar
hermes skills install <identificador>
hermes skills uninstall <nombre>
hermes skills config                   # activar y desactivar con un menú (sin probar)
hermes skills tap add usuario/repo     # añadir un repositorio como fuente
```

## Fuentes

- Pruebas propias del 16-12-2026 en Hermes v1.0.4 (commit 3158e0779add), con Claude Sonnet 5.5: [comandos, habilidades, notas y salidas](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-16-habilidades).
- [Skills System](https://hermesagent.com/docs/user-guide/features/skills), documentación oficial de Hermes Agent, consultada el 16-12-2026.
- `hermes skills --help` y la ayuda de cada subcomando en v1.0.4.
