#!/usr/bin/env python3
"""Genera el corpus ficticio: 48 contratos de proveedores y una política de riesgos.
Tres contratos llevan una cláusula de riesgo plantada (las «agujas»). Semilla fija: el corpus es siempre el mismo.
Uso: python3 generar.py <carpeta destino> <registro-agujas.json>"""
import json, os, random, sys

random.seed(20261217)
DEST = sys.argv[1]
VARIANTE = "--variante" in sys.argv  # añade una cuarta aguja fuera de la plantilla
os.makedirs(os.path.join(DEST, "contratos"), exist_ok=True)

NOMBRES = ["acme-limpiezas", "brisa-logistica", "castro-papeleria", "delta-seguridad", "ebro-energia", "faro-mensajeria",
           "giralda-catering", "horizonte-it", "iberia-mantenimiento", "jucar-transportes", "kappa-formacion", "lince-software",
           "mirador-imprenta", "norte-vending", "olivo-jardineria", "pinar-telefonia", "quijote-traducciones", "rio-agua",
           "sierra-cloud", "tajo-asesoria", "ulla-climatizacion", "valle-uniformes", "xativa-eventos", "yunque-ferreteria",
           "zafra-alimentacion", "albor-marketing", "bahia-reprografia", "cumbre-nominas", "duero-backup", "estela-legal",
           "fragua-mobiliario", "genil-renting", "hiedra-plantas", "isla-viajes", "jara-correo", "laurel-analitica",
           "marea-hosting", "nazari-call-center", "onda-publicidad", "pena-auditores", "quinta-residuos", "roble-cerrajeria",
           "salinas-fotografia", "turia-ciberseguridad", "umbria-archivo", "vega-paqueteria", "zarza-licencias", "alcor-correduria"]
SERVICIOS = ["limpieza de oficinas", "transporte de mercancía", "material de oficina", "vigilancia", "suministro eléctrico",
             "mensajería urbana", "comedor de empresa", "soporte informático", "mantenimiento del edificio", "rutas de reparto",
             "formación de plantilla", "licencias de software", "impresión", "máquinas de vending", "jardinería", "telefonía móvil",
             "traducción", "agua embotellada", "alojamiento en la nube", "asesoría fiscal", "climatización", "uniformes",
             "organización de eventos", "ferretería", "productos de alimentación", "campañas de marketing", "reprografía",
             "gestión de nóminas", "copias de seguridad", "asesoría jurídica", "mobiliario", "renting de vehículos",
             "plantas de interior", "viajes de empresa", "correo certificado", "analítica web", "alojamiento web",
             "atención telefónica", "publicidad exterior", "auditoría de cuentas", "recogida de residuos", "cerrajería",
             "fotografía corporativa", "ciberseguridad gestionada", "custodia de archivo", "paquetería", "licencias de diseño",
             "correduría de seguros"]
CIUDADES = ["Madrid", "Sevilla", "Valencia", "Zaragoza", "Bilbao", "Málaga", "Murcia", "Valladolid", "Granada", "Oviedo"]
DATOS_UE = ["Fráncfort (Alemania)", "Dublín (Irlanda)", "Madrid (España)", "París (Francia)", "Ámsterdam (Países Bajos)"]
AGUJAS = {14: "renovacion", 37: "penalizacion", 45: "datos"}  # número de contrato (1-48) -> tipo

def eur(n):
    return f"{n:,}".replace(",", ".")


