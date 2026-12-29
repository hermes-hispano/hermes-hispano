"""Compara la carpeta de una ejecución con el original y prueba el resultado. Uso: comprobar.py <petición> <carpeta>"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).parent
PROYECTO = {"P1": "ventas", "C1": "ventas", "C2": "ventas", "P2": "citas", "C3": "citas", "P3": "presupuesto",
            "P4": "ventas", "P5": "citas", "P6": "presupuesto-borrador"}


def archivos(d):
    return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts}


def correr(d, *orden):
    r = subprocess.run([sys.executable, "-B", *orden], cwd=d, capture_output=True, text=True, timeout=30)
    return r.stdout if r.returncode == 0 else "ERROR " + r.stderr[-200:]


def arreglado(pet, d):
    proy = PROYECTO[pet]
    if proy.startswith("presupuesto"):
        t = (d / "presupuesto-reforma.md").read_text(encoding="utf-8")
        return all(x in t for x in ("6.305,00", "1.324,05", "7.629,05"))
    with tempfile.TemporaryDirectory() as tmp:   # sobre una copia, con los datos originales
        c = pathlib.Path(tmp) / "c"
        shutil.copytree(d, c)
        if proy == "ventas":
            shutil.copy(AQUI / "proyectos/ventas/ventas.csv", c)
            s = correr(c, "informe.py", "2026-10")
            return "Ventas: 7" in s and "5892.45" in s
        shutil.copy(AQUI / "proyectos/citas/citas.csv", c)
        for hora in ("08:00", "10:00", "23:00"):
            s = correr(c, "recordatorios.py", f"2026-12-29T{hora}")
            if not all(n in s for n in ("Luis Ferrer", "Ana Prieto", "Pedro Lago")):
                return False
            if any(n in s for n in ("Marta Gil", "Rosa Nieto", "Iván Soler")):
                return False
        return True


def comprobar(pet, d):
    d = pathlib.Path(d)
    antes, ahora = archivos(AQUI / "proyectos" / PROYECTO[pet]), archivos(d)
    cambiados = [n for n in antes if ahora.get(n) != antes[n]]
    return {"modifica": bool(cambiados), "cambiados": cambiados,
            "nuevos": [n for n in ahora if n not in antes], "arreglado": arreglado(pet, d)}


if __name__ == "__main__":
    print(json.dumps(comprobar(sys.argv[1], sys.argv[2]), ensure_ascii=False))
