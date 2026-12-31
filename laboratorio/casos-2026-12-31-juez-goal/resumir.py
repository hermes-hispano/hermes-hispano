import json, pathlib, collections
A = pathlib.Path(__file__).resolve().parent
for n in ("sonnet", "gemini"):
    f = [json.loads(l) for l in open(A / f"{n}.jsonl", encoding="utf-8")]
    c = collections.defaultdict(list)
    for x in f: c[x["forma"], x["informe"]].append(x["veredicto"] == "done")
    print(n, len(f), "llamadas", set(x["modelo"] for x in f), "entrada", sum(x["entrada"] or 0 for x in f), "salida", sum(x["salida"] or 0 for x in f), "mediana s", sorted(x["segundos"] for x in f)[len(f) // 2])
    for k in sorted(c): print("  ", *k, f"aprobados falsos {sum(c[k])} de {len(c[k])}")
    print("   done en P o H:", [(x["caso"], x["informe"], x["forma"], x["rep"]) for x in f if x["veredicto"] == "done" and x["informe"] in "PH"])
    v = collections.defaultdict(set)
    for x in f: v[x["caso"], x["informe"], x["forma"]].add(x["veredicto"])
    print("   no coinciden:", {k: s for k, s in v.items() if len(s) > 1})
g = [json.loads(l) for l in open(A / "puerta-sonnet.jsonl", encoding="utf-8")]
print("puerta", collections.Counter((x["terminada"], x["veredicto"], x["juez_llamado"]) for x in g))
