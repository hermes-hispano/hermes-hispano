#!/usr/bin/env bash
# Evaluación de document-to-action-items, 15-12-2026: 5 tareas x 2 repeticiones x (con, sin) = 20 ejecuciones.
# Modelo de referencia: claude-sonnet-5-5 (cuenta de Claude). Uso: bash correr.sh [rep inicial] [rep final]
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
H=/srv/hh-lab/hermes-limpio
CFG=/srv/hh-lab/home/.hermes/config.yaml
RES=$AQUI/resultados.jsonl; mkdir -p $AQUI/salidas
INSTR=$(cat $AQUI/instruccion.txt)
matar() { python3 - <<'P'
import os, signal
for p in os.listdir('/proc'):
    if p.isdigit() and int(p) != os.getpid():
        try:
            if os.readlink(f'/proc/{p}/exe').startswith('/srv/hh-lab/'):
                os.kill(int(p), signal.SIGKILL)
        except Exception:
            pass
P
}
habilidad() { python3 - "$1" "$CFG" <<'P'
import sys, yaml
modo, c = sys.argv[1], sys.argv[2]
cfg = yaml.safe_load(open(c)); s = cfg.get('skills') or {}
s['disabled'] = ['document-to-action-items'] if modo == 'sin' else []
cfg['skills'] = s; yaml.safe_dump(cfg, open(c, 'w'), allow_unicode=True, sort_keys=False)
P
}
for rep in $(seq ${1:-1} ${2:-2}); do
for caso in T1 T2 T3 T4 T5; do
for modo in ${MODOS:-con sin}; do
  id=$caso-$modo-$rep
  D=/srv/hh-lab/casos/acciones/$id
  rm -rf $D; mkdir -p $D; cp $AQUI/docs/$caso/*.md $D/
  habilidad $modo; matar
  cd $D
  s=$(date +%s.%N)
  timeout 420 $H -z "$INSTR" --provider anthropic -m claude-sonnet-5-5 $( [ $modo = cargada ] && echo --skills document-to-action-items ) --usage-file $AQUI/salidas/$id.uso.json > $AQUI/salidas/$id.txt 2>&1
  ec=$?
  e=$(date +%s.%N)
  matar
  cargo=$(python3 $AQUI/sesion.py $s)
  cp $D/acciones.json $AQUI/salidas/$id.acciones.json 2>/dev/null
  chk=$(python3 $AQUI/comprobar.py $caso $D)
  python3 - "$caso" "$modo" "$rep" "$ec" "$s" "$e" "$chk" "$cargo" "$AQUI/salidas/$id.uso.json" >> $RES <<'P'
import json, sys, os
caso, modo, rep, ec, s, e, chk, cargo, uso = sys.argv[1:]
u = json.load(open(uso)) if os.path.exists(uso) else {}
print(json.dumps({"caso": caso, "habilidad": modo, "rep": int(rep), "exit": int(ec), "segundos": round(float(e) - float(s), 1),
  **json.loads(cargo), **json.loads(chk),
  **{k: u.get(k) for k in ["input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "api_calls", "completed"]}}, ensure_ascii=False))
P
  echo "$id -> $(echo $chk | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["aciertos"],"/",d["total"])') $(echo $cargo)"
done
done
done
habilidad con
echo FIN
