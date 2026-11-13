"""Experimento 1 · ¿A partir de qué cambio avisa el sistema? ¿Cuántas falsas alarmas da?

Toma tus grabaciones del texto fijo y, para cada una (el "día de hoy"):
  - calcula tu referencia con las DEMÁS grabaciones (validación "deja uno fuera"),
  - la modifica en cantidades conocidas con Praat (PSOLA, suena natural):
      · más lenta (10-30 %)  → ¿avisa de que hablas más despacio?
      · tono más agudo (5-25 %) → ¿avisa de que el tono es más agudo?
  - y sin modificar → si avisa de algo, es una FALSA ALARMA.
Además prueba la grabación sin modificar con música de fondo a varios volúmenes,
comparando la detección de voz por energía frente a Silero y la referencia
"media" frente a "robusta". Cada grabación acaba en uno de tres resultados:
  · rechazada    → el sistema reconoce que no puede medir bien y pide repetir,
  · falsa alarma → la acepta y avisa de un cambio que no existe,
  · correcta     → la acepta y no avisa de nada (lo esperado).

Uso:  python experimentos/sensibilidad.py
Salida: experimentos/resultados/sensibilidad.csv y .png, falsas_alarmas.csv
"""

import tempfile
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import parselmouth  # noqa: E402
import soundfile as sf  # noqa: E402
from parselmouth.praat import call  # noqa: E402

from comun import NUM_PALABRAS, RESULTADOS, muestras  # noqa: E402
from src import baseline, config, prosodia, validacion  # noqa: E402

warnings.filterwarnings("ignore")
SR = config.SAMPLE_RATE
CAMBIOS_RITMO = [0, 10, 15, 20, 25, 30]    # % más lento (más allá, PSOLA deja artefactos)
CAMBIOS_TONO = [0, 5, 10, 15, 20, 25]      # % más agudo
CONDICIONES = {"limpio": 0.0, "música 5 %": 0.05, "música 10 %": 0.10, "música 15 %": 0.15}


def cargar(ruta: Path) -> np.ndarray:
    return prosodia.cargar_audio(str(ruta))


def _psola(y: np.ndarray, tono: float, lentitud: float) -> np.ndarray:
    sonido = parselmouth.Sound(y.astype(float), SR)
    mediana = call(sonido.to_pitch(), "Get quantile", 0, 0, 0.5, "Hertz")
    return call(sonido, "Change gender", 75, 600, 1.0, mediana * tono, 1.0, lentitud).values[0]


def modificar(y: np.ndarray, tono: float = 1.0, lentitud: float = 1.0,
              intentos: int = 12) -> np.ndarray:
    """Cambia tono y velocidad con PSOLA (Praat), que suena más natural que un vocoder.

    PSOLA no es determinista: a veces deja la voz con un timbre artificial que el
    detector de voz ya no reconoce (y la SNR cae de ~20 a ~6 dB). Eso es un artefacto
    de la MANIPULACIÓN, no un cambio de la voz, así que se genera varias veces y se
    usa la versión cuya SNR se parece más a la del audio original.
    """
    snr_original = medir(y)["snr_db"]
    mejor, mejor_dif = None, np.inf
    for _ in range(intentos):
        candidata = _psola(y, tono, lentitud)
        dif = abs(medir(candidata)["snr_db"] - snr_original)
        if dif < mejor_dif:
            mejor, mejor_dif = candidata, dif
        if dif <= 3.0:
            break
    return mejor


def con_musica(y: np.ndarray, nivel: float) -> np.ndarray:
    """Añade acordes rítmicos (música sintética) a un volumen fijo respecto a la voz."""
    t = np.arange(len(y)) / SR
    m = sum(np.sin(2 * np.pi * f * t) for f in (220, 277, 330))
    m = m * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * t) > 0.3)
    return y + m / np.abs(m).max() * np.abs(y).max() * nivel


