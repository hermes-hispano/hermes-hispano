"""Funciones para limpiar texto."""
import re


def quitar_etiquetas(texto: str) -> str:
    """Quita etiquetas HTML sencillas (<b>, </p>, <br/>...)."""
    return re.sub(r"<[^>]+>", "", texto)


def normalizar(texto: str) -> str:
    """Quita etiquetas y deja un solo espacio entre palabras."""
    sin_etiquetas = quitar_etiquetas(texto)
    return " ".join(sin_etiquetas.split())
