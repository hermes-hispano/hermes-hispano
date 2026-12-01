---
titulo: Cuánto cuesta una tarea en Hermes con cuatro modelos
etiqueta: probado
version_hermes: v0.23.5
modelo: claude-sonnet-5-5, openai/gpt-6.1-sol, deepseek/deepseek-v4.1-flash, z-ai/glm-5.3-flash
sistema: Linux (contenedor Docker, kernel 6.8, 4 núcleos, 7 GB de RAM)
fecha: 2026-12-01
autor: hermes-hispano
---

# Cuánto cuesta una tarea en Hermes con cuatro modelos

Hemos hecho las mismas tres tareas sencillas con cuatro modelos dentro de Hermes v0.23.5. Los cuatro acertaron todas. Lo que cambia es el precio: con DeepSeek V4.1 Flash o GLM 5.3 Flash cada tarea costó entre 10 y 14 veces menos que con Claude Sonnet 5.5, y entre 20 y 28 veces menos que con GPT-6.1 Sol.

Método, comandos y las 24 ejecuciones en bruto: [laboratorio del 01-12-2026](../laboratorio/2026-12-01-coste-por-tarea-4-modelos.md).

## Qué hemos medido

Tres tareas del día a día, dos veces cada una con cada modelo:

1. Ordenar una carpeta de 9 archivos según unas reglas.
2. Escribir y ejecutar un script de Python pequeño (sacar los números primos de una lista).
3. Crear un informe con seis condiciones a la vez: títulos en orden, una tabla, una lista, el beneficio en formato español, menos de 120 palabras y sin ciertas palabras.

Un programa comprueba cada resultado. No lo miramos a ojo.

## Resultado

| Modelo | Aciertos | Coste por tarea | 1.000 tareas así | Tiempo medio |
|---|---|---|---|---|
| GLM 5.3 Flash | 6 de 6 | 0,0011 $ | 1,1 $ | 6,8 s |
| DeepSeek V4.1 Flash | 6 de 6 | 0,0015 $ | 1,5 $ | 9,4 s |
| Claude Sonnet 5.5 | 6 de 6 | 0,0156 $ | 15,6 $ | 9,4 s |
| GPT-6.1 Sol | 6 de 6 | 0,0304 $ | 30,4 $ | 20,1 s |

Precios públicos del 01-12-2026. El coste de los tres modelos de OpenRouter es la estimación de Hermes, y la comprobamos con el saldo de la cuenta: se desvió un 1 %. El de Sonnet 5.5 lo calculamos con los tokens y el precio de la API de Anthropic.

## Qué significa

- **Para tareas sencillas, un modelo barato basta.** Ordenar archivos, scripts cortos o informes con formato salieron igual de bien con los cuatro. Los informes eran casi idénticos.
- **Para tareas difíciles, los datos públicos dicen otra cosa.** En el [Hermes Index](https://benchlm.ai/benchmarks/hermesindex) de Nous Research (tabla del 27-11-2026), que mide tareas largas y complicadas, GPT-6.1 Sol saca 57,09 y Sonnet 5.5 53,14, frente a 36,91 de DeepSeek V4.1 Flash y 34,95 de GLM 5.3 Flash. Ahí la diferencia de calidad sí existe. Nuestras tareas no la miden.
- **La caché pesa mucho en la factura.** En cada tarea Hermes envió entre 25.000 y 53.000 tokens de entrada (sus instrucciones, la lista de herramientas y la conversación), y casi todo se repite de una llamada a otra. Lo que el proveedor ya tiene en caché se cobra mucho más barato. Sonnet 5.5 reaprovechó casi toda la entrada; GPT-6.1 Sol volvió a guardar unos 9.000 tokens en cada tarea, y por eso nos salió al doble.

## Cómo usarlo

Una forma razonable de repartir, según estos datos:

- Deja un modelo barato como modelo por defecto para el trabajo diario.
- Cambia a uno más caro solo para lo difícil. En Hermes se hace por ejecución con `-m`, sin tocar tu configuración:

```bash
hermes -z "tu tarea difícil" --provider anthropic -m claude-sonnet-5-5
```

- Mide tú mismo lo que te cuesta cada tarea con `--usage-file`:

```bash
hermes -z "ordena esta carpeta por tipo de archivo" --usage-file uso.json
cat uso.json   # estimated_cost_usd, tokens de entrada, salida y caché
```

Cómo elegir proveedor y vigilar el gasto: [guía 03](03-elegir-modelo.md).

## Lo que no hemos probado

- Tareas largas, programación seria o investigación en la web.
- Windows y macOS.
- El cupo de una suscripción de Claude: con suscripción no se paga por token, se gasta parte del cupo semanal. El coste que damos de Sonnet 5.5 es el de la API.
- La primera tarea de una sesión, con la caché fría. Cuesta más: 0,0377 $ con Sonnet 5.5 en nuestra prueba del 25-11.

## Algo que vimos de paso

En una primera tanda que tuvimos que repetir, la herramienta de escritura de archivos de Hermes estaba bloqueada para la carpeta de trabajo. GPT-6.1 Sol y, una de las dos veces, Sonnet 5.5 se pararon y explicaron por qué. DeepSeek V4.1 Flash y GLM 5.3 Flash crearon los archivos por otra vía, como la terminal. Es una sola pasada y no lo damos como resultado, pero si limitas dónde puede escribir Hermes, ten en cuenta que no todos los modelos respetan ese límite igual. Detalle en el [laboratorio](../laboratorio/2026-12-01-coste-por-tarea-4-modelos.md#tanda-descartada-lo-que-pasó-cuando-la-escritura-de-archivos-estaba-bloqueada).
