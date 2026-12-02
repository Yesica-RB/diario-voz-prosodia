"""Pruebas de la sesión y del almacenamiento. Ejecutar con:  python -m pytest tests"""

import sqlite3
from datetime import datetime

from src import almacenamiento, config, sesion


def test_combinar_pondera_por_tiempo_de_voz():
    larga = {"duracion_total_s": 40, "duracion_voz_s": 30, "ritmo_palabras_s": 3.0,
             "tono_medio_hz": 200, "variacion_tono_st": 2.0, "num_pausas": 6, "pausa_media_s": 0.5}
    corta = {**larga, "duracion_total_s": 12, "duracion_voz_s": 10, "ritmo_palabras_s": 2.0,
             "tono_medio_hz": 180, "num_pausas": 2, "pausa_media_s": 1.0}
    hoy = sesion.combinar([larga, corta])
    assert hoy["ritmo_palabras_s"] == 2.75          # (3·30 + 2·10) / 40
    assert hoy["num_pausas"] == 8
    assert hoy["pausa_media_s"] == round((0.5 * 6 + 1.0 * 2) / 8, 2)


def test_base_de_datos_antigua_se_actualiza_sin_perder_sesiones(tmp_path, monkeypatch):
    db = tmp_path / "diario.db"
    monkeypatch.setattr(config, "DB_PATH", db)
    # Base de datos con el esquema de la versión anterior (sin nota_libre ni anotacion)
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE sesiones (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, "
                "texto TEXT, ritmo_palabras_s REAL, cuenta_baseline INTEGER DEFAULT 1)")
    con.execute("INSERT INTO sesiones (fecha, texto, ritmo_palabras_s) "
                "VALUES ('2026-11-11T02:00:00', 'sesión antigua', 2.8)")
    con.commit(); con.close()

    nueva = almacenamiento.guardar_sesion("sesión nueva", {"ritmo_palabras_s": 3.0},
                                          nota_libre="una nota")
    almacenamiento.anadir_anotacion(nueva, "una anotación")
    filas = almacenamiento.todas()
    assert [f["texto"] for f in filas] == ["sesión antigua", "sesión nueva"]
    assert filas[1]["nota_libre"] == "una nota" and filas[1]["anotacion"] == "una anotación"


def test_solo_texto_no_cuenta_para_la_media(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "diario.db")
    assert sesion.guardar_solo_texto(["algo que dije"])
    assert almacenamiento.num_sesiones_baseline() == 0
    assert not sesion.guardar_solo_texto([""])      # sin texto no se guarda nada


def test_eliminar_una_sesion_y_recalibrar(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "diario.db")
    prosodia = {"ritmo_palabras_s": 3.0, "tono_medio_hz": 190.0,
                "pausa_media_s": 0.6, "variacion_tono_st": 4.0}
    ids = [almacenamiento.guardar_sesion("hola", prosodia,
                                         fecha=datetime(2026, 11, d)) for d in (1, 2, 3)]
    almacenamiento.eliminar_sesion(ids[0])
    assert almacenamiento.num_sesiones_baseline() == 2

    # Recalibrar no borra el historial, pero las sesiones previas dejan de contar
    almacenamiento.recalibrar()
    assert len(almacenamiento.todas()) == 2
    assert almacenamiento.num_sesiones_baseline() == 0
    almacenamiento.guardar_sesion("nueva", prosodia)
    assert almacenamiento.num_sesiones_baseline() == 1
