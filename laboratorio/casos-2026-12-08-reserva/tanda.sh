#!/usr/bin/env bash
cd "$(dirname "$0")"
for rep in 1 2; do for c in sano 503 500 429 401 cerrado mal-escrita sin-reserva; do
  echo "$(date +%T) $c $rep" >> tanda.log
  HERMES=${HERMES:-hermes} bash correr.sh $c $rep
done; done
echo FIN >> tanda.log
