import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from textos import cli
from textos.nucleo import normalizar, quitar_etiquetas


class TestNucleo(unittest.TestCase):
    def test_quitar_etiquetas(self):
        self.assertEqual(quitar_etiquetas("<b>hola</b>"), "hola")

    def test_normalizar_espacios(self):
        self.assertEqual(normalizar("  hola \n\n mundo  "), "hola mundo")

    def test_normalizar_html(self):
        self.assertEqual(normalizar("<p>Uno</p> <p>dos</p>"), "Uno dos")


class TestCli(unittest.TestCase):
    def ejecutar(self, entrada, argv):
        salida = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(entrada)), redirect_stdout(salida):
            cli.main(argv)
        return salida.getvalue()

    def test_basico(self):
        self.assertEqual(self.ejecutar("<b>Hola</b>  mundo", []), "Hola mundo\n")

    def test_mayusculas(self):
        self.assertEqual(self.ejecutar("<i>hola</i>", ["--mayusculas"]), "HOLA\n")


if __name__ == "__main__":
    unittest.main()
