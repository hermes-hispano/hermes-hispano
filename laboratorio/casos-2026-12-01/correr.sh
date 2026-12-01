#!/usr/bin/env bash
# Tanda 01-12-2026: 4 modelos x 3 casos x 2 repeticiones.
# Uso: LAB=<carpeta de casos> HERMES=<ruta al comando hermes> bash correr.sh
# Deja resultados.jsonl y salidas/ en esta carpeta.
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
LAB=${LAB:-/tmp/hh-casos}; H=${HERMES:-hermes}
RES=$AQUI/resultados.jsonl; mkdir -p "$AQUI/salidas" "$LAB"
MODELOS=("anthropic claude-sonnet-5-5" "openrouter openai/gpt-6.1-sol" "openrouter deepseek/deepseek-v4.1-flash" "openrouter z-ai/glm-5.3-flash")
for rep in 1 2; do
for caso in A B C; do
  INSTR=$(grep "^$caso|" "$AQUI/instrucciones.txt" | cut -d'|' -f2-)
  for m in "${MODELOS[@]}"; do
    set -- $m; prov=$1; mod=$2; tag=$(echo $mod | tr / _)
    D=$LAB/$caso-$tag-$rep
    bash "$AQUI/preparar.sh" $caso "$D"
    cd "$D"
    s=$(date +%s.%N)
    timeout 300 $H -z "$INSTR" --provider $prov -m $mod --usage-file "$AQUI/salidas/$caso-$tag-$rep.uso.json" > "$AQUI/salidas/$caso-$tag-$rep.txt" 2>&1
    ec=$?
    e=$(date +%s.%N)
    chk=$(python3 "$AQUI/comprobar.py" $caso "$D")
    arbol=$(cd "$D" && find . -type f -not -path '*/.*' | sort | tr '\n' ' ')
    python3 - "$caso" "$mod" "$rep" "$ec" "$s" "$e" "$chk" "$arbol" "$AQUI/salidas/$caso-$tag-$rep.uso.json" >> "$RES" <<'P'
import json, sys, os
caso, mod, rep, ec, s, e, chk, arbol, uso = sys.argv[1:]
u = json.load(open(uso)) if os.path.exists(uso) else {}
print(json.dumps({"caso": caso, "modelo": mod, "rep": int(rep), "exit": int(ec), "segundos": round(float(e) - float(s), 1),
  "comprobacion": chk, "archivos": arbol.strip(),
  **{k: u.get(k) for k in ["estimated_cost_usd", "cost_status", "input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens", "api_calls", "completed"]}}, ensure_ascii=False))
P
    echo "$caso $mod $rep -> $chk"
  done
done
done
