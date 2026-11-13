"""¿Es fiable esta grabación? Si no, sus medidas no deben tocar el baseline.

El sistema no se fía de cualquier audio: una grabación corta, en silencio,
con ruido o saturada daría medidas falsas y estropearía la media personal.
Aquí se decide si una grabación vale, y se explica por qué no en lenguaje claro.
"""

from dataclasses import dataclass, field

from src import config


@dataclass
class Validacion:
    valida: bool
    motivos: list[str] = field(default_factory=list)   # mensajes para la usuaria


def validar(prosodia: dict, num_palabras: int, prob_sin_voz: float) -> Validacion:
    motivos = []

    if prosodia["duracion_voz_s"] < config.MIN_VOZ_S:
        motivos.append(
            f"La grabación es muy corta ({prosodia['duracion_voz_s']:.0f} s de voz). "
            f"Intenta hablar al menos {config.MIN_VOZ_S:.0f} segundos."
        )
    elif prosodia["proporcion_silencio"] > config.MAX_SILENCIO:
        motivos.append("Casi toda la grabación es silencio. Acércate un poco al micrófono.")

    if num_palabras == 0 or prob_sin_voz >= config.MAX_PROB_SIN_VOZ:
        motivos.append("No he reconocido bien tu voz. ¿Hay mucho ruido alrededor?")

    if prosodia.get("snr_db", 99) < config.MIN_SNR_DB:
        motivos.append("Se oye ruido o música de fondo. Prueba en un sitio más tranquilo.")

    if prosodia.get("proporcion_saturada", 0) > config.MAX_SATURACION:
        motivos.append("El audio suena saturado. Aléjate un poco del micrófono.")

    return Validacion(valida=not motivos, motivos=motivos)
