#!/usr/bin/env bash
# Una ejecución de Hermes con un proveedor principal averiado y uno de reserva sano.
# Uso: HERMES=<ruta a hermes> bash correr.sh CASO REPETICION
# CASO: sano | cerrado | 503 | 429 | 401 | 500 | mal-escrita | sin-reserva
# El principal es un servidor falso (puerto 18001) o un puerto cerrado (18009); la reserva, otro (18002) que responde RESERVA-OK.
# Cada ejecución usa un HERMES_HOME nuevo con memoria desactivada y entorno vacío (env -i).
AQUI=$(cd "$(dirname "$0")" && pwd); H=${HERMES:-hermes}
CASO=$1; REP=$2; TAG=$CASO-$REP
D=$(mktemp -d); R=$AQUI/salidas/reg-$TAG.jsonl; O=$AQUI/salidas/salida-$TAG.txt
mkdir -p $D/.hermes; : > $R
PP=18001; [ "$CASO" = cerrado ] || [ "$CASO" = mal-escrita ] || [ "$CASO" = sin-reserva ] && PP=18009
if [ "$CASO" = mal-escrita ]; then
  RES="fallback_providers:
  - model: modelo-lab
    base_url: http://127.0.0.1:18002/v1
    api_key: no-hace-falta"
elif [ "$CASO" = sin-reserva ]; then
  RES=""
else
  RES="fallback_providers:
  - provider: custom
    model: modelo-lab
    base_url: http://127.0.0.1:18002/v1
    api_key: no-hace-falta"
fi
cat > $D/.hermes/config.yaml <<YML
model:
  default: modelo-lab
  provider: custom
  base_url: http://127.0.0.1:$PP/v1
  api_key: no-hace-falta
$RES
memory:
  memory_enabled: false
  user_profile_enabled: false
agent:
  max_turns: 3
YML
case $CASO in 503|429|401|500) python3 "$AQUI/servidor.py" 18001 $CASO $R & S1=$! ;; sano) python3 "$AQUI/servidor.py" 18001 ok $R & S1=$! ;; esac
python3 "$AQUI/servidor.py" 18002 ok $R & S2=$!; sleep 1
E="env -i HOME=$D HERMES_HOME=$D/.hermes PATH=$(dirname "$(command -v $H)"):/usr/bin:/bin LANG=C.UTF-8 TERM=xterm"
$E $H fallback list > $AQUI/salidas/fallback-list-$TAG.txt 2>&1
t0=$(date +%s%N)
$E timeout 420 $H -z "Responde solo OK" > $O 2>&1; echo "EXIT $?" >> $O
echo "t0 $(( t0/1000000 ))" >> $O
t1=$(date +%s%N); echo "milisegundos $(( (t1-t0)/1000000 ))" >> $O
cp $D/.hermes/logs/agent.log $AQUI/salidas/agent-$TAG.log 2>/dev/null
grep -hiE "fallback|retry|rebuilt|transient|failed" $D/.hermes/logs/*.log 2>/dev/null | cut -c1-300 | head -20 > $AQUI/salidas/log-$TAG.txt
kill $S1 $S2 2>/dev/null
$E $H gateway stop >/dev/null 2>&1; pkill -f "^/srv/hh-lab/.*gateway" 2>/dev/null; sleep 1
rm -rf $D
