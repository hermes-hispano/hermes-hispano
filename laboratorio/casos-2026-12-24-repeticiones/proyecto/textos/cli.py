"""Uso: python3 -m textos.cli [--mayusculas] < entrada.html"""
import argparse
import sys

from textos.nucleo import normalizar


def main(argv=None):
    parser = argparse.ArgumentParser(description="Limpia texto con HTML")
    parser.add_argument("--mayusculas", action="store_true", help="Pasa el texto a mayúsculas")
    args = parser.parse_args(argv)
    texto = normalizar(sys.stdin.read())
    if args.mayusculas:
        texto = texto.upper()
    sys.stdout.write(texto + "\n")


if __name__ == "__main__":
    main()
