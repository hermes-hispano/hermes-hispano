import glob, re, sys, os
d = sys.argv[1]
f = glob.glob(os.path.join(d, "acta-2026-12-15.md"))
res = {"archivo_nombre_correcto": bool(f)}
cands = f or [p for p in glob.glob(os.path.join(d, "*.md"))]
t = open(cands[0]).read() if cands else ""
heads = re.findall(r"^## (.+)$", t, re.M)
res["apartados_exactos"] = [h.split(" (")[0].strip() for h in heads] == ["Asistentes", "Acuerdos", "Tareas", "Próxima reunión"]
res["tabla_tareas"] = bool(re.search(r"\|\s*Tarea\s*\|\s*Responsable\s*\|\s*Fecha l[ií]mite\s*\|", t))
res["fechas_DD-MM-AAAA"] = "12-01-2027" in t and "22-12-2026" in t
res["sin_asignar"] = "sin asignar" in t.lower()
res["ok"] = all(res.values())
print(res)
