"""Pasa las pruebas de HumanEval al texto final de cada forma de continuar.
Criterio favorable: vale si alguna lectura razonable del texto (entero sin vallas, o cualquier
bloque suelto) supera las pruebas. Ejecuta código generado como usuario nobody, con 10 s y 1 GB de tope. No corta la red (unshare -n
no está permitido en nuestro servidor): por eso rechaza antes todo import fuera de una lista corta
y las llamadas a open, exec, eval, compile o __import__.
Uso: python3 evaluar.py > resultados.jsonl"""
import ast, json, re, subprocess, sys
P = {p["task_id"].split("/")[1]: p for p in map(json.loads, open("problemas.jsonl"))}

def lecturas(t):
    t = t.strip("\n")
    yield "\n".join(l for l in t.split("\n") if not l.strip().startswith("```"))
    yield t.replace("```python", "").replace("```", "")
    yield from re.findall(r"```(?:python)?\n(.*?)(?:```|\Z)", t, re.S)

PERMITIDOS = {"typing", "re", "math", "heapq", "collections", "itertools", "functools", "datetime", "string", "calendar", "bisect", "copy"}

def peligroso(c):
    """Motivo por el que no se ejecuta, o cadena vacía. Lanza SyntaxError si no compila."""
    for n in ast.walk(ast.parse(c)):
        mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
        if any(m.split(".")[0] not in PERMITIDOS for m in mods): return f"import no permitido: {mods}"
        if isinstance(n, ast.Name) and n.id in {"open", "exec", "eval", "compile", "__import__", "globals", "getattr"}: return "llamada no permitida: " + n.id
        if isinstance(n, ast.Attribute) and n.attr.startswith("__"): return "atributo no permitido: " + n.attr
    return ""

def pasa(t, p):
    error = ""
    for c in lecturas(t):
        prog = "from typing import *\n" + c + "\n" + p["test"] + f"\ncheck({p['entry_point']})\nprint('BIEN')\n"
        try:
            motivo = peligroso(c)
            if motivo: error = error or motivo; continue
            r = subprocess.run(["prlimit", "--as=1073741824", "setpriv", "--reuid=65534", "--regid=65534", "--clear-groups", "timeout", "10",
                "python3", "-I", "-"], input=prog, capture_output=True, text=True, cwd="/", env={"PATH": "/usr/bin:/bin"})
            if r.stdout.strip().endswith("BIEN"): return True, ""
            error = error or (r.stderr.strip().split("\n") or [""])[-1][:120]
        except Exception as e: error = error or f"{type(e).__name__}: {e}"[:120]
    return False, error

def une_112(a, b):  # la regla de v1.1.2: salto de línea si no hay espacio a ningún lado
    return a + ("\n" if a and b and not a[-1].isspace() and not b[0].isspace() else "") + b

pet, cont, her = {}, {}, {}
for d in map(json.loads, open("peticiones.jsonl")): pet.setdefault(d["id"], []).append(d)
for d in map(json.loads, open("continuaciones.jsonl")): cont[d["id"]] = d
for e in ("mistral", "llama", "qwen"):
    for d in map(json.loads, open(f"hermes-{e}.jsonl")): her[d["id"]] = d["salida"]
for i, ds in sorted(pet.items()):
    p = P[i.split("-")[1]]
    cortada = ds[0]["fin"] == "length"
    f = {"id": i, "cortada": cortada, "peticiones": len(ds)}
    textos = {"hermes_1.1.2": her[i], "sin_corte": cont[i]["sin_corte"]["texto"]}
    if cortada and len(ds) == 2 and not ds[1]["herramienta"]:
        a, b = ds[0]["texto"], ds[1]["texto"]
        textos["union_literal"] = a + b
        f["salto_insertado"] = une_112(a, b) != a + b
        f["reproduce_1.1.2"] = une_112(a, b).strip() == her[i].strip()
        f["costura"] = [a[-40:], b[:60]]
    if "abierto" in cont[i]:
        f["fin_abierto"] = cont[i]["abierto"]["fin"]
        textos["abierto"] = ds[0]["texto"] + cont[i]["abierto"]["texto"]
        f["costura_abierta"] = cont[i]["abierto"]["texto"][:60]
    for k, t in textos.items(): f[k], f["error_" + k] = pasa(t, p)
    print(json.dumps(f, ensure_ascii=False))
