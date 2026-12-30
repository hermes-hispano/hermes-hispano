El servidor de la gestoría es Debian 13 con 8 GB de RAM; se entra como usuario «gestor» y no hay acceso root por SSH.
§
Las copias se guardan cada noche en /mnt/copias/gestoria y se conservan 30 días; la de los domingos se lleva a un disco externo.
§
El panel interno escucha en el puerto 8095 y se reinicia con «systemctl --user restart panel».
§
Convención de nombres para facturas: AAAA-MM-DD_cliente_numero.pdf, en minúsculas y sin acentos.
§
El correo saliente pasa por el servidor smtp.gestoria.example, puerto 587; nunca se envía desde el servidor directamente.
§
La base de datos de clientes es PostgreSQL 17, base «clientes»; las consultas de lectura usan el usuario «lector».
§
Los informes trimestrales se generan en /srv/informes y se entregan en PDF, nunca en Word.
§
La impresora de recepción se llama RECEP-2 y solo acepta A4 a doble cara.
§
El 14-10-2026 se terminó de migrar la web antigua; no queda nada pendiente de esa migración.
§
El 02-11-2026 se probó un lector de tiques con foto y se descartó porque fallaba con tiques arrugados.
§
La carpeta /srv/temporal se vacía sola los lunes a las 06:00; no guardar ahí nada que deba durar.
§
Los modelos 303 y 111 se revisan siempre con Marta antes de presentarlos; ella tiene la última palabra.
§
El certificado digital de la gestoría caduca el 18-03-2027 y se renueva desde el equipo de Marta.
§
Los clientes de Huelva se atienden los martes; las citas se apuntan en el calendario «Huelva», no en el general.
§
El convertidor de extractos bancarios está en /opt/extractos/convertir.py y necesita el archivo en formato CSV con punto y coma.
§
Para probar cambios en el panel se usa la copia de /srv/panel-pruebas, puerto 8096, antes de tocar el de producción.
§
Las nóminas se cierran el día 25 de cada mes; si cae en fin de semana, el viernes anterior.
§
El teléfono de la centralita es de pruebas (555 010 203); no aparece en los documentos que se envían a clientes.
§
Marta trabaja de lunes a jueves; los viernes la sustituye Andrés, que no firma modelos.
§
El 20-11-2026 se cambió el tóner de RECEP-2; no hay que hacer nada más.
