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
_FICHERO_PREFERENCIAS = "preferencias.json"
PREFERENCIAS_POR_DEFECTO = {
    "nombre": "",                # para el saludo de Inicio
    "celebraciones": True,       # globos y animaciones
    "ver_transcripcion": False,  # abrir la transcripción al terminar
    "referencia_desde": None,    # fecha ISO: solo cuentan para tu media las sesiones desde aquí
}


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


def _filtro_referencia() -> tuple[str, tuple]:
    """Sesiones que cuentan para la media: válidas y, si recalibraste, posteriores a esa fecha."""
    desde = preferencias().get("referencia_desde")
    if desde:
        return "cuenta_baseline = 1 AND fecha >= ?", (desde,)
    return "cuenta_baseline = 1", ()


def sesiones_baseline(limite: int = config.VENTANA_BASELINE) -> list[dict]:
    """Últimas sesiones válidas para calcular la media, de más reciente a más antigua."""
    inicializar()
    filtro, args = _filtro_referencia()
    with _conexion() as con:
        filas = con.execute(
            f"SELECT * FROM sesiones WHERE {filtro} ORDER BY fecha DESC LIMIT ?", (*args, limite)
        ).fetchall()
    return [dict(f) for f in filas]


def num_sesiones_baseline() -> int:
    inicializar()
    filtro, args = _filtro_referencia()
    with _conexion() as con:
        return con.execute(f"SELECT COUNT(*) FROM sesiones WHERE {filtro}", args).fetchone()[0]


def todas() -> list[dict]:
    """Todas las sesiones, de la más antigua a la más reciente."""
    inicializar()
    with _conexion() as con:
        return [dict(f) for f in con.execute("SELECT * FROM sesiones ORDER BY fecha").fetchall()]


def exportar_json() -> str:
    """Todo el historial en JSON (derecho a llevarte tus datos)."""
    return json.dumps(todas(), ensure_ascii=False, indent=2)


def eliminar_sesion(id_sesion: int) -> None:
    """Borra una sola sesión del historial."""
    inicializar()
    with _conexion() as con:
        con.execute("DELETE FROM sesiones WHERE id = ?", (id_sesion,))


def eliminar_todo() -> None:
    """Borra todo el historial y tus preferencias (derecho a eliminar los datos)."""
    inicializar()
    with _conexion() as con:
        con.execute("DELETE FROM sesiones")
    _ruta(_FICHERO_PREFERENCIAS).unlink(missing_ok=True)


# --- Preferencias (Ajustes) ---

def _ruta(nombre: str):
    return config.DB_PATH.parent / nombre


def preferencias() -> dict:
    try:
        guardadas = json.loads(_ruta(_FICHERO_PREFERENCIAS).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        guardadas = {}
    return {**PREFERENCIAS_POR_DEFECTO, **guardadas}


def guardar_preferencia(clave: str, valor) -> None:
    datos = preferencias() | {clave: valor}
    _ruta(_FICHERO_PREFERENCIAS).parent.mkdir(parents=True, exist_ok=True)
    _ruta(_FICHERO_PREFERENCIAS).write_text(json.dumps(datos, ensure_ascii=False))


def recalibrar() -> None:
    """Empieza tu referencia de cero (p. ej. si cambias de micro o de habitación).

    No borra nada: las sesiones anteriores siguen en el historial,
    pero ya no cuentan para tu media.
    """
    guardar_preferencia("referencia_desde", datetime.now().isoformat(timespec="seconds"))


# --- Consentimiento ---

def _ruta_consentimiento():
    return _ruta(_FICHERO_CONSENTIMIENTO)


def hay_consentimiento() -> bool:
    return _ruta_consentimiento().exists()


def dar_consentimiento() -> None:
    _ruta_consentimiento().parent.mkdir(parents=True, exist_ok=True)
    _ruta_consentimiento().write_text(
        json.dumps({"aceptado": datetime.now().isoformat(timespec="seconds")})
    )


def retirar_consentimiento() -> None:
    _ruta_consentimiento().unlink(missing_ok=True)
