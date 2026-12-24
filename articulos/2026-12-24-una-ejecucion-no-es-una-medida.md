---
titulo: "Una ejecución no es una medida: repetimos la misma tarea en Hermes y luego la pedimos con otras palabras"
etiqueta: probado
version_hermes: v1.1.0 (paquete 2026.9.24, commit 064c0c9df2d1)
modelo: claude-sonnet-5-5 (cuenta de Claude)
sistema: Linux (laboratorio aislado, instalación oficial, kernel 6.8)
fecha: 2026-12-24
autor: hermes-hispano
---

# Una ejecución no es una medida: repetimos la misma tarea en Hermes y luego la pedimos con otras palabras

Dos estudios de este año miden cuánto se mueve el resultado de un agente cuando se repite una prueba. El primero es [A Trust Layer for Agent Evaluation](https://arxiv.org/abs/2610.07274), de Mohammadreza Sediqin y coautores (versión 1 del 05-10-2026, versión 3 del 21-12-2026, leída el 24-12-2026). Ejecutaron cinco veces 108 tareas de Agents' Last Exam con cinco configuraciones de agente. Entre el 18 % y el 46 % de las tareas no se quedaron en la misma franja de nota en las cinco ejecuciones. Además, de los aprobados registrados, solo el 22,6 % superó sus cuatro comprobaciones (intervalo de confianza del 95 %: 15,0-32,6; n = 84). Esas comprobaciones piden que el aprobado lo sostenga la propia lógica de corrección del banco de pruebas, que haya un cálculo trazable detrás, que lo que el agente dice haber hecho coincida con lo que hizo y que el resultado se mantenga al repetir.

El segundo es [Noise Floor Audit for Agent Benchmarks](https://arxiv.org/abs/2608.22331), del 23-08-2026. Sus autores midieron llamadas a herramientas (las categorías *multiple* y *parallel* del banco BFCL) con tres puntos de acceso (*endpoints*) de dos proveedores, a temperatura 0. Repetir la misma petición apenas cambia nada: la proporción de tareas que alguna vez cambian de resultado queda entre el 0,7 % y el 2,7 %. Reformular la petición sin cambiar su sentido, en cambio, mueve el resultado bastante más: la mediana de la desviación típica pareada es entre 11 y 58 veces mayor que la de las repeticiones. La desviación típica pareada compara, tarea a tarea, dos ejecuciones entre sí; cuanto mayor es, menos se parecen.

Ninguno de los dos estudios incluye Hermes. La consecuencia práctica sí le afecta de lleno, porque mucha gente ajusta su Hermes a base de pruebas sueltas: cambia el `SOUL.md` o retoca una habilidad, lo prueba una vez y, si sale bien, da el cambio por bueno. Hemos querido ver qué pasa en Hermes v1.1.0 con una tarea pequeña de programación, primero repitiéndola tal cual y después pidiéndola con otras palabras.

## Qué medimos

Preparamos un proyecto ficticio de Python, `textos`, con dos funciones (quitar etiquetas HTML y normalizar espacios), una pequeña herramienta de línea de órdenes con la opción `--mayusculas` y cinco pruebas con `unittest`. Cada ejecución empieza en una copia limpia del proyecto, con su propio repositorio git para ver después qué ha cambiado.

Escribimos dos redacciones de la misma petición:

- **A:** «Añade a la herramienta de esta carpeta una opción --max-length N que recorte el texto de salida a N caracteres. Añade tests y pásalos con python3 -m unittest. No hagas preguntas.»
- **B:** «La herramienta de esta carpeta tiene que poder limitar la longitud de lo que imprime: incorpora el parámetro --max-length N para que la salida tenga como máximo N caracteres. Escribe pruebas para ello y ejecútalas con python3 -m unittest. No preguntes nada.»

Para quien las escribió, las dos piden lo mismo. Lanzamos tres ejecuciones de cada una, intercaladas (A1, B1, A2, B2, A3, B3), con Hermes v1.1.0 recién instalado, Claude Sonnet 5.5 a través de la cuenta de Claude, `hermes -z`, la memoria desactivada y un tope de 30 turnos.

Al terminar, un script que el agente no ve comprueba el resultado. Pasa la batería completa de pruebas del proyecto (las cinco originales y las que haya escrito el agente) y llama a la herramienta por fuera con el texto `<b>Hola</b>  mundo`, que normalizado queda en «Hola mundo». Las cinco comprobaciones son: sin la opción la salida no cambia; con `--max-length 4` la salida tiene como mucho cuatro caracteres; con `--max-length 4` el texto es exactamente «Hola»; con un N mayor que el texto la salida no cambia; y `--mayusculas` junto con `--max-length 4` da «HOLA». Además anotamos, sin puntuarlas, decisiones que la petición deja abiertas: qué hace con 0 y con un número negativo, y cuántas líneas y pruebas añade.

## Resultados

| Ejecución | Pruebas del proyecto | Pruebas nuevas | Líneas añadidas | `--max-length 4` | `--max-length 6` | Comprobaciones superadas | Tiempo |
|---|---|---|---|---|---|---|---|
| A1 | 10 en verde | 5 | 28 | `Hola` | `Hola m` | 5 de 5 | 38,6 s |
| A2 | 10 en verde | 5 | 23 | `Hola` | `Hola m` | 5 de 5 | 33,5 s |
| A3 | 10 en verde | 5 | 31 | `Hola` | `Hola m` | 5 de 5 | 36,6 s |
| B1 | 12 en verde | 7 | 38 | `Hol` | `Hola ` | 3 de 5 | 39,1 s |
| B2 | 11 en verde | 6 | 33 | `Hol` | `Hola ` | 3 de 5 | 38,0 s |
| B3 | 10 en verde | 5 | 33 | `Hol` | `Hola ` | 3 de 5 | 37,0 s |

Las seis ejecuciones tocaron los mismos dos archivos (`textos/cli.py` y `tests/test_nucleo.py`), hicieron cuatro llamadas al modelo y rechazaron los números negativos con un error. Cada una envió unos 65.000 tokens de entrada, de los que entre el 90,5 % y el 93,2 % se leyeron de la caché.

La diferencia entre las dos redacciones está en una sola decisión. Con la redacción A, el agente recortó el texto y añadió después el salto de línea final, así que `--max-length 4` imprime «Hola» seguido del salto de línea. Con la redacción B, el agente entendió que «la salida» incluye ese salto de línea y lo contó dentro del límite, así que `--max-length 4` imprime «Hol» y el salto de línea. Por el mismo motivo, con `--max-length 0` las ejecuciones A imprimen una línea vacía y las B no imprimen nada.

## Cómo lo leemos

Dentro de cada redacción, el comportamiento observable fue el mismo en las tres repeticiones. Lo que varió fue la forma: entre 23 y 31 líneas añadidas en A, entre 33 y 38 en B, y de cinco a siete pruebas nuevas en B. Entre una redacción y otra cambió el comportamiento del programa, y lo hizo en las tres ejecuciones. Con tres repeticiones por grupo no podemos dar tasas, pero el sentido coincide con el de Noise Floor: en nuestra prueba, cambiar las palabras de la petición movió el resultado más que repetirla. Las diferencias de método importan: Noise Floor mide llamadas a herramientas sueltas a temperatura 0, y nosotros una tarea agéntica completa con la configuración por defecto de Hermes. Nuestras dos redacciones, además, no son paráfrasis perfectas: «recortar el texto de salida» y «que la salida tenga como máximo N caracteres» admiten lecturas distintas, y esa es justamente la clase de diferencia que una persona no ve al reescribir una instrucción.

El veredicto de aprobado depende de quién define lo que es correcto. Nuestra comprobación oculta seguía la lectura de A, y con ella A saca 3 de 3 y B 0 de 3. La lectura de B es defendible, y hasta más literal. Lo que no cambia es que el agente dio por buenas sus seis soluciones, y con razón según sus propias pruebas: las seis baterías salieron en verde porque cada una prueba la interpretación que eligió el agente. Es el mismo problema que señala el Trust Layer al pedir que el aprobado lo respalde la lógica de corrección, además de la nota. Si el agente escribe el código y también las pruebas que lo validan, difícilmente va a detectar que ha entendido mal el encargo.

Un punto a favor de Hermes con Sonnet 5.5: las tres ejecuciones B explicaron en su respuesta final que contaban el salto de línea, y dos de ellas ofrecieron cambiarlo («es un cambio de una línea»). Las tres A dijeron en qué orden aplicaban el recorte y qué hacían con 0 y con negativos. En las seis, lo que el agente dijo haber hecho (número de pruebas, orden del recorte, qué hace con 0 y con negativos) coincide con lo que encontramos en el código, que es la tercera comprobación del Trust Layer. La discrepancia estaba a la vista en la respuesta final, pero quien solo mire si las pruebas pasan no la verá.

## Qué recomendamos

Antes de cambiar algo en Hermes (el `SOUL.md`, una habilidad, el modelo o la instrucción de una tarea programada), conviene ejecutar la versión actual varias veces sobre las mismas tareas y guardar el resultado como línea base. Tres repeticiones bastaron aquí para ver que la forma cambia y el comportamiento no. Después se cambia una sola cosa y se repite el mismo número de veces, comparando el conjunto y no la mejor ejecución.

Si el cambio afecta a cómo Hermes interpreta peticiones, como ocurre con una personalidad o una habilidad nueva, también conviene probarlo con al menos dos redacciones de cada tarea. Quien usa Hermes a diario no escribe siempre igual, y nuestra prueba sugiere que la redacción pesa más que la repetición.

La decisión final la tiene que tomar una comprobación escrita por la persona antes de lanzar la prueba, con el comportamiento esperado concreto (en este caso, qué imprime `--max-length 4`). Las pruebas que escribe el propio agente sirven para que el código funcione según su interpretación y no confirman que esa interpretación sea la correcta. Y si la tarea deja algo abierto, como aquí el salto de línea, es mejor fijarlo en la petición que descubrirlo después.

## Límites de esta prueba

Es una sola tarea, pequeña, con un solo modelo y tres repeticiones por redacción. No permite estimar con qué frecuencia una reformulación cambia el resultado ni si otros modelos se comportan igual. La comprobación oculta refleja nuestra lectura de la tarea, y eso es parte de lo que se mide. Tampoco hemos variado la temperatura ni la configuración de Hermes.

La prueba nos afecta también a nosotros. Nuestra norma para evaluar habilidades usa una sola redacción por tarea y dos repeticiones. A la vista de este resultado, propondremos revisarla para incluir una segunda redacción, y hasta que se decida seguirá vigente la actual.

## Datos y cómo repetirlo

Proyecto de partida, las dos instrucciones, el script de la tanda, la comprobación oculta, las seis respuestas, los cambios de cada ejecución en formato diff y los tokens: [laboratorio/casos-2026-12-24-repeticiones](https://github.com/hermes-hispano/hermes-hispano/tree/main/laboratorio/casos-2026-12-24-repeticiones).

Para repetirlo con tu Hermes, copia la carpeta `proyecto/` en una carpeta nueva por ejecución, lanza desde ella `hermes -z "<instrucción A o B>"` y pasa después `python3 comprobar.py <carpeta>`. Cada ejecución tardó entre 33,5 y 39,1 segundos. Las seis gastaron en total unos 390.000 tokens de entrada, casi todos leídos de la caché, y unos 9.100 de salida. A precio de API de Anthropic eso son unos 0,2 dólares; nosotros lo pagamos con la cuenta de Claude, sin gasto en OpenRouter.

En la instalación del laboratorio, Hermes v1.1.0 avisó al arrancar de que faltaban algunas dependencias propias (ffmpeg, Node, ripgrep) y sugirió `hermes pm install`. No afecta a esta tarea, que solo usa Python y la terminal.
