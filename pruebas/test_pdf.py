"""PDF mínimo: avisa si no hay texto, y conserva la página al fragmentar."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from rag16.medir import performance_score
from rag16.pdf_texto import extraer_paginas, fragmentar, tiene_texto


def _pdf(texto: str | None) -> bytes:
    if texto is None:
        stream = b" "
    else:
        stream = f"BT /F1 12 Tf 72 720 Td ({texto}) Tj ET".encode("latin-1")
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    salida = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for numero, cuerpo in enumerate(objetos, start=1):
        offsets.append(len(salida))
        salida += f"{numero} 0 obj\n".encode() + cuerpo + b"\nendobj\n"
    xref = len(salida)
    salida += f"xref\n0 {len(objetos) + 1}\n".encode()
    salida += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        salida += f"{offset:010d} 00000 n \n".encode()
    salida += (
        f"trailer << /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    ).encode()
    return bytes(salida)


class PruebaPdf(unittest.TestCase):
    def test_pdf_sin_texto(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "vacio.pdf"
            path.write_bytes(_pdf(None))
            paginas = extraer_paginas(path)
            self.assertFalse(tiene_texto(paginas))

    def test_pdf_con_texto_y_pagina(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "nota.pdf"
            path.write_bytes(_pdf("consentimiento del titular"))
            paginas = extraer_paginas(path)
            self.assertTrue(tiene_texto(paginas))
            self.assertIn("consentimiento", paginas[0]["texto"])

    def test_fragmentar_conserva_la_pagina(self):
        paginas = [
            {"pagina": 4, "texto": "Buenos Aires junio de 2024 " * 5},
            {"pagina": 12, "texto": "palabra " * 400},
        ]
        fragmentos = fragmentar(paginas, "guia.pdf", tokens=80)
        self.assertGreater(len(fragmentos), 1)
        self.assertEqual(fragmentos[0]["pagina"], 4)
        self.assertTrue(any(frag["pagina"] == 12 or frag["pagina_fin"] == 12 for frag in fragmentos))

    def test_puntaje_localscore(self):
        # 10 * cbrt(100 * 10 * 1000/1000) = 100
        self.assertAlmostEqual(performance_score(100, 10, 1000), 100.0)


if __name__ == "__main__":
    unittest.main()
