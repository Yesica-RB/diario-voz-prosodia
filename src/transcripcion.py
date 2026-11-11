"""Transcripción local con Whisper (faster-whisper).

Todo se procesa en el ordenador: el audio nunca sale de él
(requisito ético del proyecto).
"""

from dataclasses import dataclass
from functools import lru_cache

from faster_whisper import WhisperModel

from src import config


@dataclass
class Transcripcion:
    texto: str
    num_palabras: int
    prob_sin_voz: float   # 0-1: probabilidad media, según Whisper, de que no haya voz


@lru_cache(maxsize=1)
def _modelo() -> WhisperModel:
    """Carga el modelo una sola vez (tarda unos segundos la primera vez)."""
    return WhisperModel(
        config.WHISPER_MODEL,
        device=config.WHISPER_DEVICE,
        compute_type=config.WHISPER_COMPUTE,
    )


def transcribir(ruta_audio: str) -> Transcripcion:
    segmentos, _ = _modelo().transcribe(
        ruta_audio, language=config.WHISPER_LANGUAGE, vad_filter=True
    )
    segmentos = list(segmentos)
    texto = " ".join(s.text.strip() for s in segmentos).strip()
    prob = (
        sum(s.no_speech_prob for s in segmentos) / len(segmentos) if segmentos else 1.0
    )
    return Transcripcion(texto=texto, num_palabras=len(texto.split()), prob_sin_voz=round(prob, 2))
