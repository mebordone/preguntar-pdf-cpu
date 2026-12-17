"""BM25 corto, con stopwords en español y sin tildes. Sin datos externos."""

from __future__ import annotations

import math
import re
import unicodedata

_TOKEN = re.compile(r"[a-záéíóúüñ0-9]+", re.IGNORECASE)

# Lista cerrada, suficiente para no indexar artículos y preposiciones.
STOPWORDS = {
    "a", "al", "algo", "algunas", "algunos", "ante", "antes", "aquel", "aquella",
    "aquellas", "aquellos", "aqui", "asi", "aunque", "bajo", "bien", "cada",
    "como", "con", "contra", "cual", "cuando", "de", "del", "desde", "donde",
    "dos", "el", "ella", "ellas", "ellos", "en", "entre", "era", "es", "esa",
    "esas", "ese", "eso", "esos", "esta", "estas", "este", "esto", "estos",
    "ha", "hay", "la", "las", "le", "les", "lo", "los", "mas", "me", "mi",
    "mis", "mucho", "muy", "no", "nos", "o", "para", "pero", "poco", "por",
    "porque", "que", "se", "ser", "si", "sin", "sobre", "su", "sus", "tambien",
    "te", "tiene", "tu", "un", "una", "unas", "uno", "unos", "y", "ya",
}


def _sin_tildes(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return "".join(ch for ch in descompuesto if unicodedata.category(ch) != "Mn")


def tokenizar(texto: str) -> list[str]:
    limpio = _sin_tildes(texto)
    return [tok for tok in _TOKEN.findall(limpio) if tok not in STOPWORDS and len(tok) > 1]


class BM25:
    def __init__(self, documentos: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self._docs = [tokenizar(doc) for doc in documentos]
        self._n = len(self._docs)
        self._avg = (sum(len(doc) for doc in self._docs) / self._n) if self._n else 0.0
        self._df: dict[str, int] = {}
        for doc in self._docs:
            for termino in set(doc):
                self._df[termino] = self._df.get(termino, 0) + 1

    def puntajes(self, consulta: str) -> list[float]:
        terminos = tokenizar(consulta)
        if not self._n or not terminos:
            return [0.0] * self._n
        salida = []
        for doc in self._docs:
            cuenta: dict[str, int] = {}
            for termino in doc:
                cuenta[termino] = cuenta.get(termino, 0) + 1
            largo = len(doc) or 1
            score = 0.0
            for termino in terminos:
                if termino not in cuenta:
                    continue
                df = self._df.get(termino, 0)
                idf = math.log(1 + (self._n - df + 0.5) / (df + 0.5))
                freq = cuenta[termino]
                denom = freq + self.k1 * (1 - self.b + self.b * largo / (self._avg or 1))
                score += idf * (freq * (self.k1 + 1)) / denom
            salida.append(score)
        return salida
