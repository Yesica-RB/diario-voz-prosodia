"""Experimento 2 · ¿Qué modelo de Whisper usar? Errores frente a tiempo.

Transcribe tus grabaciones del texto fijo con varios tamaños de Whisper y mide:
  - WER (Word Error Rate): % de palabras mal transcritas respecto al texto real,
  - tiempo de transcripción y factor de tiempo real (tiempo / duración del audio).

Uso:  python experimentos/comparar_whisper.py
La primera vez descarga cada modelo (tiny ~75 MB, base ~150 MB, small ~500 MB).
Salida: experimentos/resultados/whisper.csv
"""

import time

import pandas as pd
import soundfile as sf
from faster_whisper import WhisperModel

from comun import RESULTADOS, TEXTO_LECTURA, muestras, wer  # noqa: E402
from src import config  # noqa: E402

MODELOS = ["tiny", "base", "small"]


def main() -> None:
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    rutas = muestras()
    filas = []
    for nombre in MODELOS:
        print(f"Cargando {nombre}…")
        modelo = WhisperModel(nombre, device=config.WHISPER_DEVICE,
                              compute_type=config.WHISPER_COMPUTE)
        modelo.transcribe(str(rutas[0]), language="es")  # calentamiento: no se mide
        for ruta in rutas:
            duracion = sf.info(str(ruta)).duration
            inicio = time.perf_counter()
            segmentos, _ = modelo.transcribe(str(ruta), language=config.WHISPER_LANGUAGE,
                                             vad_filter=True)
            texto = " ".join(s.text for s in segmentos)
            segundos = time.perf_counter() - inicio
            filas.append({"modelo": nombre, "muestra": ruta.name, "wer_pct": wer(TEXTO_LECTURA, texto) * 100,
                          "segundos": segundos, "tiempo_real": segundos / duracion})

    df = pd.DataFrame(filas)
    tabla = df.groupby("modelo", sort=False)[["wer_pct", "segundos", "tiempo_real"]].mean().round(2)
    tabla.columns = ["WER medio (%)", "Tiempo medio (s)", "× tiempo real"]
    tabla.to_csv(RESULTADOS / "whisper.csv")
    df.to_csv(RESULTADOS / "whisper_detalle.csv", index=False)
    print("\n", tabla.to_string())
    print("\n× tiempo real < 1 significa que transcribe más rápido de lo que dura el audio.")


if __name__ == "__main__":
    main()
