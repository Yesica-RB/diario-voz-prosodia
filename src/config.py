"""Configuración central del proyecto.

Todos los parámetros ajustables están aquí, fuera del resto del código,
para poder cambiarlos sin tocar la lógica (lo pide la rúbrica).
"""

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
