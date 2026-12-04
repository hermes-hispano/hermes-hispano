#!/usr/bin/env bash
# Una ejecución de Hermes contra servidor_falso.py, que anuncia la ventana de contexto indicada.
# Uso: HERMES=<ruta al comando hermes> bash correr.sh CONTEXTO PUERTO [ollama_num_ctx]
# Cada ejecución usa un HERMES_HOME nuevo con memoria desactivada y entorno vacío (env -i).
AQUI=$(cd "$(dirname "$0")" && pwd); H=${HERMES:-hermes}
CTX=$1; P=$2; NUMCTX=$3; TAG=$CTX${NUMCTX:+-numctx}
D=$(mktemp -d); R=$AQUI/salidas/reg-$TAG.jsonl; O=$AQUI/salidas/salida-$TAG.txt
mkdir -p $D/.hermes; : > $R
cat > $D/.hermes/config.yaml <<YML
model:
  default: prueba-local
  provider: custom
  base_url: http://127.0.0.1:$P/v1
  api_key: no-hace-falta
$( [ -n "$NUMCTX" ] && echo "  ollama_num_ctx: $NUMCTX" )
memory:
  memory_enabled: false
  user_profile_enabled: false
agent:
  max_turns: 5
YML
python3 "$AQUI/servidor_falso.py" $P $CTX $R & SP=$!; sleep 1
t0=$(date +%s%N)
env -i HOME=$D HERMES_HOME=$D/.hermes PATH=$(dirname "$(command -v $H)"):/usr/bin:/bin LANG=C.UTF-8 TERM=xterm \
  timeout 120 $H -z "Responde solo OK" > $O 2>&1; echo "EXIT $?" >> $O
t1=$(date +%s%N); echo "milisegundos $(( (t1-t0)/1000000 ))" >> $O
grep -h "below the minimum" $D/.hermes/logs/errors.log 2>/dev/null | head -1 >> $O
kill $SP
# Ojo: -z deja un gateway de Hermes en segundo plano; páralo antes de la siguiente ejecución
# o la siguiente falla con «A gateway is already running».
