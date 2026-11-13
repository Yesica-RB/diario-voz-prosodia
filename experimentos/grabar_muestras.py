"""Graba las muestras para los experimentos: el mismo texto, leído varias veces.

Uso:  streamlit run experimentos/grabar_muestras.py

Las grabaciones se guardan en data/experimentos/ (no se suben a git).
Para que el experimento sea realista, grábalas en momentos distintos
(días u horas diferentes), en un sitio tranquilo y a la misma distancia del micro.
"""

from datetime import datetime

import streamlit as st

from comun import MUESTRAS, TEXTO_LECTURA  # noqa: E402

st.set_page_config(page_title="Muestras para experimentos", page_icon="🧪")
st.title("Muestras para los experimentos")
MUESTRAS.mkdir(parents=True, exist_ok=True)
hechas = sorted(MUESTRAS.glob("*.wav"))
st.caption(f"Llevas {len(hechas)} grabaciones · objetivo: 8-10, en momentos distintos")

st.markdown("**Lee este texto en voz alta, con tu voz normal y sin prisa:**")
st.info(TEXTO_LECTURA)

audio = st.audio_input("Pulsa el micro, lee el texto y vuelve a pulsar", key=f"m{len(hechas)}")
if audio is not None:
    ruta = MUESTRAS / f"muestra_{datetime.now():%Y%m%d_%H%M%S}.wav"
    ruta.write_bytes(audio.getvalue())
    st.success(f"Guardada: {ruta.name}")
    st.rerun()
