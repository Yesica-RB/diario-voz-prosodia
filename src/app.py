"""Paso 1 · Esqueleto: grabar → transcribir → prosodia → mostrar.

Ejecutar desde la raíz del proyecto:
    streamlit run src/app.py
"""

import sys
import tempfile
import time
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src import prosodia, transcripcion  # noqa: E402

st.set_page_config(page_title="Tu diario de voz", page_icon="🎙")
st.title("Tu diario de voz")
st.caption("Paso 1 · prueba de grabación, transcripción y prosodia")

st.subheader("¿Qué es lo que más te ha ocupado hoy?")
audio = st.audio_input("Pulsa el micro para grabar y otra vez para parar")

if audio is not None:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio.getvalue())
        ruta = f.name

    with st.spinner("Transcribiendo…"):
        inicio = time.perf_counter()
        t = transcripcion.transcribir(ruta)
        t_transcripcion = time.perf_counter() - inicio
    with st.spinner("Analizando tu voz…"):
        inicio = time.perf_counter()
        p = prosodia.extraer(ruta, t.num_palabras)
        t_prosodia = time.perf_counter() - inicio

    st.markdown("**Transcripción**")
    st.write(t.texto or "_(no se ha detectado texto)_")

    c1, c2, c3 = st.columns(3)
    c1.metric("Ritmo", f"{p.ritmo_palabras_s} pal/s")
    c2.metric("Tono medio", f"{p.tono_medio_hz} Hz")
    c3.metric("Pausas", f"{p.num_pausas} · {p.pausa_media_s} s")

    st.caption(
        f"Tiempo de proceso: transcripción {t_transcripcion:.1f} s · "
        f"prosodia {t_prosodia:.1f} s · audio de {p.duracion_total_s:.0f} s"
    )

    with st.expander("Todos los datos"):
        st.json({**p.a_dict(), "prob_sin_voz": t.prob_sin_voz})

    Path(ruta).unlink(missing_ok=True)  # no dejamos el audio en disco
