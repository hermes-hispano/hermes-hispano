#!/usr/bin/env bash
# Crea una copia limpia de un caso en $2. Uso: preparar.sh <A|B|C> <carpeta>
set -e
C=$1; D=$2; rm -rf "$D"; mkdir -p "$D"; cd "$D"
case $C in
A) for f in factura-marzo.pdf contrato.PDF foto-playa.jpg captura.png logo.PNG ventas-q1.csv clientes.csv notas.txt README.txt; do echo "contenido de $f" > "$f"; done ;;
B) printf '17\n4\n2\n97\n17\n1\n0\n89\n100\n-7\n13\n2\n91\n' > numeros.txt ;;
C) printf 'mes,importe\nenero,1200.50\nfebrero,980.25\nmarzo,1430.00\nenero,300.00\n' > ventas.csv
   printf 'concepto,importe\nalquiler,900.00\nluz,120.40\ninternet,45.10\n' > gastos.csv ;;
esac
