---
titulo: "Varios Hermes en un servidor pequeño: comentario a la prueba de Mercury, repetida en nuestro laboratorio"
etiqueta: probado
version_hermes: v1.0.1
modelo: servidor local simulado (compatible con OpenAI) para el arranque; claude-sonnet-5-5 para la tarea real
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos limitados a 2 con taskset, 7,6 GB de RAM)
fecha: 2026-12-11
autor: hermes-hispano
---

# Varios Hermes en un servidor pequeño: comentario a la prueba de Mercury, repetida en nuestro laboratorio

Comentamos [«8 agents on a 4 GiB server: Mercury vs Hermes Agent»](https://mercuryagent.sh/blog/hermes-agent-took-155-seconds-to-boot), publicado el 08-12-2026 por el equipo de Mercury Agent (Cosmic Stack) y leído el 11-12-2026. Conviene saber desde el principio que lo firma un competidor: Mercury es otro agente y la prueba la diseñaron y ejecutaron ellos. Por eso hemos repetido la parte que más importa a quien tiene Hermes en un servidor modesto, el arranque y la memoria con varias instancias a la vez, con Hermes v1.0.1 en nuestro laboratorio. Scripts y datos en bruto: [`casos-2026-12-11-arranque`](../laboratorio/casos-2026-12-11-arranque/).

## Qué mide la prueba de Mercury

El equipo de Mercury lanzó a la vez ocho instancias de cada agente dentro de un contenedor limitado a 2 núcleos y 4 GiB de memoria sin intercambio, todas con el mismo modelo (DeepSeek Flash) y la misma tarea pequeña: escribir una criba de primos con sus tests, ejecutarlos y dar el número y la suma de los primos menores que dos millones. Un validador propio comprobaba cada resultado y un proxy entre los agentes y el modelo contaba tokens y tiempos. Hermes se compiló desde el código del 08-12 (commit `2e0157dd93`) y se lanzó con `hermes -z` y `--yolo`.

Los dos agentes resolvieron las 16 tareas. La diferencia estuvo en todo lo demás: la flota de Hermes tardó 171 s y llegó a 3,77 GiB, el 94 % del límite, frente a 78 s y 1,19 GiB de Mercury. Según sus datos, la mediana de Hermes desde el lanzamiento hasta la primera petición al modelo fue de unos 155 s con ocho instancias y de unos 40 s con dos. A favor de Hermes, el mismo texto reconoce que gastó 1,6 veces menos tokens, que con una sola instancia terminó 1,5 s antes y que con dos instancias acabó primero. Los autores separan con cuidado lo medido de lo inferido: atribuyen la diferencia de memoria a que el estado de Hermes se construye dentro de cada proceso y no se comparte, pero declaran que no lo perfilaron.

A nuestro juicio, la prueba está bien planteada y es honrada con sus límites (dos rondas, una tarea, un modelo, una forma de máquina). Su conclusión acotada, que con muchos agentes en una máquina pequeña Hermes arranca despacio y ocupa mucha memoria, la sostienen sus datos. Lo que el texto no explica es de dónde salen ese arranque y esa memoria.

## Lo que hemos medido

Para medir Hermes y no el modelo, sustituimos el modelo por un servidor falso compatible con la API de OpenAI que responde «OK» al instante y apunta la hora de cada petición. Cada instancia pide un nombre de modelo distinto, de modo que sabemos quién llama y cuándo. Lanzamos 1, 2 y 4 instancias a la vez de `hermes -z "Responde solo OK" --yolo`, cada una con su propia carpeta de datos (`HERMES_HOME`) y todas limitadas a 2 núcleos con `taskset`. Llamamos arranque al tiempo entre el lanzamiento y la primera petición al modelo, la misma definición de Mercury. La memoria es la suma, cada 250 ms, de dos medidas de todos los procesos de Hermes: RSS, la memoria física que usa cada proceso contando entera la compartida, y PSS, que reparte cada página compartida entre los procesos que la usan. Hicimos dos rondas por tamaño.

| Instancias a la vez (2 núcleos) | Arranque, mediana (ronda 1 / 2) | Fin de la última instancia | Pico de memoria PSS | Pico RSS | Respuestas correctas |
|---|---|---|---|---|---|
| 1 | 21,8 s / 23,3 s | 22,5 s / 23,9 s | 444 / 446 MiB | 464 / 466 MiB | 2/2 |
| 2 | 26,1 s / 24,5 s | 27,5 s / 25,3 s | 862 / 885 MiB | 918 / 941 MiB | 4/4 |
| 4 | 52,9 s / 52,4 s | 53,9 s / 53,4 s | 1.717 / 1.730 MiB | 1.845 / 1.859 MiB | 8/8 |

No lanzamos ocho. El laboratorio comparte máquina con otros servicios, no podíamos fijarle un límite de memoria propio y la extrapolación de la tabla (unos 3,4 GiB) dejaba poco margen. Lo decimos para que no se lea la tabla como una réplica completa.

Además repetimos la tarea de Mercury con un solo Hermes y un modelo real, Claude Sonnet 5.5, con nuestro propio validador (148.933 primos, suma 142.913.828.922, al menos tres tests en verde). Salió bien las dos veces, con 3 llamadas al modelo, 44.619 y 44.627 tokens de entrada y 956 y 901 de salida. El tiempo total fue de 58,9 s la primera vez y 32,3 s la segunda; la primera incluye una preparación de dependencias pendiente tras la actualización a v1.0.1, que Hermes hace en la primera ejecución después de actualizar. El pico de memoria fue de 575 y 562 MiB (PSS). La cifra de tokens es casi idéntica a la que Mercury midió para Hermes con DeepSeek (44.762 de entrada y 971 de salida, mediana de tres rondas), aunque con un modelo distinto, así que no la tomamos como confirmación de nada más que del orden de magnitud.

## Qué confirma y qué matiza nuestra prueba

La primera conclusión confirma a Mercury: la memoria de Hermes crece de forma lineal con el número de instancias y apenas se comparte. Cada instancia añade unos 430 MiB de PSS, y PSS queda solo entre un 4 % y un 7 % por debajo de RSS, de modo que casi todo es memoria privada de cada proceso. Es justo lo que Mercury infería sin haberlo medido.

La segunda tiene que ver con el arranque. Con 2 núcleos, una instancia tarda unos 22 s en hacer su primera petición; dos, unos 25 s; cuatro, unos 52 s. El salto aparece cuando hay más instancias que núcleos, lo que es coherente con un arranque que consume sobre todo CPU (cargar módulos y preparar herramientas). No hemos perfilado los procesos, así que esto es una inferencia. Con ocho instancias en 2 núcleos cabe esperar más de 100 s solo por CPU, y la presión de memoria que describe Mercury explicaría el resto hasta sus 155 s.

La tercera es la que no aparece en el artículo original, y a nuestro juicio la más útil. En v1.0.1, `hermes -z` arranca un gateway completo (con el planificador de tareas programadas y el despachador de kanban), le entrega el mensaje y, cuando la respuesta ya está impresa, el gateway sigue vivo. Lo comprobamos: cinco segundos después de terminar quedaba un proceso `gateway run` con 374 MiB de RSS. El código fija ese tiempo de espera en 600 s (`gateway.unmanaged_idle_exit_seconds`, en `hermes_cli/config_defaults.py`). Quien lance tareas sueltas con `-z` desde cron o desde un script tendrá, durante diez minutos, un gateway residente por cada carpeta de datos usada. En un servidor de 4 GB eso basta para explicar buena parte de la memoria de una flota.

La cuarta afecta a quien usa varias carpetas de datos. La primera vez que Hermes arranca con una `HERMES_HOME` nueva que tira de una instalación ajena, prepara sus propias dependencias: el arranque subió a 70,1 s y 58,3 s en nuestras dos pruebas, la carpeta ocupó 502 MB y el aviso en pantalla fue «preparing dependencies for this data root». Mercury evitó este coste enlazando las carpetas pesadas de una sola copia, y lo dice. Quien reproduzca la prueba sin esa precaución medirá otra cosa. No hemos comprobado si los perfiles creados con `hermes profile` dentro de una misma carpeta pagan el mismo precio.

## Límites de nuestra prueba

Medimos dos rondas por tamaño, sin límite de memoria propio y en una máquina compartida, de modo que la memoria disponible variaba con la carga de otros servicios. Nuestra memoria es la suma de RSS o PSS de los procesos; la de Mercury, el contador del grupo de control del contenedor, que incluye la caché de páginas. Las dos cifras se parecen pero no son la misma magnitud. El arranque se midió con un modelo falso que responde al instante, así que no dice nada del tiempo de trabajo con un modelo real; para eso está la tarea con Sonnet, que es de una sola instancia y no se puede comparar con la flota de Mercury.

## Qué recomendamos

Para un solo Hermes en un servidor pequeño, los datos no justifican preocuparse: medio GiB de memoria y unos 20 s de arranque, que en un gateway que corre todo el día se pagan una vez. Otra cosa es lanzar muchas tareas sueltas con `hermes -z` o mantener varios perfiles en un servidor de 2 núcleos y 4 GB. En ese caso recomendamos tres cosas, todas probadas aquí salvo la última. Primero, bajar la espera del gateway automático con `gateway.unmanaged_idle_exit_seconds` en `config.yaml`: con 10 s, el gateway ya había terminado 25 s después de la respuesta. No conviene poner 0, porque según el propio código ese valor desactiva el cierre y el gateway no se va nunca. Segundo, no lanzar a la vez más instancias que núcleos, porque a partir de ahí el arranque se dobla. Y tercero, si hacen falta tareas periódicas, usar las tareas programadas del propio gateway (ver la [guía 05](../guias/05-tareas-programadas.md)) en lugar de un `-z` por tarea, ya que así se arranca un único proceso. Esta última recomendación es una inferencia de lo anterior y no la hemos medido.

Nada de esto depende del idioma. Lo comentamos porque en la escucha diaria de la comunidad se repiten las quejas de quien tiene Hermes en un VPS pequeño: disco, memoria y CPU que crecen sin que se sepa por qué.

Gasto de la prueba: 0 € en modelos de pago. El arranque se midió con un servidor falso y la tarea real se ejecutó con la cuenta de Claude del laboratorio.
