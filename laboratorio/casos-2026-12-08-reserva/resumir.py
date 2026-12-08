# Resume cada ejecución: respuesta, código de salida, peticiones al principal y a la reserva,
# segundos desde el arranque de hermes -z hasta la primera petición a la reserva, y tiempo total.
import json, glob, os, re
AQUI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(AQUI, "salidas")
filas = []
for o in sorted(glob.glob(f"{S}/salida-*.txt")):
    tag = os.path.basename(o)[7:-4]; txt = open(o).read()
    if "milisegundos" not in txt: continue
    t0 = int(re.search(r"^t0 (\d+)", txt, re.M).group(1)) / 1000
    ms = int(re.search(r"milisegundos (\d+)", txt).group(1))
    ex = re.search(r"EXIT (\d+)", txt).group(1)
    resp = txt.split("EXIT")[0].strip().splitlines()
    reg = [json.loads(l) for l in open(f"{S}/reg-{tag}.jsonl")] if os.path.exists(f"{S}/reg-{tag}.jsonl") else []
    post_p = [r for r in reg if r["puerto"] == 18001 and r["metodo"] == "POST"]
    post_r = [r for r in reg if r["puerto"] == 18002 and r["metodo"] == "POST"]
    primera_p = min((r["t"] for r in post_p), default=None)
    primera_r = min((r["t"] for r in post_r), default=None)
    lst = open(f"{S}/fallback-list-{tag}.txt").read()
    cadena = "1 entrada" if "Fallback chain (1 entry)" in lst else ("ninguna" if "No fallback" in lst else "?")
    import datetime
    def ts(linea):
        return datetime.datetime.strptime(linea[:23], "%Y-%m-%d %H:%M:%S,%f").timestamp()
    lg = [l for l in open(f"{S}/agent-{tag}.log", errors="replace")] if os.path.exists(f"{S}/agent-{tag}.log") else []
    err = [ts(l) for l in lg if re.match(r"\d{4}-", l) and ("failed before delivery" in l or "API call failed" in l)]
    act = [ts(l) for l in lg if "Fallback activated" in l]
    log_fallo_a_reserva = round(act[0] - err[0], 1) if (err and act) else None
    filas.append(dict(log_fallo_a_reserva=log_fallo_a_reserva, caso=tag, salida=ex, respuesta=(resp[-1][:90] if resp else ""), post_principal=len(post_p),
        post_reserva=len(post_r), s_hasta_reserva=round(primera_r - t0, 1) if primera_r else None,
        s_principal_a_reserva=round(primera_r - primera_p, 1) if (primera_r and primera_p) else None,
        s_total=round(ms / 1000, 1), fallback_list=cadena))
for f in filas: print(json.dumps(f, ensure_ascii=False))
json.dump(filas, open(os.path.join(AQUI, "resultados.json"), "w"), ensure_ascii=False, indent=1)
