"""Piezas compartidas por los experimentos de evaluación."""

import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.append(str(RAIZ))

MUESTRAS = RAIZ / "data" / "experimentos"      # tus grabaciones (NO se suben a git)
RESULTADOS = RAIZ / "experimentos" / "resultados"  # tablas y gráficas (sí se suben)

# Texto que se lee en voz alta en cada muestra. Siempre el mismo, para que:
#  1) sepamos exactamente qué se dijo (y medir los errores de Whisper), y
#  2) las muestras sean comparables entre sí (como las preguntas ancla).
TEXTO_LECTURA = (
    "Esta mañana salí de casa un poco antes de lo habitual. "
    "El cielo estaba nublado, pero no hacía frío, así que fui caminando hasta la parada. "
    "Mientras esperaba el autobús, pensé en todo lo que tenía que hacer durante la semana: "
    "terminar un trabajo, llamar a mi familia y, si me daba tiempo, ordenar un poco la habitación. "
    "Al final el día fue tranquilo y por la noche me sentí bastante satisfecha."
)
NUM_PALABRAS = len(TEXTO_LECTURA.split())


def normalizar(texto: str) -> list[str]:
    """Minúsculas, sin signos de puntuación: para comparar palabras."""
    texto = unicodedata.normalize("NFC", texto.lower())
    return re.findall(r"[a-záéíóúñü0-9]+", texto)


def wer(referencia: str, hipotesis: str) -> float:
    """Word Error Rate: (sustituciones + borrados + inserciones) / palabras de referencia."""
    ref, hip = normalizar(referencia), normalizar(hipotesis)
    d = list(range(len(hip) + 1))
    for i, r in enumerate(ref, 1):
        anterior, d[0] = d[0], i
        for j, h in enumerate(hip, 1):
            anterior, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, anterior + (r != h))
    return d[-1] / len(ref) if ref else 0.0


def muestras() -> list[Path]:
    rutas = sorted(MUESTRAS.glob("*.wav"))
    if len(rutas) < 4:
        sys.exit(f"Necesitas al menos 4 grabaciones en {MUESTRAS} (tienes {len(rutas)}). "
                 "Grábalas con:  streamlit run experimentos/grabar_muestras.py")
    return rutas
