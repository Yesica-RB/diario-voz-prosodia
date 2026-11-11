"""Paso 2 · Grabar → transcribir → prosodia → comparar con tu media → guardar.

Ejecutar desde la raíz del proyecto:
    streamlit run src/app.py
"""

import sys
import tempfile
import time
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src import almacenamiento, baseline, config, prosodia, transcripcion  # noqa: E402

st.set_page_config(page_title="Tu diario de voz", page_icon="🎙")

st.title("Tu diario de voz")
st.subheader("¿Qué es lo que más te ha ocupado hoy?")
audio = st.audio_input("Pulsa el micro para grabar y otra vez para parar")

if audio is not None:
    # Streamlit vuelve a ejecutar el script en cada interacción:
    # recordamos qué audio ya se procesó para no guardarlo dos veces.
    id_audio = hash(audio.getvalue())
    if st.session_state.get("ultimo_audio") != id_audio:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio.getvalue())
            ruta = f.name

        with st.spinner("Transcribiendo…"):
            inicio = time.perf_counter()
            t = transcripcion.transcribir(ruta)
            t_trans = time.perf_counter() - inicio
        with st.spinner("Analizando tu voz…"):
            inicio = time.perf_counter()
            p = prosodia.extraer(ruta, t.num_palabras).a_dict()
            t_pros = time.perf_counter() - inicio
        Path(ruta).unlink(missing_ok=True)  # no dejamos el audio en disco

        # La referencia se calcula ANTES de guardar la sesión de hoy
        previas = almacenamiento.sesiones_baseline()
        modo = "calibracion" if len(previas) < config.N_CALIBRACION else "comparacion"
        comparaciones = (
            baseline.comparar(p, baseline.calcular(previas)) if modo == "comparacion" else []
        )
        almacenamiento.guardar_sesion(t.texto, p)

        st.session_state.update(
            ultimo_audio=id_audio, texto=t.texto, prosodia=p, modo=modo,
            comparaciones=comparaciones, num_sesion=len(previas) + 1,
            tiempos=(t_trans, t_pros),
        )

    s = st.session_state
    p = s["prosodia"]

    if s["modo"] == "calibracion":
        st.markdown(f"### Sesión {s['num_sesion']} de {config.N_CALIBRACION} guardada")
        c1, c2, c3 = st.columns(3)
        c1.metric("Ritmo", f"{p['ritmo_palabras_s']} pal/s")
        c2.metric("Tono", f"{p['tono_medio_hz']} Hz")
        c3.metric("Pausas", f"{p['pausa_media_s']} s")
        st.caption(
            f"A partir de la sesión {config.N_CALIBRACION + 1} podré compararte contigo misma."
        )
    else:
        st.markdown("### Hoy frente a tu media")
        cols = st.columns(len(s["comparaciones"]))
        for col, c in zip(cols, s["comparaciones"]):
            decimales = 0 if c.unidad == "Hz" else 2
            cambio = "= 0 %" if round(c.pct) == 0 else f"{c.pct:+.0f} %"
            col.metric(
                f"{c.nombre} ({c.unidad})", f"{c.valor:.{decimales}f}",
                delta=cambio, delta_color="off",
                help=f"Tu media: {c.media:.{decimales}f} {c.unidad}",
            )
        st.info(baseline.resumen(s["comparaciones"]))

    with st.expander("Ver transcripción"):
        st.write(s["texto"] or "_(no se ha detectado texto)_")

    t_trans, t_pros = s["tiempos"]
    st.caption(f"Proceso: transcripción {t_trans:.1f} s · prosodia {t_pros:.1f} s")

# --- Barra lateral: estado y datos ---
# Se dibuja al final para que refleje la sesión recién guardada.
with st.sidebar:
    n = almacenamiento.num_sesiones_baseline()
    if n < config.N_CALIBRACION:
        st.info(f"Calibrando: {n} de {config.N_CALIBRACION} sesiones")
    else:
        st.success(f"Perfil listo · {n} sesiones")
    st.caption(f"Datos en: `{config.DB_PATH.name}`")
    if st.checkbox("Quiero borrar todos mis datos"):
        if st.button("Borrar ahora", type="primary"):
            almacenamiento.eliminar_todo()
            st.rerun()
