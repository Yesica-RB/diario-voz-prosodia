"""Baseline personal: compara la sesión de hoy con TU media, no con un estándar.

Una medida solo "destaca" si cumple dos condiciones a la vez:
  1. se aleja de tu media más de UMBRAL_PCT (cambio relevante), y
  2. está a más de UMBRAL_Z desviaciones típicas (cambio inusual para ti).
Así no se avisa por cambios pequeños ni por cosas que en ti ya son variables.

El sistema describe datos ("hablas un 20 % más despacio"), nunca diagnostica
emociones ("estás triste"): la prosodia da pistas, no certezas.
"""

from dataclasses import dataclass

import numpy as np

from src import config

# medida → (nombre visible, unidad, texto si sube, texto si baja)
METRICAS = {
    "ritmo_palabras_s": ("Ritmo", "pal/s", "hablas más rápido", "hablas más despacio"),
    "tono_medio_hz": ("Tono", "Hz", "tu tono es más agudo", "tu tono es más grave"),
    "pausa_media_s": ("Pausas", "s", "haces pausas más largas", "haces pausas más cortas"),
    "variacion_tono_st": ("Entonación", "st", "tu entonación varía más", "tu entonación varía menos"),
}


@dataclass
class Referencia:
    media: float
    std: float
    n: int


@dataclass
class Comparacion:
    metrica: str
    nombre: str
    unidad: str
    valor: float
    media: float
    desviacion: float # cuánto varías normalmente (para dibujar tu rango habitual)
    pct: float        # % de diferencia respecto a tu media
    z: float          # cuántas desviaciones típicas se aleja
    destaca: bool
    frase: str


def _mediana_ponderada(valores: np.ndarray, pesos: np.ndarray) -> float:
    orden = np.argsort(valores)
    acumulado = np.cumsum(pesos[orden])
    return float(valores[orden][np.searchsorted(acumulado, acumulado[-1] / 2)])


def _referencia_robusta(valores: np.ndarray) -> tuple[float, float]:
    """Mediana y MAD ponderadas: más peso a lo reciente, inmune a días raros.

    Los valores llegan de más reciente a más antiguo. El peso se reduce a la
    mitad cada VIDA_MEDIA_SESIONES sesiones (decaimiento exponencial).
    El MAD se multiplica por 1,4826 para que sea comparable a una desviación típica.
    """
    pesos = 0.5 ** (np.arange(valores.size) / config.VIDA_MEDIA_SESIONES)
    centro = _mediana_ponderada(valores, pesos)
    mad = _mediana_ponderada(np.abs(valores - centro), pesos)
    return centro, 1.4826 * mad


def calcular(sesiones: list[dict], metodo: str | None = None) -> dict[str, Referencia]:
    """Tu referencia personal en cada medida.

    sesiones va de más reciente a más antigua (como la devuelve almacenamiento).
    metodo: "robusta" o "media" (por defecto, el de config).
    """
    metodo = metodo or config.BASELINE_METODO
    referencia = {}
    for m in METRICAS:
        valores = np.array([s[m] for s in sesiones if s.get(m) is not None], dtype=float)
        if valores.size == 0:
            continue
        if metodo == "robusta":
            media, std = _referencia_robusta(valores)
        else:
            media = float(valores.mean())
            std = float(valores.std(ddof=1)) if valores.size > 1 else 0.0
        # Con pocas sesiones la desviación puede salir casi 0 y cualquier cambio
        # parecería enorme: ponemos un mínimo proporcional a la media.
        std = max(std, abs(media) * config.SUELO_STD_PCT / 100)
        referencia[m] = Referencia(media=media, std=std, n=int(valores.size))
    return referencia


def comparar(hoy: dict, referencia: dict[str, Referencia]) -> list[Comparacion]:
    resultado = []
    for m, (nombre, unidad, sube, baja) in METRICAS.items():
        if m not in referencia or hoy.get(m) is None:
            continue
        ref = referencia[m]
        valor = float(hoy[m])
        pct = (valor - ref.media) / ref.media * 100 if ref.media else 0.0
        z = (valor - ref.media) / ref.std if ref.std else 0.0
        destaca = abs(pct) >= config.UMBRAL_PCT and abs(z) >= config.UMBRAL_Z
        frase = f"{sube if pct > 0 else baja} ({abs(pct):.0f} %)"
        resultado.append(
            Comparacion(m, nombre, unidad, valor, ref.media, ref.std, pct, z, destaca, frase)
        )
    return resultado


def resumen(comparaciones: list[Comparacion]) -> str:
    """Frase descriptiva y neutra para la pantalla de resultados."""
    destacadas = [c.frase for c in comparaciones if c.destaca]
    if not destacadas:
        return "Hoy tu voz está dentro de lo habitual para ti."
    if len(destacadas) == 1:
        cuerpo = destacadas[0]
    else:
        cuerpo = ", ".join(destacadas[:-1]) + " y " + destacadas[-1]
    return f"Comparado con tu media, hoy {cuerpo}."
