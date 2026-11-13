"""Pruebas de la validación del audio. Ejecutar con:  python -m pytest tests"""

from src import validacion

BUENA = {"duracion_voz_s": 15.0, "proporcion_silencio": 0.25, "proporcion_saturada": 0.0}


def test_grabacion_buena_es_valida():
    assert validacion.validar(BUENA, num_palabras=40, prob_sin_voz=0.1).valida


def test_grabacion_corta_no_es_valida():
    corta = {**BUENA, "duracion_voz_s": 2.0}
    v = validacion.validar(corta, num_palabras=5, prob_sin_voz=0.1)
    assert not v.valida
    assert "corta" in v.motivos[0]


def test_silencio_no_es_valido():
    v = validacion.validar({**BUENA, "proporcion_silencio": 0.8}, num_palabras=30, prob_sin_voz=0.1)
    assert not v.valida


def test_sin_voz_segun_whisper_no_es_valido():
    v = validacion.validar(BUENA, num_palabras=0, prob_sin_voz=0.9)
    assert not v.valida
    assert any("ruido" in m for m in v.motivos)


def test_saturado_no_es_valido():
    v = validacion.validar({**BUENA, "proporcion_saturada": 0.05}, num_palabras=40, prob_sin_voz=0.1)
    assert not v.valida


def test_musica_o_ruido_de_fondo_no_es_valido():
    v = validacion.validar({**BUENA, "snr_db": 10.0}, num_palabras=40, prob_sin_voz=0.1)
    assert not v.valida
    assert any("fondo" in m for m in v.motivos)
