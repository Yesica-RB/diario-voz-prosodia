"""Pruebas del baseline. Ejecutar con:  python -m pytest tests"""

from src import baseline

SESIONES = [
    {"ritmo_palabras_s": 3.0, "tono_medio_hz": 190, "pausa_media_s": 0.60, "variacion_tono_st": 2.4},
    {"ritmo_palabras_s": 3.1, "tono_medio_hz": 186, "pausa_media_s": 0.55, "variacion_tono_st": 2.5},
    {"ritmo_palabras_s": 2.9, "tono_medio_hz": 188, "pausa_media_s": 0.65, "variacion_tono_st": 2.3},
    {"ritmo_palabras_s": 3.0, "tono_medio_hz": 191, "pausa_media_s": 0.60, "variacion_tono_st": 2.4},
    {"ritmo_palabras_s": 3.0, "tono_medio_hz": 185, "pausa_media_s": 0.60, "variacion_tono_st": 2.4},
]


def test_dia_normal_no_destaca():
    ref = baseline.calcular(SESIONES)
    hoy = {"ritmo_palabras_s": 3.05, "tono_medio_hz": 189, "pausa_media_s": 0.62, "variacion_tono_st": 2.45}
    assert not any(c.destaca for c in baseline.comparar(hoy, ref))
    assert "habitual" in baseline.resumen(baseline.comparar(hoy, ref))


def test_ritmo_mucho_mas_lento_destaca():
    ref = baseline.calcular(SESIONES)
    hoy = {"ritmo_palabras_s": 2.3, "tono_medio_hz": 189, "pausa_media_s": 0.62, "variacion_tono_st": 2.4}
    ritmo = next(c for c in baseline.comparar(hoy, ref) if c.metrica == "ritmo_palabras_s")
    assert ritmo.destaca
    assert ritmo.pct < 0
    assert "despacio" in ritmo.frase


def test_suelo_de_desviacion_con_valores_identicos():
    # Si todas las sesiones son idénticas, la std real es 0; el suelo evita dividir por 0
    iguales = [{"ritmo_palabras_s": 3.0}] * 5
    ref = baseline.calcular(iguales)
    assert ref["ritmo_palabras_s"].std > 0


def test_un_dia_raro_no_arrastra_la_referencia_robusta():
    con_dia_raro = SESIONES + [{"ritmo_palabras_s": 6.0}]  # un día muy atípico
    robusta = baseline.calcular(con_dia_raro, metodo="robusta")["ritmo_palabras_s"].media
    clasica = baseline.calcular(con_dia_raro, metodo="media")["ritmo_palabras_s"].media
    assert abs(robusta - 3.0) < 0.05      # la mediana apenas se mueve
    assert clasica > 3.4                  # la media se va hacia el día raro


def test_la_referencia_robusta_se_adapta_a_un_cambio_sostenido():
    # Las 7 sesiones más recientes (primero en la lista) son más lentas que las antiguas
    recientes = [{"ritmo_palabras_s": 2.5}] * 7
    antiguas = [{"ritmo_palabras_s": 3.0}] * 7
    ref = baseline.calcular(recientes + antiguas, metodo="robusta")["ritmo_palabras_s"]
    assert ref.media == 2.5               # pesan más los días recientes
