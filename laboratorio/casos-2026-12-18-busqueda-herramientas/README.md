# Búsqueda de herramientas con 106 herramientas MCP (18-12-2026)

Datos del artículo [Hermes frente a un bucle mínimo en ORGWorld](../../articulos/2026-12-18-orgworld-busqueda-herramientas.md).

- Hermes v1.0.7 (commit 364f6582025d), instalador oficial. Linux en contenedor (kernel 6.8).
- `servidor_mcp.py`: servidor MCP por stdio con 106 herramientas inventadas repartidas en 9 sistemas de empresa (correo, chat, CRM, documentos, hojas, incidencias, calendario, personal y contabilidad). No hacen nada: responden `REGISTRO_CREADO id=42` y apuntan la llamada. El número 106 es el de ORGWorld; los nombres y descripciones son nuestros.
- `modelo.py`: modelo falso compatible con OpenAI con guion fijo. Si ve `crm_create_record` en la lista, la llama; si solo ve los puentes, busca con `tool_search` y la llama con `tool_call`. Apunta de cada petición cuántas herramientas recibe, los bytes de sus definiciones y los de la petición entera. Un tercer argumento opcional cambia las consultas de búsqueda.
- `ejecutar.py MODO RONDA`: una ejecución de `hermes -z` contra el modelo falso. Modos: `on` (configuración por defecto, sin tocar `tools.tool_search`), `off` (`enabled: "off"`) y `nolist` (búsqueda activa con `listing: "off"`).
- `ejecutar_real.py RONDA [on|nolist]`: lo mismo con `claude-sonnet-5-5` (cuenta de Claude del laboratorio) y la petición en español. Lee de `state.db` las llamadas a herramientas que hizo el modelo.
- `salidas/`: `modelo.jsonl` (cada petición al modelo falso; la primera de cada ejecución lleva las definiciones completas), `resumen.json`, `ejecuciones.txt`, `modelo-es.jsonl` (consultas en español), `real.jsonl` y `real-*.uso.json` (tokens y coste estimado de las ejecuciones con Claude).

## Resultados (3 rondas por modo, idénticas byte a byte)

| Modo | Herramientas en la petición | De ellas MCP | Bytes de definiciones | Bytes 1.ª petición | Peticiones | Bytes en total | Registro creado |
|---|---|---|---|---|---|---|---|
| on (por defecto) | 18 | 0 | 40.049 | 46.831 | 3 | 144.939 | 3/3 |
| off | 127 | 106 | 102.410 | 105.639 | 2 | 211.953 | 3/3 |
| nolist | 18 | 0 | 30.071 | 36.877 | 3 | 115.077 | 3/3 |

- Con la búsqueda activa, la descripción de `tool_search` lleva el catálogo de las 112 herramientas ocultas (106 MCP y 6 propias, entre ellas `todo_list`): 10.973 bytes. Sin catálogo, 899.
- El resultado de `tool_search` da nombre, descripción y parámetros obligatorios, pero no el esquema completo (para eso está `tool_describe`).
- La herramienta encontrada no se añade a la lista: las 3 peticiones llevan las mismas 18.
- Consultas en español (`modelo-es.jsonl`): «crear registro en el CRM», «dar de alta cliente Acme» y «registro» no encuentran nada («No match. Do not rephrase.»). El buscador usa el lematizador inglés de Snowball y exige cubrir al menos el 34 % del peso de los términos (`tools/tool_search_catalog.py`).
- Claude Sonnet 5.5 con la petición en español (4 ejecuciones): con catálogo (on ×2) no llama a `tool_search` y va directo a `tool_describe` con el nombre exacto; sin catálogo (nolist ×2) busca en inglés («CRM create company record»). Las 4 crean el registro. Tres de las cuatro buscan antes un manual (dos en Drive y una con `tool_search` «handbook») porque nuestras descripciones dicen «úsala como diga el procedimiento del manual»: es un efecto de nuestro texto; la cuarta consulta antes `manage_connections`. La ejecución nolist r1 no vale para contar llamadas MCP (el servidor de la ejecución anterior seguía vivo); sus llamadas del modelo sí valen.
- Coste de las 4 ejecuciones con Claude: ≈0,16 $ a precio de API (estimado por Hermes), pagado con la cuenta de Claude.

Para repetirlo: `python3 modelo.py 18011 salidas/modelo.jsonl` en otra terminal y `python3 ejecutar.py on 1`, `off 1`, `nolist 1`. Cambia en los scripts la ruta `/srv/hh-lab/` por la de tu instalación. `ejecutar_real.py` toca el config.yaml principal del laboratorio y lo restaura al acabar: guarda la copia fuera de la carpeta de datos, porque una copia `config.yaml.antes-busqueda` guardada junto al original desapareció durante una ejecución (no hemos buscado qué la borra).
