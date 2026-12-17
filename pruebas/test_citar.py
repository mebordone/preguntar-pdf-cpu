"""Citas: una real, una inventada y una partida en dos líneas."""

import unittest

from rag16.citar import extraer_citas, normalizar, verificar_citas


PASAJE = {
    "n": 1,
    "archivo": "guia.pdf",
    "pagina": 4,
    "texto": "Agencia de Acceso a la Información Pública. Buenos Aires, junio de 2024.",
    "rank": 1,
}

PARTIDO = {
    "n": 2,
    "archivo": "guia.pdf",
    "pagina": 12,
    "texto": "tecnologías de procesamiento de la informa-\nción que integran modelos y algoritmos",
    "rank": 4,
}


class PruebaCitas(unittest.TestCase):
    def test_cita_real(self):
        respuesta = 'Se cita en "Buenos Aires, junio de 2024" (pasaje 1).'
        verificacion = verificar_citas(respuesta, [PASAJE])
        self.assertTrue(verificacion["citas"][0]["ok"])
        self.assertEqual(verificacion["citas"][0]["pagina"], 4)

    def test_cita_inventada(self):
        respuesta = 'El texto dice "el modelo recomendado es de dos mil millones" (pasaje 1).'
        verificacion = verificar_citas(respuesta, [PASAJE])
        self.assertFalse(verificacion["citas"][0]["ok"])

    def test_cita_partida_en_dos_lineas(self):
        self.assertIn("información", normalizar(PARTIDO["texto"]))
        respuesta = 'La UNESCO habla de "tecnologías de procesamiento de la información que integran modelos" (pasaje 2).'
        verificacion = verificar_citas(respuesta, [PARTIDO])
        self.assertTrue(verificacion["citas"][0]["ok"])
        self.assertEqual(verificacion["citas"][0]["rank"], 4)

    def test_sin_citas(self):
        verificacion = verificar_citas("No está en tus documentos.", [PASAJE])
        self.assertEqual(verificacion["resumen"], "sin citas verificables")
        self.assertEqual(extraer_citas('Dijo "hola" y nada más.'), [])


if __name__ == "__main__":
    unittest.main()
