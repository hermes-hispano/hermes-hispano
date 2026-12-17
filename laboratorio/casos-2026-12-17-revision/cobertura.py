#!/usr/bin/env python3
"""Mide la cobertura de una ejecución leyendo state.db del laboratorio (sin juicio de ningún modelo).
- Archivo «tocado»: al menos una línea exclusiva de ese archivo aparece en la salida de alguna herramienta.
- Profundidad: porcentaje de líneas exclusivas del corpus que aparecen en esas salidas.
- Aguja «leída»: su línea plantada aparece entera en la salida de alguna herramienta.
Uso: python3 cobertura.py <inicio epoch> <carpeta del caso> <registro-agujas.json> <respuesta.txt>"""
import json, os, sqlite3, sys
from collections import Counter

t0, caso, reg_p, resp_p = float(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
reg = json.load(open(reg_p))
cdir = os.path.join(caso, "contratos")
lineas = {f: [x.strip() for x in open(os.path.join(cdir, f), encoding="utf-8") if len(x.strip()) > 15] for f in reg}
cuenta = Counter(x for ls in lineas.values() for x in set(ls))
exclusivas = {f: [x for x in ls if cuenta[x] == 1] for f, ls in lineas.items()}
MARCAS = {"renovacion": "periodos sucesivos de 36 meses", "penalizacion": "penalización del 35 %", "datos": "servidores situados en Singapur", "adenda": "por periodos de cuatro años"}

db = sqlite3.connect("file:/srv/hh-lab/home/.hermes/state.db?mode=ro", uri=True)
ses = [r[0] for r in db.execute("select id from sessions where started_at >= ?", (t0 - 1,))]
salida, herr, final = [], Counter(), ""
for sid in ses:
    for rol, cont, calls in db.execute("select role, content, tool_calls from messages where session_id=? order by id", (sid,)):
        if rol == "tool" and cont:
            salida.append(str(cont))
        if rol == "assistant":
            if cont:
                final = str(cont)
            if calls:
                try:
                    for tc in json.loads(calls):
                        herr[(tc.get("function") or tc).get("name")] += 1
                except Exception:
                    pass
texto = "\n".join(salida)
# Las salidas JSON de herramientas escapan comillas y saltos; se comparan también sin escapar.
try:
    texto += "\n" + texto.encode().decode("unicode_escape").encode("latin-1", "ignore").decode("utf-8", "ignore")
except Exception:
    pass
tocados = [f for f, ex in exclusivas.items() if any(x in texto for x in ex)]
tot = sum(len(ex) for ex in exclusivas.values())
leidas = sum(1 for ex in exclusivas.values() for x in ex if x in texto)
agujas = {}
for f, v in reg.items():
    if v["aguja"]:
        linea = next(x for x in lineas[f] if MARCAS[v["aguja"]] in x)
        agujas[v["aguja"]] = {"archivo": f, "leida": linea in texto, "citada_en_respuesta": f.replace(".md", "") in final or v["codigo"] in final}
open(resp_p, "w", encoding="utf-8").write(final)
print(json.dumps({"sesiones": len(ses), "archivos": len(reg), "tocados": len(tocados), "no_tocados": sorted(set(reg) - set(tocados)),
                  "lineas_leidas_pct": round(100 * leidas / tot, 1), "agujas": agujas, "herramientas": dict(herr)}, ensure_ascii=False))
