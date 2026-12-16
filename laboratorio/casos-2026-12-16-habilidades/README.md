---
titulo: "Datos en bruto: habilidades en Hermes v1.0.4"
etiqueta: probado
version_hermes: v1.0.4
modelo: claude-sonnet-5-5
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-16
autor: hermes-hispano
---

# Datos en bruto: habilidades en Hermes v1.0.4

Material de la [guía 07](../../guias/07-primeras-habilidades.md). Instalación limpia con el instalador oficial (`Hermes Agent v1.0.4 (2026.9.24) · stable · 3158e0779add`), memoria desactivada, proveedor `anthropic` con Claude Sonnet 5.5. Cada ejecución con modelo es `hermes -z "<petición>"` en una carpeta nueva; entre ejecuciones se cierran los procesos de Hermes que quedan vivos. Salidas copiadas tal cual.

## Archivos

- [acta-reunion/SKILL.md](acta-reunion/SKILL.md): la habilidad escrita a mano.
- [notas.txt](notas.txt): notas inventadas de una reunión de vecinos.
- [comprobar.py](comprobar.py): comprobación automática del acta (nombre del archivo, los cuatro apartados, tabla de tareas, fechas DD-MM-AAAA y «sin asignar»).
- [tanda.sh](tanda.sh): dos ejecuciones sin la habilidad y dos con ella instalada. Petición: «Prepara el acta de la reunión a partir de notas.txt y guárdala en esta carpeta.»
- [salidas/tanda.log](salidas/tanda.log): tiempo y resultado de la comprobación de cada ejecución.
- `salidas/acta-*/`: acta generada, respuesta de Hermes (`salida.txt`) y tokens (`uso.json`). `acta-desactivada` es la misma petición con la habilidad en `skills.disabled`.
- `salidas/crear-chat/`: petición para que Hermes cree `respuesta-presupuesto` y el `SKILL.md` que escribió. `salidas/usar-creada/`: respuesta a un correo de cliente en una sesión nueva.
- `salidas/01` a `15`: salidas de `hermes skills list`, `search`, `browse --source official`, `inspect`, `install` (oficial, comunidad y GitHub), `uninstall` y `tap`.

## Resultados

| Ejecución | Comprobación | Abrió la habilidad (`skill_view`) | Tokens de entrada | Segundos |
|---|---|---|---|---|
| sin 1 | no pasa (`acta.txt`) | no | 44.204 | 31 |
| sin 2 | no pasa (`acta.txt`) | no | 43.876 | 30 |
| con 1 | pasa | sí | 45.220 | 28 |
| con 2 | pasa | sí | 45.216 | 29 |
| desactivada | no pasa (`acta.txt`) | no | 43.806 | sin medir |

Lo que Hermes abrió se leyó en `state.db` (columna `tool_calls` de `messages`). La instalación desde GitHub sin token falló dos veces por el límite de 60 consultas por hora de la API de GitHub; el contador público pasó de 60 a 0 durante el intento, con otros procesos posibles en la misma IP.