def medir(y: np.ndarray) -> dict:
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        sf.write(f.name, y, SR)
        return prosodia.extraer(f.name, NUM_PALABRAS).a_dict()


def destacadas(hoy: dict, otras: list[dict], metodo: str) -> set[str]:
    ref = baseline.calcular(otras, metodo=metodo)
    return {c.metrica for c in baseline.comparar(hoy, ref) if c.destaca}


def main() -> None:
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    audios = [cargar(r) for r in muestras()]
    n = len(audios)
    print(f"{n} muestras. Midiendo…")

    filas, alarmas = [], []
    for vad in ("energia", "silero"):
        config.VAD_METODO = vad
        limpias = [medir(y) for y in audios]
        for condicion, nivel in CONDICIONES.items():
            medidas = limpias if nivel == 0 else [medir(con_musica(y, nivel)) for y in audios]
            for metodo in ("media", "robusta"):
                for i in range(n):
                    hoy, otras = medidas[i], limpias[:i] + limpias[i + 1:]
                    if not validacion.validar(hoy, NUM_PALABRAS, prob_sin_voz=0.0).valida:
                        resultado = "rechazada"
                    elif destacadas(hoy, otras, metodo):
                        resultado = "falsa alarma"
                    else:
                        resultado = "correcta"
                    alarmas.append({"vad": vad, "baseline": metodo, "condicion": condicion,
                                    "resultado": resultado, "snr_db": hoy["snr_db"]})

        if vad != "silero":
            continue  # la sensibilidad se mide con la configuración final
        for i, y in enumerate(audios):
            otras = limpias[:i] + limpias[i + 1:]
            for pct in CAMBIOS_RITMO:
                hoy = medir(modificar(y, lentitud=1 + pct / 100))
                filas.append({"tipo": "ritmo", "cambio_pct": pct, "muestra": i,
                              "detecta": "ritmo_palabras_s" in destacadas(hoy, otras, "robusta")})
            for pct in CAMBIOS_TONO:
                hoy = medir(modificar(y, tono=1 + pct / 100))
                filas.append({"tipo": "tono", "cambio_pct": pct, "muestra": i,
                              "detecta": "tono_medio_hz" in destacadas(hoy, otras, "robusta")})

    sens = pd.DataFrame(filas).groupby(["tipo", "cambio_pct"])["detecta"].mean().mul(100)
    df_fa = pd.DataFrame(alarmas)
    fa = (pd.crosstab([df_fa["vad"], df_fa["baseline"], df_fa["condicion"]], df_fa["resultado"],
                      normalize="index").mul(100).round(0))
    sens.round(0).to_csv(RESULTADOS / "sensibilidad.csv", header=["% detectado"])
    fa.to_csv(RESULTADOS / "falsas_alarmas.csv")
    snr = df_fa[df_fa["vad"] == "silero"].groupby("condicion")["snr_db"].mean().round(1)

    fig, ax = plt.subplots(figsize=(7, 4))
    for tipo, etiqueta in (("ritmo", "Habla más lenta"), ("tono", "Tono más agudo")):
        s = sens.loc[tipo]
        ax.plot(s.index, s.values, marker="o", label=etiqueta)
    ax.axhline(50, color="grey", lw=0.8, ls="--")
    ax.set_xlabel("Cambio introducido (%)")
    ax.set_ylabel("Veces que el sistema avisa (%)")
    ax.set_ylim(-5, 105)
    ax.set_title(f"Sensibilidad del sistema ({n} grabaciones, umbral {config.UMBRAL_PCT:.0f} %)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTADOS / "sensibilidad.png", dpi=150)

    print("\n% de veces que avisa según el cambio introducido:\n", sens.round(0).to_string())
    print("\nGrabación sin modificar, % de cada resultado:\n", fa.to_string())
    print("\nSNR media (dB) por condición:\n", snr.to_string())
    print(f"\nGuardado en {RESULTADOS}")


if __name__ == "__main__":
    main()
