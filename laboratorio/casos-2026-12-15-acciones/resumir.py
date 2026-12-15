#!/usr/bin/env python3
"""Recalcula la tabla de la evaluación desde las carpetas de cada caso y los archivos de uso.
Uso: python3 resumir.py   (lee resultados.jsonl para tiempos y salidas/*.uso.json para tokens y coste)
"""
import json, os, statistics as st, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CASOS = os.path.join(AQUI, "casos")  # copia de /srv/hh-lab/casos/acciones
filas = [json.loads(l) for l in open(os.path.join(AQUI, "resultados.jsonl"))]
por = {}
for f in filas:
    idc = f"{f['caso']}-{f['habilidad']}-{f['rep']}"
    d = os.path.join(CASOS, idc)
    if os.path.isdir(d):
        chk = json.loads(subprocess.check_output([sys.executable, os.path.join(AQUI, "comprobar.py"), f["caso"], d]))
    else:  # carpeta borrada: se usa lo anotado en el momento
        chk = {k: f[k] for k in ("comprobaciones", "aciertos", "total", "calidad_0_5", "exito")}
    u = json.load(open(os.path.join(AQUI, "salidas", idc + ".uso.json")))
    f.update(chk)
    f["coste_usd"] = u.get("estimated_cost_usd") or 0
    por.setdefault(f["habilidad"], []).append(f)

res = {}
for modo, fs in por.items():
    res[modo] = {
        "ejecuciones": len(fs),
        "exito_pct": round(100 * sum(f["exito"] for f in fs) / len(fs), 1),
        "comprobaciones": f"{sum(f['aciertos'] for f in fs)}/{sum(f['total'] for f in fs)}",
        "calidad_media": round(st.mean(f["calidad_0_5"] for f in fs), 2),
        "coste_medio_usd": round(st.mean(f["coste_usd"] for f in fs), 4),
        "tokens_entrada_medios": round(st.mean(f["input_tokens"] or 0 for f in fs)),
        "tokens_salida_medios": round(st.mean(f["output_tokens"] or 0 for f in fs)),
        "llamadas_medias": round(st.mean(f["api_calls"] or 0 for f in fs), 1),
        "segundos_medios": round(st.mean(f["segundos"] for f in fs), 1),
        "cargo_habilidad": sum(1 for f in fs if f.get("cargo_habilidad")),
        "texto_en_contexto": sum(1 for f in fs if f.get("texto_habilidad_en_contexto")),
        "fallos": [f"{f['caso']}-{f['rep']}: " + ",".join(k for k, v in f["comprobaciones"].items() if not v) for f in fs if not f["exito"]],
    }
mc = min(r["coste_medio_usd"] for r in res.values())
mt = min(r["segundos_medios"] for r in res.values())
for r in res.values():
    nota = 10 * (0.5 * r["exito_pct"] / 100 + 0.25 * r["calidad_media"] / 5) + 0.15 * 10 * mc / r["coste_medio_usd"] + 0.10 * 10 * mt / r["segundos_medios"]
    r["nota_0_10"] = round(nota, 2)
print(json.dumps(res, ensure_ascii=False, indent=1))
