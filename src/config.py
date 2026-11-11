"""Configuración central del proyecto.

Todos los parámetros ajustables están aquí, fuera del resto del código,
para poder cambiarlos sin tocar la lógica (lo pide la rúbrica).
"""

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# --- Almacenamiento ---
# Por defecto, los datos reales van a data/historial/ (no se sube a git).
# Para la demo se puede apuntar a otra base de datos con la variable DIARIO_DB.
DB_PATH = Path(os.environ.get("DIARIO_DB", RAIZ / "data" / "historial" / "diario.db"))

# --- Baseline personal ---
N_CALIBRACION = 5          # sesiones necesarias antes de empezar a comparar
VENTANA_BASELINE = 14      # la media se calcula con las últimas N sesiones válidas
UMBRAL_PCT = 15.0          # una medida "destaca" si se aleja más de este % de tu media...
UMBRAL_Z = 1.5             # ...y además está a más de 1,5 desviaciones de lo habitual
SUELO_STD_PCT = 5.0        # desviación mínima (% de la media) para no exagerar con pocas sesiones

# --- Transcripción (Whisper local) ---
WHISPER_MODEL = "small"      # "tiny" / "base" si el portátil va lento, "medium" si va sobrado
WHISPER_LANGUAGE = "es"
WHISPER_DEVICE = "cpu"       # en Mac sin GPU NVIDIA, "cpu"
WHISPER_COMPUTE = "int8"     # cuantización: menos memoria y más rápido en CPU

# --- Audio ---
SAMPLE_RATE = 16000          # frecuencia a la que se carga todo el audio

# --- Prosodia ---
PITCH_FMIN = 65.0            # tono mínimo esperado de voz humana (Hz)
PITCH_FMAX = 400.0           # tono máximo esperado (Hz)
SILENCE_TOP_DB = 30          # dB por debajo del pico que se consideran silencio
MIN_PAUSE_S = 0.25           # un silencio más corto que esto no cuenta como pausa
