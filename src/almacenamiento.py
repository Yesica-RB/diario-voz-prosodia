"""Historial de sesiones y consentimiento, guardados en local.

La base de datos vive en tu ordenador (data/historial/ por defecto)
y nunca se sube a git ni a ningún servicio externo.
"""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from src import config

METRICAS_GUARDADAS = [
    "duracion_total_s",
    "duracion_voz_s",
    "proporcion_silencio",
    "ritmo_palabras_s",
    "tono_medio_hz",
    "variacion_tono_st",
    "num_pausas",
    "pausa_media_s",
    "snr_db",
]
TEXTOS_GUARDADOS = ["nota_libre", "anotacion"]

_FICHERO_CONSENTIMIENTO = "consentimiento.json"


@contextmanager
def _conexion():
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(config.DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def inicializar() -> None:
    columnas = ", ".join(f"{m} REAL" for m in METRICAS_GUARDADAS)
    with _conexion() as con:
        con.execute(
            f"""CREATE TABLE IF NOT EXISTS sesiones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                texto TEXT,
                {columnas},
                cuenta_baseline INTEGER NOT NULL DEFAULT 1
            )"""
        )
        # Migración: las bases de datos creadas con versiones anteriores
        # no tienen estas columnas; se añaden sin perder lo ya guardado.
        existentes = {fila["name"] for fila in con.execute("PRAGMA table_info(sesiones)")}
        faltan = [(m, "REAL") for m in METRICAS_GUARDADAS] + [(t, "TEXT") for t in TEXTOS_GUARDADOS]
        for columna, tipo in faltan:
            if columna not in existentes:
                con.execute(f"ALTER TABLE sesiones ADD COLUMN {columna} {tipo}")


def guardar_sesion(texto: str, prosodia: dict, cuenta_baseline: bool = True,
                   fecha: datetime | None = None, nota_libre: str | None = None) -> int:
    """Guarda una sesión. cuenta_baseline=False si el audio no era fiable."""
    inicializar()
    fecha = (fecha or datetime.now()).isoformat(timespec="seconds")
    columnas = ["fecha", "texto", *METRICAS_GUARDADAS, "cuenta_baseline", "nota_libre"]
    valores = [fecha, texto, *(prosodia.get(m) for m in METRICAS_GUARDADAS),
               int(cuenta_baseline), nota_libre]
    marcadores = ", ".join("?" for _ in columnas)
    with _conexion() as con:
        cur = con.execute(
            f"INSERT INTO sesiones ({', '.join(columnas)}) VALUES ({marcadores})", valores
        )
        return cur.lastrowid


def anadir_anotacion(id_sesion: int, anotacion: str) -> None:
    """Respuesta a la pregunta de seguimiento, añadida a una sesión ya guardada."""
    with _conexion() as con:
        con.execute("UPDATE sesiones SET anotacion = ? WHERE id = ?", (anotacion, id_sesion))


def sesiones_baseline(limite: int = config.VENTANA_BASELINE) -> list[dict]:
    """Últimas sesiones válidas para calcular la media, de más reciente a más antigua."""
    inicializar()
    with _conexion() as con:
        filas = con.execute(
            "SELECT * FROM sesiones WHERE cuenta_baseline = 1 ORDER BY fecha DESC LIMIT ?",
            (limite,),
        ).fetchall()
    return [dict(f) for f in filas]


def num_sesiones_baseline() -> int:
    inicializar()
    with _conexion() as con:
        return con.execute("SELECT COUNT(*) FROM sesiones WHERE cuenta_baseline = 1").fetchone()[0]


def todas() -> list[dict]:
    """Todas las sesiones, de la más antigua a la más reciente."""
    inicializar()
    with _conexion() as con:
        return [dict(f) for f in con.execute("SELECT * FROM sesiones ORDER BY fecha").fetchall()]


def exportar_json() -> str:
    """Todo el historial en JSON (derecho a llevarte tus datos)."""
    return json.dumps(todas(), ensure_ascii=False, indent=2)


def eliminar_todo() -> None:
    """Borra todo el historial (derecho a eliminar los datos)."""
    inicializar()
    with _conexion() as con:
        con.execute("DELETE FROM sesiones")


# --- Consentimiento ---

def _ruta_consentimiento():
    return config.DB_PATH.parent / _FICHERO_CONSENTIMIENTO


def hay_consentimiento() -> bool:
    return _ruta_consentimiento().exists()


def dar_consentimiento() -> None:
    _ruta_consentimiento().parent.mkdir(parents=True, exist_ok=True)
    _ruta_consentimiento().write_text(
        json.dumps({"aceptado": datetime.now().isoformat(timespec="seconds")})
    )


def retirar_consentimiento() -> None:
    _ruta_consentimiento().unlink(missing_ok=True)
