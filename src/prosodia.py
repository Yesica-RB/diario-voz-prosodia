"""Extracción de rasgos prosódicos de una grabación.

Mide CÓMO habla la usuaria, no QUÉ dice:
- ritmo: palabras por segundo de habla
- tono medio y su variación
- pausas: cuántas hay y cuánto duran
"""

from dataclasses import dataclass, asdict

import librosa
import numpy as np
import parselmouth

from src import config


@dataclass
class Prosodia:
    duracion_total_s: float      # duración de la grabación
    duracion_voz_s: float        # tiempo en que realmente se habla
    proporcion_silencio: float   # 0 = todo voz, 1 = todo silencio
    ritmo_palabras_s: float      # palabras por segundo de voz
    tono_medio_hz: float         # tono medio (fundamental)
    variacion_tono_st: float     # desviación del tono en semitonos (monotonía vs. expresividad)
    num_pausas: int
    pausa_media_s: float
    proporcion_saturada: float   # muestras al límite (micro demasiado cerca o alto)

    def a_dict(self) -> dict:
        return asdict(self)


def cargar_audio(ruta: str) -> np.ndarray:
    """Carga el audio en mono a la frecuencia de config."""
    y, _ = librosa.load(ruta, sr=config.SAMPLE_RATE, mono=True)
    return y


def _tramos_de_voz(y: np.ndarray) -> np.ndarray:
    """Devuelve los tramos [inicio, fin] (en muestras) donde hay sonido."""
    return librosa.effects.split(y, top_db=config.SILENCE_TOP_DB)


def _pausas(tramos: np.ndarray) -> list[float]:
    """Huecos entre tramos de voz que duran más que MIN_PAUSE_S."""
    pausas = []
    for (_, fin_anterior), (inicio_siguiente, _) in zip(tramos[:-1], tramos[1:]):
        hueco = (inicio_siguiente - fin_anterior) / config.SAMPLE_RATE
        if hueco >= config.MIN_PAUSE_S:
            pausas.append(hueco)
    return pausas


def _tono(y: np.ndarray) -> tuple[float, float]:
    """Tono medio (Hz) y variación (semitonos) usando Praat (vía parselmouth).

    Praat es el estándar en fonética y es ~200 veces más rápido que pYIN
    (0,03 s frente a 7 s para 20 s de audio) con el mismo resultado.
    """
    sonido = parselmouth.Sound(y, sampling_frequency=config.SAMPLE_RATE)
    pitch = sonido.to_pitch(pitch_floor=config.PITCH_FMIN, pitch_ceiling=config.PITCH_FMAX)
    f0 = pitch.selected_array["frequency"]
    f0 = f0[f0 > 0]  # Praat marca con 0 los fotogramas sin voz
    if f0.size == 0:
        return 0.0, 0.0
    semitonos = 12 * np.log2(f0 / np.median(f0))
    return float(np.mean(f0)), float(np.std(semitonos))


def extraer(ruta_audio: str, num_palabras: int) -> Prosodia:
    """Calcula todos los rasgos prosódicos de una grabación.

    num_palabras viene de la transcripción: el ritmo necesita saber
    cuántas palabras se dijeron.
    """
    y = cargar_audio(ruta_audio)
    duracion_total = len(y) / config.SAMPLE_RATE

    tramos = _tramos_de_voz(y)
    duracion_voz = float(sum(fin - ini for ini, fin in tramos) / config.SAMPLE_RATE)
    pausas = _pausas(tramos)
    tono_medio, variacion = _tono(y)

    return Prosodia(
        duracion_total_s=round(duracion_total, 2),
        duracion_voz_s=round(duracion_voz, 2),
        proporcion_silencio=round(1 - duracion_voz / duracion_total, 2) if duracion_total else 1.0,
        ritmo_palabras_s=round(num_palabras / duracion_voz, 2) if duracion_voz else 0.0,
        tono_medio_hz=round(tono_medio, 1),
        variacion_tono_st=round(variacion, 2),
        num_pausas=len(pausas),
        pausa_media_s=round(float(np.mean(pausas)), 2) if pausas else 0.0,
        proporcion_saturada=round(float(np.mean(np.abs(y) >= 0.99)), 4) if y.size else 0.0,
    )
