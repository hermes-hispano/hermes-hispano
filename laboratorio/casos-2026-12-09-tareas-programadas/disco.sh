#!/usr/bin/env bash
# Avisa solo si el disco pasa del umbral; sin salida = sin aviso
uso=$(df -P / | awk 'NR==2{gsub("%","",$5); print $5}')
umbral=${UMBRAL:-1}
[ "$uso" -ge "$umbral" ] && echo "Disco al ${uso} % (umbral ${umbral} %)"
exit 0
