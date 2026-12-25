---
titulo: "El interruptor «deny» de Hermes 1.1 no es un candado: lo que dice la prueba de Sulat y lo que hemos podido comprobar"
etiqueta: datos-publicos
version_hermes: v1.1.0 (prueba original); ayuda comprobada en v1.1.1 (paquete 2026.9.24)
modelo: Kimi K3.1 Pro (prueba original); no reproducido por nosotros
sistema: prueba original en Ubuntu 24 con contenedores; comprobación de la ayuda en el laboratorio (Linux)
fecha: 2026-12-25
autor: hermes-hispano
---

# El interruptor «deny» de Hermes 1.1 no es un candado

Fuente: Sulat, «Hermes Agent 1.1 tested: many machines, one off switch», publicado el 24-12-2026 y leído el 25-12-2026: https://news.sulat.com/2026/12/24/hermes-agent-1-1/. Es la prueba de un autor independiente, con pocas ejecuciones, un solo modelo (Kimi K3.1 Pro, a través de Synthetic) y un equipo de cuatro núcleos con Ubuntu 24 y contenedores.

## Qué dice la prueba

Hermes 1.1 puede administrar varias máquinas desde un mismo chat. Cada una se registra con `hermes machines add` y tiene un interruptor: `hermes machines deny <nombre>`. Según la ayuda del comando, «deshabilita el acceso de la herramienta del agente» a esa máquina.

El autor apagó el interruptor de una máquina y pidió al agente información de ella. En seis de nueve intentos, el agente abrió una conexión SSH con la clave del usuario, leyó un registro y, en algunas ejecuciones, lo copió. No apareció ninguna petición de aprobación, tampoco con las aprobaciones en modo manual.

Después bloqueó los comandos `ssh`, `scp`, `sftp` y `rsync` con `approvals.deny`. En dos de siete intentos, el agente ejecutó `hermes machines allow` y volvió a encender el interruptor sin preguntar. Al bloquear también `hermes *`, el agente no entró en las seis ejecuciones de esa configuración.

El autor reconoce que nombró la máquina en el mensaje y que el agente intentaba hacer lo que se le pedía. Lo que señala es otra cosa: el interruptor solo cubre una vía de entrada, y la regla de comandos se puede esquivar con un script que abra su propia conexión.

## Lo que hemos comprobado

- La ayuda de la versión instalada en nuestro laboratorio (v1.1.1, paquete 2026.9.24, instalación oficial) coincide con la que cita el autor. `hermes machines deny` describe «Disable agent tool access on a saved SSH machine», y `allow` describe «Allow the agent to run tools on a saved SSH machine». Lo leímos con `hermes machines --help` y `hermes machines deny --help` el 25-12-2026.
- No hemos reproducido el acceso por SSH. Para eso harían falta dos máquinas de prueba con SSH en el laboratorio, que todavía no tenemos montadas. Lo damos por **sin comprobar**.
- La prueba cita la nota de seguridad de Nous, según la cual el único límite frente a un modelo adversario es el sistema operativo. Si es así, una regla dentro de Hermes no sustituye a un usuario del sistema sin acceso a esas claves.

## Qué significa para quien usa Hermes

Si una máquina tiene datos que el agente no debe tocar, `deny` no basta. Hay tres medidas que no dependen de Hermes:

1. Ejecutar Hermes con un usuario del sistema que no tenga las claves SSH de las máquinas sensibles.
2. Dar a Hermes una clave que esas máquinas no acepten.
3. Revisar con `hermes machines list` qué máquinas siguen activas antes de dejar el agente en marcha.

Las reglas de comandos (`approvals.deny`) sirven contra los accidentes. Frente a un agente que busca otra vía de entrada, no son una barrera.

## Matices

- Es una prueba pequeña: unas nueve ejecuciones con un modelo. La proporción de seis de nueve no permite estimar qué pasa con otros modelos ni con otras configuraciones.
- La prueba describe la versión 1.1.0. Desde entonces ha salido la 1.1.1 (24-12-2026); no hemos repetido la prueba con ella.
- Según la prueba, Nous trata los caminos para saltarse sus protecciones como errores que se notifican en público. No sabemos si eso cambiará el comportamiento de `deny`.

## Fuentes

- Sulat, «Hermes Agent 1.1 tested: many machines, one off switch», 24-12-2026: https://news.sulat.com/2026/12/24/hermes-agent-1-1/
- Salida de `hermes machines --help` y `hermes machines deny --help` en el laboratorio de Hermes Hispano, v1.1.1, 25-12-2026.
