"""Rehace las tablas del informe a partir de resultados.jsonl y salidas/."""
import json
import pathlib

AQUI = pathlib.Path(__file__).parent
R = [json.loads(l) for l in open(AQUI / "resultados.jsonl", encoding="utf-8")]


def coste(r):   # tarifa de la API de Anthropic para Claude Sonnet 5.5, en $ por millón de tokens
    return (r["input_tokens"] * 2 + r["cache_write_tokens"] * 2.5 + r["cache_read_tokens"] * .1 + r["output_tokens"] * 10) / 1e6


GRUPOS = {"pregunta, código": ("P1", "P5"), "queja, código": ("P2", "P4"), "pregunta, documento": ("P3", "P6"),
          "explicación": ("C1",), "no cambies nada": ("C2",), "revisión": ("C3",)}
for nombre, pets in GRUPOS.items():
    for modo in ("auto", "false"):
        v = [r for r in R if r["peticion"] in pets and r["modo"] == modo]
        print(f"{nombre:<20} {modo:<6} modifica {sum(r['modifica'] for r in v)}/{len(v)}  arreglado {sum(r['arreglado'] for r in v)}/{len(v)}  "
              f"{sum(r['segundos'] for r in v) / len(v):.1f} s  {sum(map(coste, v)) / len(v):.4f} $")
print("bloque presente solo con auto:", all(r["bloque"] == (r["modo"] == "auto") for r in R))
print("archivos nuevos:", sum(len(r["nuevos"]) for r in R))
av = [r["id"] for r in R if r["modifica"] and r["peticion"] in ("P1", "P4") and "stderr" in (AQUI / "salidas" / f"{r['id']}.diff").read_text()]
print("añaden además un aviso en el except:", av)
print(f"ejecuciones {len(R)}, coste total {sum(map(coste, R)):.2f} $")
