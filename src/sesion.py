"""Lógica de una sesión de diario, separada de la interfaz.

Una sesión son varias grabaciones (las preguntas ancla, la nota libre y,
a veces, la respuesta de seguimiento). Aquí se procesa cada grabación y se
combinan las de las preguntas ancla en una sola medida de prosodia del día.
"""

import tempfile
import time
from dataclasses import dataclass
from typing import Callable
from pathlib import Path

from src import almacenamiento, baseline, config, prosodia, transcripcion, validacion


@dataclass
class Respuesta:
    texto: str
    prosodia: dict | None
    validacion: validacion.Validacion
    segundos_proceso: float


def procesar_audio(audio: bytes, con_prosodia: bool = True,
                   progreso: Callable[[str], None] = lambda paso: None) -> Respuesta:
    """Transcribe una grabación y, si se pide, mide su prosodia y la valida.

    progreso(paso) se llama al empezar cada etapa, para que la interfaz
    pueda enseñar qué está haciendo el sistema en cada momento.

    El audio se escribe en un fichero temporal y se borra al terminar:
    nunca se guarda la grabación, solo el texto y las medidas.
    """
    inicio = time.perf_counter()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio)
        ruta = f.name
    try:
        progreso("Transcribiendo tu voz")
        t = transcripcion.transcribir(ruta)
        if not con_prosodia:
            valida = validacion.Validacion(valida=t.num_palabras > 0,
                                           motivos=[] if t.num_palabras else ["No he oído nada."])
            return Respuesta(t.texto, None, valida, time.perf_counter() - inicio)
        progreso("Midiendo ritmo, tono y pausas")
        p = prosodia.extraer(ruta, t.num_palabras).a_dict()
    finally:
        Path(ruta).unlink(missing_ok=True)
    progreso("Comprobando la calidad del audio")
    v = validacion.validar(p, t.num_palabras, t.prob_sin_voz)
    return Respuesta(t.texto, p, v, time.perf_counter() - inicio)


def combinar(prosodias: list[dict]) -> dict:
    """Une la prosodia de varias respuestas en una medida del día.

    Las medias se ponderan por el tiempo de voz de cada respuesta
    (una respuesta de 40 s pesa más que una de 10 s).
    """
    voz = [p["duracion_voz_s"] for p in prosodias]
    total_voz = sum(voz) or 1.0

    def ponderada(clave: str) -> float:
        return sum(p[clave] * v for p, v in zip(prosodias, voz)) / total_voz

    num_pausas = sum(p["num_pausas"] for p in prosodias)
    duracion_total = sum(p["duracion_total_s"] for p in prosodias)
    return {
        "duracion_total_s": round(duracion_total, 2),
        "duracion_voz_s": round(sum(voz), 2),
        "proporcion_silencio": round(1 - sum(voz) / duracion_total, 2) if duracion_total else 1.0,
        "ritmo_palabras_s": round(ponderada("ritmo_palabras_s"), 2),
        "tono_medio_hz": round(ponderada("tono_medio_hz"), 1),
        "variacion_tono_st": round(ponderada("variacion_tono_st"), 2),
        "num_pausas": num_pausas,
        "pausa_media_s": round(
            sum(p["pausa_media_s"] * p["num_pausas"] for p in prosodias) / num_pausas, 2
        ) if num_pausas else 0.0,
        "snr_db": min(p.get("snr_db", 99.0) for p in prosodias),
    }


def texto_de_sesion(textos: list[str]) -> str:
    """Une las respuestas con su pregunta delante, para el historial."""
    return "\n\n".join(
        f"{pregunta}\n{texto}" for pregunta, texto in zip(config.PREGUNTAS_ANCLA, textos) if texto
    )


def cerrar_sesion(textos: list[str], prosodias: list[dict], nota_libre: str | None) -> dict:
    """Decide calibración o comparación, guarda la sesión y devuelve el resultado.

    La media se calcula con las sesiones ANTERIORES, antes de guardar la de hoy.
    """
    hoy = combinar(prosodias)
    previas = almacenamiento.sesiones_baseline()
    if len(previas) < config.N_CALIBRACION:
        modo, comparaciones = "calibracion", []
    else:
        modo = "comparacion"
        comparaciones = baseline.comparar(hoy, baseline.calcular(previas))
    id_sesion = almacenamiento.guardar_sesion(
        texto_de_sesion(textos), hoy, nota_libre=nota_libre
    )
    return {
        "modo": modo,
        "prosodia": hoy,
        "comparaciones": comparaciones,
        "num_sesion": len(previas) + 1,
        "id_sesion": id_sesion,
        "pide_seguimiento": any(c.destaca for c in comparaciones),
    }


def guardar_solo_texto(textos: list[str], nota_libre: str | None = None) -> bool:
    """Tras agotar los intentos: se guarda el texto, pero NO cuenta para la media."""
    texto = texto_de_sesion(textos)
    if not texto:
        return False
    almacenamiento.guardar_sesion(texto, {}, cuenta_baseline=False, nota_libre=nota_libre)
    return True
