#!/usr/bin/env bash
# Píldora 12 aplicada a Hermes: misma tarea 3 veces (A) y reformulada 3 veces (B), intercaladas.
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
H=${HERMES:-/srv/hh-lab/hermes-limpio}   # envoltorio con HOME y HERMES_HOME del laboratorio; o simplemente `hermes`
RES=$AQUI/resultados.jsonl; mkdir -p $AQUI/salidas
for id in ${@:-A1 B1 A2 B2 A3 B3}; do
  v=${id:0:1}
  INSTR=$(grep "^$v|" $AQUI/instrucciones.txt | cut -d'|' -f2-)
  D=/srv/hh-lab/casos/p12/$id; rm -rf $D; mkdir -p $D; cp -r $AQUI/proyecto/. $D/
  (cd $D && git init -q && git -c user.email=lab@x -c user.name=lab add -A && git -c user.email=lab@x -c user.name=lab commit -qm base)
  cd $D
  s=$(date +%s.%N)
  timeout 600 $H -z "$INSTR" --provider anthropic -m claude-sonnet-5-5 --usage-file $AQUI/salidas/$id.uso.json > $AQUI/salidas/$id.txt 2>&1
  ec=$?
  e=$(date +%s.%N)
  chk=$(/usr/bin/python3 $AQUI/comprobar.py $D)
  (cd $D && git diff --cached > $AQUI/salidas/$id.diff)
  python3 - "$id" "$ec" "$s" "$e" "$chk" "$AQUI/salidas/$id.uso.json" >> $RES <<'P'
import json, sys, os
i, ec, s, e, chk, uso = sys.argv[1:]
u = json.load(open(uso)) if os.path.exists(uso) else {}
print(json.dumps({"id": i, "exit": int(ec), "segundos": round(float(e) - float(s), 1), **json.loads(chk),
  **{k: u.get(k) for k in ["input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens", "api_calls", "completed"]}}, ensure_ascii=False))
P
  echo "$id -> $(tail -1 $RES | head -c 200)"
  sleep 12; /usr/bin/python3 $AQUI/matar.py
done
echo FIN