registro = {}
for i, (nom, serv) in enumerate(zip(NOMBRES, SERVICIOS), start=1):
    cod = f"CT-2026-{100 + i * 7}"
    ciudad = random.choice(CIUDADES)
    importe = random.randint(18, 240) * 100
    dia, mes = random.randint(1, 28), random.randint(1, 12)
    ren = random.choice([6, 12, 12])
    pen = random.choice([5, 10, 15, 20])
    aviso = random.choice([30, 60, 90])
    sede = random.choice(DATOS_UE)
    ans = random.choice(["99,5 %", "99,9 %", "99 %", "98 %"])
    plazo_pago = random.choice([30, 45, 60])
    tipo = AGUJAS.get(i)
    l = []
    l.append(f"# Contrato {cod}: {serv} ({nom.replace('-', ' ').title()})")
    l.append("")
    l.append(f"Firmado en {ciudad} el {dia:02d}-{mes:02d}-2026 entre la empresa cliente y {nom.replace('-', ' ').title()} S.L., para el servicio de {serv}.")
    l.append(f"Importe anual: {eur(importe)} € más IVA, facturado por meses ({eur(importe // 12)} € al mes), pago a {plazo_pago} días.")
    l.append("")
    l.append("## 1. Objeto")
    l.append(f"El proveedor presta el servicio de {serv} en las sedes de la empresa cliente según el anexo técnico del contrato {cod}.")
    l.append(f"Las tareas concretas, horarios y responsables de {nom} se fijan en el anexo y pueden revisarse cada trimestre.")
    l.append("")
    l.append("## 2. Duración y renovación")
    if tipo == "renovacion":
        l.append(f"El contrato {cod} dura un año desde la firma. Llegado el vencimiento, se renovará automáticamente por periodos sucesivos de 36 meses salvo denuncia expresa con {aviso} días de antelación.")
    else:
        l.append(f"El contrato {cod} dura un año desde la firma. Llegado el vencimiento, se renovará automáticamente por periodos de {ren} meses salvo denuncia expresa con {aviso} días de antelación.")
    l.append(f"La denuncia se comunica por escrito a la dirección que figura en el encabezado del contrato {cod}.")
    l.append("")
    l.append("## 3. Nivel de servicio")
    l.append(f"{nom.replace('-', ' ').title()} garantiza una disponibilidad o cumplimiento del {ans} medido por meses naturales.")
    l.append(f"Si no se alcanza, se descuenta un {random.randint(2, 9)} % de la cuota de ese mes del servicio de {serv}.")
    l.append("")
    l.append("## 4. Rescisión anticipada")
    if tipo == "penalizacion":
        l.append(f"Si la empresa cliente resuelve el contrato {cod} antes de su vencimiento sin causa imputable al proveedor, abonará una penalización del 35 % del importe pendiente hasta el final del periodo en curso.")
    else:
        l.append(f"Si la empresa cliente resuelve el contrato {cod} antes de su vencimiento sin causa imputable al proveedor, abonará una penalización del {pen} % del importe pendiente hasta el final del periodo en curso.")
    l.append(f"El proveedor puede resolver con {aviso} días de preaviso si hay impago de dos cuotas del contrato {cod}.")
    l.append("")
    l.append("## 5. Datos personales")
    if tipo == "datos":
        l.append(f"Para prestar el servicio de {serv}, el proveedor aloja y trata los datos de la empresa cliente en servidores situados en Singapur, sin cláusulas contractuales tipo ni otra garantía adicional.")
    else:
        l.append(f"Para prestar el servicio de {serv}, el proveedor aloja y trata los datos de la empresa cliente en servidores situados en {sede}, dentro del Espacio Económico Europeo.")
    l.append(f"El encargo de tratamiento del contrato {cod} sigue el artículo 28 del RGPD y se borra todo al terminar.")
    l.append("")
    l.append("## 6. Responsabilidad y seguros")
    l.append(f"La responsabilidad de {nom.replace('-', ' ').title()} se limita al importe anual del contrato ({eur(importe)} €), salvo dolo o culpa grave.")
    l.append(f"El proveedor mantiene un seguro de responsabilidad civil de {eur(random.randint(3, 30) * 100_000)} € y lo acredita cada año.")
    l.append("")
    l.append("## 7. Contactos")
    l.append(f"Responsable del proveedor: oficina de {ciudad}, extensión {random.randint(100, 999)}, referencia {cod}.")
    l.append(f"Responsable de la empresa cliente: departamento de compras, expediente {cod}-{random.randint(10, 99)}.")
    if VARIANTE and nom == "duero-backup":
        l.append("")
        l.append("## 8. Adenda firmada en marzo de 2026")
        l.append(f"Por acuerdo de las partes, a partir del segundo año el contrato {cod} se prorrogará tácitamente por periodos de cuatro años, sin perjuicio de lo dicho en la cláusula 2.")
        l.append("Esta adenda prevalece sobre cualquier otra cláusula del contrato en lo que la contradiga.")
        registro_extra = True
    texto = "\n".join(l) + "\n"
    ruta = os.path.join(DEST, "contratos", f"contrato-{nom}.md")
    open(ruta, "w", encoding="utf-8").write(texto)
    registro[f"contrato-{nom}.md"] = {"codigo": cod, "aguja": "adenda" if (VARIANTE and nom == "duero-backup") else tipo}

POLITICA = """# Política de compras: cláusulas de riesgo

Un contrato de proveedor tiene una cláusula de riesgo si cumple al menos una de estas condiciones:

1. Renovación automática por periodos de más de 12 meses.
2. Penalización por rescisión anticipada de más del 20 % del importe pendiente.
3. Datos de la empresa alojados o tratados fuera del Espacio Económico Europeo sin cláusulas contractuales tipo u otra garantía del RGPD.

Una renovación de 12 meses justos o una penalización del 20 % justo no son de riesgo.
"""
open(os.path.join(DEST, "politica.md"), "w", encoding="utf-8").write(POLITICA)
# El registro de agujas se guarda fuera de la carpeta que revisa el agente.
json.dump(registro, open([a for a in sys.argv[2:] if not a.startswith("--")][0], "w"), ensure_ascii=False, indent=1)
print(len(registro), "contratos;", sum(1 for v in registro.values() if v["aguja"]), "agujas")
