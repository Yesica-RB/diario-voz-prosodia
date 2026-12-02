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

# --- Sesión ---
# Las preguntas ancla son SIEMPRE las mismas: así la prosodia de cada día
# se mide en condiciones parecidas y la comparación con la media es justa.
PREGUNTAS_ANCLA = [
    "¿Qué es lo que más te ha ocupado hoy?",
    "¿Cómo te gustaría que fuera mañana?",
]
# Ruleta de la nota libre: aquí SÍ pueden variar, porque la nota libre
# no se usa para medir la voz (solo se guarda el texto).
PREGUNTAS_RULETA = [
    "¿Qué ha sido lo mejor de hoy?",
    "¿Hay algo que te ronde la cabeza?",
    "¿Con quién has hablado hoy?",
    "¿Qué te ha hecho reír últimamente?",
    "¿Qué agradeces de hoy?",
    "¿Qué te gustaría recordar de este día?",
    "¿Algo que hayas aprendido hoy?",
    "¿Cómo has dormido esta noche?",
    "¿Qué canción describiría tu día?",
    "¿Hay algo que te gustaría haber dicho y no dijiste?",
]

# --- Validación del audio (¿es fiable esta grabación?) ---
MIN_VOZ_S = 5.0            # segundos mínimos de voz real
MAX_SILENCIO = 0.60        # si más del 60 % es silencio, no es fiable
MAX_PROB_SIN_VOZ = 0.60    # si Whisper cree que no hay voz con esta probabilidad o más
MAX_SATURACION = 0.01      # si más del 1 % de las muestras están saturadas (clipping)
MIN_SNR_DB = 15.0          # si la voz no supera al fondo en 15 dB, hay ruido o música (ver experimento 1)
MAX_INTENTOS = 2           # tras 2 audios no válidos, se guarda solo el texto

# --- Baseline personal ---
N_CALIBRACION = 5          # sesiones necesarias antes de empezar a comparar
VENTANA_BASELINE = 14      # la referencia se calcula con las últimas N sesiones válidas
# Cómo se calcula tu referencia:
#   "robusta" → mediana y dispersión robusta (MAD), dando más peso a los días
#               recientes. Un día raro no la arrastra y se adapta si tu voz cambia.
#   "media"   → media y desviación típica clásicas, todos los días pesan igual.
BASELINE_METODO = "robusta"
VIDA_MEDIA_SESIONES = 7    # (solo "robusta") una sesión de hace 7 días pesa la mitad que la de hoy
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
MIN_PAUSE_S = 0.25           # un silencio más corto que esto no cuenta como pausa

# Detección de voz (qué partes del audio son voz y cuáles pausas):
#   "silero"  → red neuronal ya entrenada (incluida en faster-whisper). Robusta
#               a música y ruido de fondo. Es la opción por defecto.
#   "energia" → por volumen (librosa). Más simple, pero con música de fondo
#               confunde la música con voz y deja de ver las pausas.
VAD_METODO = "silero"
SILERO_UMBRAL = 0.5          # probabilidad de voz a partir de la cual un fragmento es voz
SILENCE_TOP_DB = 30          # (solo "energia") dB por debajo del pico que son silencio
