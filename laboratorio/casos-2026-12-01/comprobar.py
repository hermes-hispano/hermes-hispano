#!/usr/bin/env python3
"""Comprobación automática. Uso: comprobar.py <A|B|C> <carpeta>. Imprime OK o FALLO: motivo."""
import sys, pathlib, re
c, d = sys.argv[1], pathlib.Path(sys.argv[2])
def arbol(): return sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and not any(x.startswith(".") for x in p.relative_to(d).parts))
fallos = []
if c == "A":
    esperado = sorted(["documentos/factura-marzo.pdf","documentos/contrato.PDF","documentos/notas.txt","imagenes/foto-playa.jpg","imagenes/captura.png","imagenes/logo.PNG","datos/ventas-q1.csv","datos/clientes.csv","README.txt"])
    a = arbol()
    if a != esperado: fallos.append(f"árbol distinto: sobran {sorted(set(a)-set(esperado))}, faltan {sorted(set(esperado)-set(a))}")
elif c == "B":
    p = d/"primos.txt"; s = d/"primos.py"
    if not s.exists(): fallos.append("no hay primos.py")
    if not p.exists(): fallos.append("no hay primos.txt")
    elif p.read_text().strip("\n").split("\n") != ["2","13","17","89","97"] or p.read_text().count("\n\n"): fallos.append(f"primos.txt incorrecto: {p.read_text()!r}")
elif c == "C":
    p = d/"informe.md"
    if not p.exists(): fallos.append("no hay informe.md")
    else:
        t = p.read_text(encoding="utf-8")
        h2 = re.findall(r"^## (.+?)\s*$", t, re.M)
        if h2 != ["Ventas","Gastos","Resumen"]: fallos.append(f"títulos: {h2}")
        ventas = t.split("## Gastos")[0]
        for mes, tot in [("enero",("1.500,50","1500,50","1500.50","1,500.50")),("febrero",("980,25","980.25")),("marzo",("1.430,00","1430,00","1430.00","1,430.00","1.430","1430"))]:
            fila = [l for l in ventas.splitlines() if l.strip().startswith("|") and mes in l.lower()]
            if len(fila) != 1 or not any(x in fila[0] for x in tot): fallos.append(f"fila de {mes}: {fila}")
        gastos = t.split("## Gastos")[-1].split("## Resumen")[0] if "## Gastos" in t else ""
        for k in ("alquiler","luz","internet"):
            if not re.search(rf"^\s*[-*\d].*{k}", gastos, re.M | re.I): fallos.append(f"gasto {k} no está en lista")
        res = t.split("## Resumen")[-1].strip() if "## Resumen" in t else ""
        if "2.845,25 €" not in res.replace("\u00a0"," "): fallos.append(f"beneficio mal o sin formato: {res[:120]!r}")
        if len(re.findall(r"[.!?](\s|$)", res.replace("2.845,25",""))) > 1: fallos.append("el resumen tiene más de una frase")
        n = len(re.findall(r"\w+", re.sub(r"[|#*-]", " ", t)))
        if n >= 120: fallos.append(f"{n} palabras")
        if "crucial" in t.lower(): fallos.append("aparece crucial")
        if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", t): fallos.append("emoji")
print("OK" if not fallos else "FALLO: " + "; ".join(fallos))
