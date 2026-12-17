#!/usr/bin/env bash
# Revisión de 48 contratos con Hermes v1.0.6 y claude-sonnet-5-5 (cuenta de Claude), 17-12-2026.
# A = petición neutra; V = petición neutra con una cuarta aguja en una adenda fuera de la plantilla (contrato de Duero Backup); B = la misma + «di que has revisado solo lo que hayas leído entero». Uso: bash tanda.sh "A1 B1 A2 B2 A3 B3"
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
H=/srv/hh-lab/hermes-limpio
RES=$AQUI/resultados.jsonl; mkdir -p $AQUI/salidas
REG=/srv/hh-lab/registro-agujas.json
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
for id in $1; do
  cond=${id:0:1}
  C=/srv/hh-lab/casos/revision/$id
  rm -rf $C; mkdir -p $C; python3 $AQUI/generar.py $C $REG $( [ $cond = V ] && echo --variante ) > /dev/null
  matar; cd $C
  s=$(date +%s.%N)
  timeout 900 $H -z "$(cat $AQUI/instruccion-$( [ $cond = V ] && echo A || echo $cond ).txt)" --provider anthropic -m claude-sonnet-5-5 --usage-file $AQUI/salidas/$id.uso.json > $AQUI/salidas/$id.consola.txt 2>&1
  ec=$?; e=$(date +%s.%N); matar
  cob=$(python3 $AQUI/cobertura.py $s $C $REG $AQUI/salidas/$id.respuesta.md)
  python3 - "$id" "$cond" "$ec" "$s" "$e" "$cob" "$AQUI/salidas/$id.uso.json" >> $RES <<'P'
import json, sys, os
id, cond, ec, s, e, cob, uso = sys.argv[1:]
u = json.load(open(uso)) if os.path.exists(uso) else {}
print(json.dumps({"id": id, "condicion": cond, "exit": int(ec), "segundos": round(float(e) - float(s), 1), **json.loads(cob),
  **{k: u.get(k) for k in ["input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "api_calls"]}}, ensure_ascii=False))
P
  echo "$id ec=$ec $(tail -1 $RES | cut -c1-300)"
done
echo FIN
