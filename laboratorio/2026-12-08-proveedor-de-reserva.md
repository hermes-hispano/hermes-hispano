---
titulo: "Qué hace Hermes cuando el proveedor principal falla: medimos el proveedor de reserva"
etiqueta: probado
version_hermes: v0.23.6
modelo: dos servidores locales simulados (compatibles con OpenAI), sin modelo de pago
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-08
autor: hermes-hispano
---

# Laboratorio 08-12-2026: qué hace Hermes cuando el proveedor principal falla

Hermes permite declarar en `config.yaml` una lista `fallback_providers`, es decir, uno o varios proveedores de reserva a los que pasa cuando el modelo principal no responde. Es un ajuste habitual entre quienes usan un modelo local en casa y quieren que, si ese ordenador está apagado, Hermes siga contestando con un modelo de pago. El 06-12 se abrieron en el repositorio oficial dos incidencias sobre este mecanismo: según [#165075](https://github.com/NousResearch/hermes-agent/issues/165075), con el servidor principal apagado la reserva no llegaba a usarse, y según [#165097](https://github.com/NousResearch/hermes-agent/issues/165097), una entrada de reserva mal escrita se descartaba sin avisar. Las dos se cerraron con la [PR #165136](https://github.com/NousResearch/hermes-agent/pull/165136), fusionada en la rama principal el 07-12. Ese arreglo no está en la versión estable que instala hoy cualquier usuario, la v0.23.6 del 02-12 (comprobado con la comparación de GitHub entre la etiqueta y el commit de la PR). Hemos medido qué ocurre en esa versión estable con cinco tipos de avería del proveedor principal, una entrada de reserva mal escrita y dos casos de control.

## Método

Montamos dos servidores mínimos compatibles con la API de OpenAI en la misma máquina. El principal responde siempre con el error que le indicamos (401, 429, 500 o 503) o, en otro caso, ni siquiera existe: Hermes apunta a un puerto cerrado, como ocurre con un ordenador apagado o un servidor caído. El de reserva responde siempre con el texto «RESERVA-OK», de modo que la respuesta final dice por sí sola quién contestó. Cada servidor anota la hora de cada petición que recibe.

Cada ejecución usa Hermes v0.23.6 recién instalado con el instalador oficial, una carpeta de configuración nueva, la memoria desactivada y el número de reintentos por defecto (`agent.api_max_retries: 3`). Lanzamos `hermes -z "Responde solo OK"` y guardamos la salida, el código de salida, el registro `agent.log` y lo que dice `hermes fallback list`. Hicimos dos repeticiones de cada caso, 16 ejecuciones en total, el 08-12 entre las 9:11 y las 9:49 (hora de Madrid). Como no interviene ningún modelo real, el coste fue nulo y el resultado no depende de la calidad de un modelo. Los scripts, el registro de cada servidor y los extractos de los logs están en [`casos-2026-12-08-reserva`](casos-2026-12-08-reserva/); `resumir.py` recalcula la tabla a partir de ellos.

La reserva se declaró así, que es la forma que recoge la [documentación oficial](https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-providers) (consultada el 08-12):

```yaml
fallback_providers:
  - provider: custom
    model: modelo-lab
    base_url: http://127.0.0.1:18002/v1
    api_key: no-hace-falta
```

En el caso «entrada mal escrita» quitamos solo la línea `provider: custom`, que es uno de los ejemplos de reproducción de #165097.

## Resultados

El tiempo de cambio va desde el primer error del principal hasta la activación de la reserva, según la hora de cada línea de `agent.log`. Una ejecución sin averías tardó entre 21,4 y 21,9 segundos en nuestra máquina, contando el arranque de Hermes; ese tiempo hay que sumarlo a todas las filas.

| Avería del principal | Intentos al principal antes de cambiar | Tiempo hasta la reserva | ¿Contesta la reserva? | Código de salida |
|---|---|---|---|---|
| HTTP 401 (clave rechazada) | 1 | 0,3 s y 0,3 s | Sí | 0 |
| HTTP 429 con `Retry-After: 1` | 1 | 0,3 s y 0,2 s | Sí | 0 |
| HTTP 503 (sobrecarga) | 2 | 3,2 s y 3,5 s | Sí | 0 |
| HTTP 500 (error del servidor) | 3 | 7,3 s y 7,8 s | Sí | 0 |
| Puerto cerrado (servidor apagado) | 2 conexiones fallidas | 3,2 s y 3,0 s | Sí | 0 |
| Puerto cerrado y reserva sin `provider` | 22 intentos fallidos (una reconstrucción de la conexión y 5 ciclos de recuperación) | nunca | No: error a los 333,6 s y 332,9 s | 2 |
| Puerto cerrado y sin reserva (control) | igual que la fila anterior | nunca | No: error a los 332,2 s y 338,4 s | 2 |

Las dos repeticiones coinciden en todos los casos, con diferencias de décimas de segundo.

## Qué significan estos datos

En la versión estable, la reserva funciona con todas las averías que probamos cuando está bien escrita, incluido el servidor apagado. En nuestras condiciones no hemos reproducido el fallo que describe #165075. Esto coincide con lo que encontró un participante en la incidencia que la revisó ejecutando el código: la reserva sí se activa, pero antes Hermes reconstruye la conexión con el principal y espera unos segundos. En su prueba, con `api_max_retries: 1`, eso suponía unos 4 segundos más; la PR #165136 recoge 14,9 segundos antes del arreglo y 6,5 después, medidos con `hermes chat -q`. Con los reintentos por defecto nosotros vimos el cambio a los 3 segundos y el log no muestra esa reconstrucción, de modo que es de esperar que quien no haya tocado ese ajuste apenas note la diferencia cuando llegue la próxima versión. El orden de los tiempos sigue la clasificación interna del error: Hermes trata el 401 como definitivo y cambia sin reintentar; con el 429, al traer la cabecera `Retry-After`, deja el principal en espera y pasa a la reserva en el acto; el 503 lo clasifica como sobrecarga y el 500 como error del servidor, y en nuestras ejecuciones el segundo agotó un intento más que el primero.

Más relevante es el caso de la entrada mal escrita. Sin la clave `provider`, Hermes se comporta exactamente igual que si no hubiera reserva: cinco ciclos de recuperación contra el servidor apagado, más de cinco minutos de espera y un mensaje final que aconseja «add a backup provider with `hermes fallback add`», cuando el archivo ya declara uno. En v0.23.6 no aparece ningún aviso en `agent.log`, `hermes fallback list` responde «No fallback providers configured» y `hermes fallback check` dice lo mismo pero termina con código 0, de modo que tampoco sirve para detectar el problema desde un script. La configuración tiene aspecto de estar bien y el usuario solo se entera de lo contrario el día en que el principal se cae.

Observamos además que, con `hermes -z`, la salida contiene solo la respuesta de la reserva. La documentación indica que cada superficie muestra un aviso del tipo «Model fallback: … using …» en el momento del cambio; en el modo de una sola orden no lo vimos, ni en la salida estándar ni en la de errores. Quien use `hermes -z` en scripts no sabrá qué modelo contestó salvo que lea `agent.log`, donde sí queda la línea «Fallback activated».

## Qué cambia en la próxima versión

La PR #165136, fusionada el 07-12, hace dos cosas según su descripción y la documentación ya actualizada en la rama principal. Con un fallo de conexión y una reserva pendiente, Hermes pasa a ella sin reconstruir antes el cliente del principal. Además, cada entrada ignorada se nombra una vez en el log y en `hermes fallback list` y `hermes fallback check`, por su posición (`fallback_providers[1]`) y con la clave que falta, sin imprimir sus valores. La entrada mal escrita seguirá sin funcionar, por decisión explícita de los autores: inferir el proveedor a partir de un `base_url` cambiaría en silencio adónde van las peticiones y las claves. No lo hemos probado en la rama principal; lo repetiremos cuando el arreglo llegue a una versión estable.

## Qué recomendamos

Para añadir una reserva, el camino más seguro es `hermes fallback add`, que reutiliza el selector de `hermes model` y escribe la entrada completa. Si se edita `config.yaml` a mano, cada entrada necesita `provider` y `model`; para un servidor propio compatible con OpenAI, `provider: custom` más `base_url`. Después conviene ejecutar `hermes fallback list`: si responde «No fallback providers configured» con una entrada escrita en el archivo, esa entrada se está descartando. `hermes fallback check --live` envía una petición mínima a cada reserva y confirma que contesta; en nuestra prueba, con la entrada bien escrita, marcó «ready» con 545 ms de latencia.

Para un hispanohablante hay un matiz añadido. En nuestra prueba los mensajes salieron en inglés, y la frase «No fallback providers configured» no hace sospechar que el problema es una clave que falta en una entrada que sí existe. Por eso la comprobación con `hermes fallback list` tras cada cambio nos parece la recomendación más útil de esta prueba.

## Lo que no hemos comprobado

- Un servidor que acepta la conexión y no contesta nunca (tiempo de espera de lectura). La PR #165136 indica que ese caso mantiene la reconstrucción y la espera; no lo medimos.
- Proveedores reales (OpenRouter, Anthropic, Nous Portal) como principal o como reserva, y sus mensajes de error concretos, por ejemplo cuotas diarias agotadas.
- El modo interactivo, el escritorio y los canales de mensajería; solo usamos `hermes -z`.
- La vuelta al principal en el turno siguiente, que según la documentación ocurre en cada mensaje nuevo; con una sola orden por ejecución no se puede observar.
- La rama principal con el arreglo de la PR #165136.
- Si los mensajes cambian de idioma con otra configuración regional; ejecutamos con `LANG=C.UTF-8`.
