"""BM25 en español: el fragmento que contiene la frase queda primero."""

import unittest

from rag16.bm25 import BM25


class PruebaBM25(unittest.TestCase):
    def test_la_frase_queda_primera(self):
        documentos = [
            "el clima de mañana será soleado en la cordillera y no hay datos",
            "el consentimiento del titular es requisito para tratar datos personales",
            "los sensores del vehículo miden la velocidad en la ruta",
        ]
        puntajes = BM25(documentos).puntajes("consentimiento del titular para datos personales")
        self.assertEqual(puntajes.index(max(puntajes)), 1)


if __name__ == "__main__":
    unittest.main()
