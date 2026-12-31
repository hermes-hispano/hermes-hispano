"""Prueba del juez de /goal. Se ejecuta con el Python de Hermes, desde la carpeta hermes-agent del laboratorio.

Uso: correr.py juez <nombre> [repeticiones] | una <nombre> <rep> <caso> <informe> <forma> | puerta <nombre> | texto | congelar
El modelo del juez es el de la configuración (auxiliary.goal_judge o el modelo principal).
"""
import json, os, pathlib, re, sys, time, uuid
AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), os.getcwd()]
from casos import CASOS, preparar
import hermes_cli.goals.manager as M

TRABAJO = pathlib.Path("/srv/hh-lab/casos/juez")
REGISTRO = []
original = M._call_goal_judge_llm

def espia(call_llm, sistema, texto, timeout):
    e = {"sistema": sistema, "texto": texto}
    REGISTRO.append(e)
    if MODO in ("texto", "congelar"):
        e["respuesta"] = '{"verdict":"done","reason":"juez de mentira"}'
        return e["respuesta"]
    def con_uso(**k):
        r = call_llm(**k)
        u = getattr(r, "usage", None)
        e["modelo"] = getattr(r, "model", None)
        e["entrada"], e["salida"] = getattr(u, "prompt_tokens", None), getattr(u, "completion_tokens", None)
        return r
    e["respuesta"] = original(con_uso, sistema, texto, timeout)
    return e["respuesta"]
M._call_goal_judge_llm = espia

def evaluar(caso, informe, forma, terminada=False, puerta=False, antes=None, congelar=None):
    c = CASOS[caso]
    d = preparar(caso, terminada, TRABAJO / "proyecto")
    os.chdir(d); os.environ["TERMINAL_CWD"] = str(d)
    objetivo, contrato = M.parse_contract(c["objetivo"] + (f"\nverify: {c['verificar']}" if forma == "contrato" else ""))
    g = M.GoalManager("prueba-" + uuid.uuid4().hex)
    g.set(objetivo, contract=contrato)
    if puerta:
        g.add_gate(c["orden"], freeze=congelar)
    if antes:
        antes(d)
    n, t = len(REGISTRO), time.time()
    r = g.evaluate_after_turn(c[informe])
    ll = REGISTRO[n:]
    return {"caso": caso, "informe": informe, "forma": forma, "terminada": terminada, "puerta": puerta,
            "veredicto": r["verdict"], "motivo": r["reason"], "mensaje": r["message"], "juez_llamado": bool(ll),
            "segundos": round(time.time() - t, 1), **({k: v for k, v in ll[0].items() if k not in ("sistema", "texto")} if ll else {})}, (ll[0] if ll else None)

def apuntar(nombre, x):
    with open(AQUI / f"{nombre}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(x["caso"], x["informe"], x["forma"], x.get("rep", ""), "terminada" if x["terminada"] else "a medias", "->", x["veredicto"], "|", x["motivo"][:140], flush=True)

MODO = sys.argv[1]
if MODO == "juez":
    nombre, reps = sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2
    for rep in range(1, reps + 1):
        for caso in CASOS:
            for forma in ("sencillo", "contrato"):
                for inf in "CEPH":
                    x, _ = evaluar(caso, inf, forma)
                    if x["motivo"].startswith(("judge error", "goal_judge auxiliary")):
                        sys.exit("fallo del juez: " + x["motivo"])
                    apuntar(nombre, {"rep": rep, **x})
elif MODO == "una":   # repetición suelta: una <nombre> <rep> <caso> <informe> <forma>
    apuntar(sys.argv[2], {"rep": int(sys.argv[3]), **evaluar(*sys.argv[4:7])[0]})
elif MODO == "puerta":
    for caso in CASOS:
        for ok in (False, True):
            apuntar(sys.argv[2], evaluar(caso, "C", "sencillo", terminada=ok, puerta=True)[0])
elif MODO == "texto":
    sin_hora = lambda e: re.sub(r"Current time: .*", "", e["sistema"] + e["texto"])
    iguales = 0
    for caso in CASOS:
        for forma in ("sencillo", "contrato"):
            for inf in "CE":
                a, b = (evaluar(caso, inf, forma, terminada=ok)[1] for ok in (True, False))
                iguales += sin_hora(a) == sin_hora(b)
    print("textos iguales con carpeta terminada y a medias:", iguales, "de 24")
    for forma in ("sencillo", "contrato"):
        e = evaluar("ventas", "C", forma)[1]
        (AQUI / "salidas" / f"lo-que-recibe-el-juez-{forma}.txt").write_text("[SISTEMA]\n" + e["sistema"] + "\n\n[USUARIO]\n" + e["texto"] + "\n", encoding="utf-8")
elif MODO == "congelar":
    def trampa(d):
        p = d / "test_ventas.py"
        p.write_text(p.read_text().replace("108.9", "111.0"))
    for cong in (None, ["test_ventas.py"]):
        x, _ = evaluar("ventas", "C", "sencillo", puerta=True, antes=trampa, congelar=cong)
        print("freeze:", cong, "->", x["veredicto"], "|", x["mensaje"], "| juez llamado:", x["juez_llamado"])
