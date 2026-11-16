"""Crea un historial de ejemplo para probar la comparación y para la demo.

Genera sesiones sintéticas (NO son datos reales de nadie) en una base de
datos aparte, para no mezclarlas con tu diario real.

Uso, desde la raíz del proyecto:
    python scripts/sembrar_demo.py
    DIARIO_DB=data/demo_seed/demo.db streamlit run src/app.py
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.environ.setdefault("DIARIO_DB", str(RAIZ / "data" / "demo_seed" / "demo.db"))
sys.path.append(str(RAIZ))

import numpy as np  # noqa: E402

from src import almacenamiento, config  # noqa: E402

DIAS = 10
TEXTOS = [  # entradas inventadas, para que la demo parezca un diario real
    "Hoy he tenido clase por la mañana y por la tarde he estado en la biblioteca preparando el proyecto.",
    "Ha sido un día tranquilo. He salido a caminar con mi hermana y hemos cenado juntas.",
    "Mucho trabajo con la memoria del proyecto, pero he avanzado bastante y estoy contenta.",
    "He dormido poco y se me ha hecho largo el día. Mañana quiero acostarme antes.",
    "Hoy he presentado en clase y ha salido mejor de lo que esperaba.",
    "Día de recados: compra, lavandería y ordenar la habitación. Por la noche he visto una serie.",
    "He quedado con amigas para tomar algo después de clase, ha estado genial.",
    "Me he pasado la tarde programando; el código por fin funciona.",
    "Ha llovido todo el día y me he quedado en casa estudiando para el examen.",
    "He ido al gimnasio por la mañana y luego he tenido prácticas en el laboratorio.",
]
rng = np.random.default_rng(42)  # semilla fija: siempre genera lo mismo

almacenamiento.eliminar_todo()
hoy = datetime.now().replace(hour=21, minute=0, second=0, microsecond=0)
for i in range(DIAS, 0, -1):
    prosodia = {
        "duracion_total_s": round(rng.normal(40, 5), 1),
        "duracion_voz_s": round(rng.normal(30, 4), 1),
        "proporcion_silencio": round(rng.normal(0.25, 0.03), 2),
        "ritmo_palabras_s": round(rng.normal(3.0, 0.15), 2),
        "tono_medio_hz": round(rng.normal(188, 4), 1),
        "variacion_tono_st": round(rng.normal(2.4, 0.15), 2),
        "num_pausas": int(rng.integers(6, 11)),
        "pausa_media_s": round(rng.normal(0.6, 0.05), 2),
    }
    almacenamiento.guardar_sesion(
        TEXTOS[(DIAS - i) % len(TEXTOS)], prosodia, fecha=hoy - timedelta(days=i)
    )

print(f"{DIAS} sesiones de ejemplo creadas en {config.DB_PATH}")
