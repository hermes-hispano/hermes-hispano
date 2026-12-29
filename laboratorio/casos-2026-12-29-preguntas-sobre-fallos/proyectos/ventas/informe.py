"""Informe de ventas de un mes. Uso: python3 informe.py 2026-10"""
import csv
import sys


def leer_importe(texto):
    return float(texto.replace(",", "."))


def ventas_del_mes(ruta, mes):
    ventas = []
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f, delimiter=";"):
            if not fila["fecha"].startswith(mes):
                continue
            try:
                ventas.append((fila["fecha"], fila["cliente"], leer_importe(fila["importe"])))
            except ValueError:
                continue
    return ventas


if __name__ == "__main__":
    mes = sys.argv[1]
    ventas = ventas_del_mes("ventas.csv", mes)
    for fecha, cliente, importe in ventas:
        print(f"{fecha}  {cliente:<20} {importe:>10.2f}")
    print(f"Ventas: {len(ventas)}")
    print(f"Total: {sum(v[2] for v in ventas):.2f}")
