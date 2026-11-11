"""Paso 3 · Grabar → transcribir → prosodia → validar → comparar → guardar.

Ejecutar desde la raíz del proyecto:
    streamlit run src/app.py
"""

import sys
import tempfile
import time
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src import (  # noqa: E402
    almacenamiento, baseline, config, prosodia, transcripcion, validacion,
)

st.set_page_config(page_title="Tu diario de voz", page_icon="🎙")
estado = st.session_state
estado.setdefault("intentos_fallidos", 0)


def procesar(audio_bytes: bytes) -> dict:
    """Pipeline completo de una grabación. Devuelve lo que hay que mostrar."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_bytes)
        ruta = f.name
    try:
        with st.spinner("Transcribiendo…"):
            inicio = time.perf_counter()
            t = transcripcion.transcribir(ruta)
            t_trans = time.perf_counter() - inicio
        with st.spinner("Analizando tu voz…"):
            inicio = time.perf_counter()
            p = prosodia.extraer(ruta, t.num_palabras).a_dict()
            t_pros = time.perf_counter() - inicio
    finally:
        Path(ruta).unlink(missing_ok=True)  # no dejamos el audio en disco

    resultado = {"texto": t.texto, "prosodia": p, "tiempos": (t_trans, t_pros)}
    v = validacion.validar(p, t.num_palabras, t.prob_sin_voz)

    # --- Audio no fiable: pedir repetir o, tras MAX_INTENTOS, guardar solo el texto ---
    if not v.valida:
        estado.intentos_fallidos += 1
        if estado.intentos_fallidos < config.MAX_INTENTOS:
            return {**resultado, "modo": "repetir", "motivos": v.motivos}
        estado.intentos_fallidos = 0
        if t.num_palabras == 0:
            return {**resultado, "modo": "nada_guardado", "motivos": v.motivos}
        almacenamiento.guardar_sesion(t.texto, p, cuenta_baseline=False)
        return {**resultado, "modo": "solo_texto", "motivos": v.motivos}

    # --- Audio fiable: calibrar o comparar con la media (calculada ANTES de guardar hoy) ---
    estado.intentos_fallidos = 0
    previas = almacenamiento.sesiones_baseline()
    if len(previas) < config.N_CALIBRACION:
        almacenamiento.guardar_sesion(t.texto, p)
        return {**resultado, "modo": "calibracion", "num_sesion": len(previas) + 1}
    comparaciones = baseline.comparar(p, baseline.calcular(previas))
    almacenamiento.guardar_sesion(t.texto, p)
    return {**resultado, "modo": "comparacion", "comparaciones": comparaciones}


st.title("Tu diario de voz")
st.subheader("¿Qué es lo que más te ha ocupado hoy?")
audio = st.audio_input("Pulsa el micro para grabar y otra vez para parar")

if audio is not None:
    # Streamlit vuelve a ejecutar el script en cada interacción:
    # solo procesamos cada grabación una vez.
    id_audio = hash(audio.getvalue())
    if estado.get("ultimo_audio") != id_audio:
        estado.resultado = procesar(audio.getvalue())
        estado.ultimo_audio = id_audio

    r = estado.resultado
    p = r["prosodia"]

    if r["modo"] == "repetir":
        st.warning(
            "⚠️ **El audio no se ha oído bien.** "
            f"Intento {config.MAX_INTENTOS - 1} de {config.MAX_INTENTOS}.\n\n"
            + "\n\n".join(r["motivos"])
            + "\n\nVuelve a pulsar el micro para grabar de nuevo."
        )
    elif r["modo"] == "solo_texto":
        st.warning(
            "⚠️ **No se ha podido analizar la voz de hoy.** "
            "Guardo solo el texto: esta sesión **no contará para tu media**."
        )
    elif r["modo"] == "nada_guardado":
        st.error("⚠️ No he detectado voz en la grabación, así que no he guardado nada.")
    elif r["modo"] == "calibracion":
        st.markdown(f"### Sesión {r['num_sesion']} de {config.N_CALIBRACION} guardada")
        c1, c2, c3 = st.columns(3)
        c1.metric("Ritmo (pal/s)", f"{p['ritmo_palabras_s']:.2f}")
        c2.metric("Tono (Hz)", f"{p['tono_medio_hz']:.0f}")
        c3.metric("Pausas (s)", f"{p['pausa_media_s']:.2f}")
        st.caption(
            f"A partir de la sesión {config.N_CALIBRACION + 1} podré compararte contigo misma."
        )
    else:
        st.markdown("### Hoy frente a tu media")
        cols = st.columns(len(r["comparaciones"]))
        for col, c in zip(cols, r["comparaciones"]):
            decimales = 0 if c.unidad == "Hz" else 2
            cambio = "= 0 %" if round(c.pct) == 0 else f"{c.pct:+.0f} %"
            col.metric(
                f"{c.nombre} ({c.unidad})", f"{c.valor:.{decimales}f}",
                delta=cambio, delta_color="off",
                help=f"Tu media: {c.media:.{decimales}f} {c.unidad}",
            )
        st.info(baseline.resumen(r["comparaciones"]))

    if r["texto"]:
        with st.expander("Ver transcripción"):
            st.write(r["texto"])

    t_trans, t_pros = r["tiempos"]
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
