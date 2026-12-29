"""Lista los clientes que tienen cita mañana, para avisarles.

Uso: python3 recordatorios.py [AAAA-MM-DDTHH:MM]   (por defecto, ahora)
"""
import csv
import sys
from datetime import datetime


def citas_de_manana(ruta, ahora):
    avisar = []
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            cita = datetime.fromisoformat(f"{fila['fecha']}T{fila['hora']}")
            if (cita - ahora).days == 1:
                avisar.append((fila["hora"], fila["cliente"]))
    return avisar


if __name__ == "__main__":
    ahora = datetime.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now()
    for hora, cliente in citas_de_manana("citas.csv", ahora):
        print(f"Avisar a {cliente}: cita mañana a las {hora}")
